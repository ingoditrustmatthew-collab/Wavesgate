"""D3 驗收：新聞多帶 tclass（電信英文分類）與 tickers（公司代碼）。離線執行，不連網、不呼叫 AI。
由人類維護；工具不得修改（見 AGENTS.md 與 PROTECTED.sha256）。"""
import importlib, os, py_compile, re, sys, types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
for _m in ("feedparser", "requests", "edge_tts"):
    try:
        importlib.import_module(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
CJK = re.compile(r"[㐀-鿿]")

for f in ("topics_en.py", "tickers_en.py"):
    p = os.path.join(SCRIPTS, f)
    assert os.path.exists(p), f"缺少 scripts/{f}"
for f in ("topics.py", "trial.py", "topics_en.py", "tickers_en.py"):
    py_compile.compile(os.path.join(SCRIPTS, f), doraise=True)

import topics_en as TE, tickers_en as TK

# 1. 兩個複製過來的模組行為要跟 W2、W3 的標準一致
CASES = [
 ("Ericsson and Telstra trial 6G RAN with AI-native radio", "N1"),
 ("Verizon outage knocks out service across the Midwest", "N2"),
 ("Corning expands optical fiber capacity for AI data centers", "N3"),
 ("AST SpaceMobile launches new direct-to-cell satellites", "N4"),
 ("FCC schedules upper C-band spectrum auction", "N5"),
 ("Keysight unveils new 6G test platform for channel emulation", "N6"),
 ("Nokia raises full-year guidance after strong quarterly earnings", "F1"),
 ("Open RAN deployment expands at Vodafone sites", "N1"),
 ("Subsea cable consortium announces new transatlantic fiber route", "N3"),
 ("Ofcom opens consultation on mmWave spectrum sharing", "N5"),
 ("Viavi launches handheld fiber inspection and test tool", "N6"),
 ("Starlink direct-to-cell service adds new carrier partner", "N4"),
 ("T-Mobile network upgrade completes 5G standalone rollout", "N2"),
 ("Amphenol to acquire cable maker in $2 billion deal", "F1"),
 ("Lumentum shares jump after quarterly results beat estimates", "F1"),
]
ok = sum(1 for t, e in CASES if TE.classify(t, "") == e)
assert ok >= 13, f"scripts/topics_en 15 題至少答對 13，目前 {ok}"
assert TE.classify("", "") == "X"
f = TK.find_companies
assert f("Nokia and Ericsson win deals; Nokia expands") == ["NOK", "ERIC"]
assert f("AT&T wins a contract") == ["T"]
assert f("Ciencia is a Spanish word") == []
assert len(TK.TICKER_MAP) >= 20

# 2. topics.py 新增項目
import topics as T
VALID = {"N1", "N2", "N3", "N4", "N5", "N6", "F1", "X"}
assert set(T.T_NAMES) == VALID, set(T.T_NAMES) ^ VALID
assert all(isinstance(v, str) and v.strip() and not CJK.search(v) for v in T.T_NAMES.values()), "T_NAMES 需為純英文"

# 3. tag_items：新欄位在、舊欄位不變
items = [
 {"source": "Fierce Network", "title": "Nokia and Ericsson win deals; Nokia expands", "summary": ""},
 {"source": "FCC", "title": "FCC schedules upper C-band spectrum auction", "summary": None},
 {"source": "Keysight", "title": "Keysight unveils new 6G test platform for channel emulation"},   # 沒有 summary 欄
 {"source": "Light Reading", "title": "Local bakery opens new store", "summary": "Fresh bread daily"},
]
before = [(T.classify(dict(i)), T.in_watchlist(dict(i))) for i in items]
out = T.tag_items(items)
assert len(out) == 4
for it, (b, w) in zip(out, before):
    assert it["bucket"] == b and it["watch"] == w, "舊欄位 bucket/watch 被改動了"
    assert it["tclass"] in VALID and isinstance(it["tickers"], list)
assert out[0]["tickers"] == ["NOK", "ERIC"]
assert out[1]["tclass"] == "N5" and out[1]["tickers"] == []
assert out[2]["tclass"] == "N6" and out[2]["tickers"] == ["KEYS"]
assert out[3]["tclass"] == "X"

# 4. 摘要也要納入（標題沒線索、摘要有）：結果要跟直接呼叫 topics_en 一致
t, s = "Trial update", "Ericsson and Telstra trial 6G RAN with AI-native radio"
it = T.tag_items([{"source": "x", "title": t, "summary": s}])[0]
assert it["tclass"] == TE.classify(t, s) and it["tickers"] == TK.find_companies(t + " " + s)
assert it["tickers"] == ["ERIC"], it["tickers"]
assert T.telecom_class({"title": t}) in VALID and T.telecom_class({"title": t, "summary": None}) in VALID

# 5. 舊分類沒被動到
for k in ("SECTIONS", "NAMES", "BUCKETS", "PRIORITY"):
    assert hasattr(T, k)
assert T.classify({"source": "Rigzone", "title": "Canadian Natural to Acquire Advantage Energy for $1.8B", "summary": "", "hint": ""}) == "B5"

# 6. trial.py 有新段落
src = open(os.path.join(SCRIPTS, "trial.py"), encoding="utf-8").read()
assert "Telecom classes" in src and "tclass" in src and "tickers" in src, "trial.py 缺少 Telecom classes 段落"
print("D3 ALL OK")
