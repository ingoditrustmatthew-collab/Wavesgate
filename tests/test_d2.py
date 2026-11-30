"""D2 驗收：fetcher 換成 Wavesgate 的英文來源。離線執行，不連網、不呼叫 AI。
由人類維護；工具不得修改（見 AGENTS.md 與 PROTECTED.sha256）。"""
import importlib, os, re, sys, time, types
from types import SimpleNamespace

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
for _m in ("feedparser", "requests"):          # 本機沒裝時用空殼（GitHub 上是真的套件）
    try:
        importlib.import_module(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)

CJK = re.compile(r"[㐀-鿿]")

# 1. 新資料模組：scripts/sources_en.py（來自 candidate/W1/sources.py）
assert os.path.exists(os.path.join(SCRIPTS, "sources_en.py")), "缺少 scripts/sources_en.py（請從 candidate/W1/sources.py 複製）"
import sources_en as SE
assert len(SE.SOURCES) >= 12
need_cats = {"telecom", "optical", "satellite", "policy", "finance"}
cat_of = {s["name"]: s["category"] for s in SE.SOURCES}
assert need_cats <= set(cat_of.values()), "來源分類不齊"

import fetcher as F

# 2. SOURCES 全部來自 sources_en；格式仍是 (名稱, 網址)；沒有中文標籤；沒有舊的非電信來源
assert isinstance(F.SOURCES, list) and all(isinstance(x, tuple) and len(x) == 2 for x in F.SOURCES)
names = [n for n, _ in F.SOURCES]
assert len(names) == len(set(names)), "來源名稱重複"
for s in SE.SOURCES:
    assert (s["name"], s["url"]) in F.SOURCES, f"fetcher 缺少來源 {s['name']}"
assert set(names) == set(cat_of), f"fetcher 多了或少了來源：{set(names) ^ set(cat_of)}"
assert not any(CJK.search(n) for n in names), "來源名稱含中文"
assert all(u.startswith("https://") for _, u in F.SOURCES)
for old in ("Kitco", "Mining.com", "Northern Miner", "Krebs on Security", "Bloomberg NEF", "Benzinga", "Nasdaq"):
    assert old not in names, f"舊來源 {old} 還在"
assert not [k for k in getattr(F, "GN_HINTS", {}) if CJK.search(k)], "GN_HINTS 還有中文"
assert not any(CJK.search(str(t[0])) for t in getattr(F, "GNEWS_TOPICS", [])), "GNEWS_TOPICS 還有中文主題"

# 3. 時間窗：政策與廠商要寬（發文少）；財經維持預設；沒有殘留的舊來源設定
for n in names:
    age = F.MAX_AGE_H.get(n, F.DEFAULT_AGE_H)
    if cat_of[n] in ("policy", "vendor"):
        assert age >= 72, f"{n} 時間窗太短：{age}"
    if cat_of[n] == "finance":
        assert age <= 48, f"{n} 時間窗太長：{age}"
stale = [k for k in F.MAX_AGE_H if k not in names]
assert not stale, f"MAX_AGE_H 有已不存在的來源：{stale}"
orphan = [k for k in F.FALLBACKS if k not in names]
assert not orphan, f"FALLBACKS 有已不存在的來源：{orphan}"

# 4. trial.py 與 main.py 依賴的介面仍在
for attr in ("SOURCES", "DIAG", "source_health", "fetch_all", "GN_HINTS", "_parse", "_dedupe"):
    assert hasattr(F, attr), f"fetcher 缺少 {attr}"

# 5. _parse：Google News 來源只留標題、不留摘要；一般來源保留摘要；過期條目被濾掉
now = time.gmtime()
old = time.gmtime(time.time() - 40 * 86400)
entries = [
    SimpleNamespace(title="Verizon expands 5G standalone network - Light Reading", summary="<p>Body text here</p>", link="https://e.com/1", published_parsed=now),
    SimpleNamespace(title="Very old story about a spectrum auction", summary="old", link="https://e.com/2", published_parsed=old),
]
F.requests = SimpleNamespace(get=lambda url, **kw: SimpleNamespace(status_code=200, content=b"", raise_for_status=lambda: None))
F.feedparser = SimpleNamespace(parse=lambda content: SimpleNamespace(entries=entries))
gn = F._parse("https://news.google.com/rss/search?q=site:sdxcentral.com+when:7d&hl=en-US&gl=US&ceid=US:en", "SDxCentral")
assert len(gn) == 1 and gn[0]["summary"] == "", f"Google News 來源不該有摘要：{gn}"
plain = F._parse("https://example.com/feed", "RCR Wireless")
assert len(plain) == 1 and "Body text" in plain[0]["summary"]
assert set(plain[0]) >= {"source", "title", "summary", "hint", "url"}

# 6. fetch_all：條目不足時走備用網址、結果去重、不真的睡覺等待
F.time = SimpleNamespace(sleep=lambda s: None)
calls = []
def fake_parse(url, label):
    calls.append(label)
    mk = lambda i, t: {"source": re.sub(r"\(alt\d*\)", "", label), "title": t, "summary": "", "hint": "", "url": f"https://x/{label}/{i}"}
    if label.endswith("(alt1)"):
        return [mk(9, "Backup story one about open RAN"), mk(10, "Backup story two about fiber")]
    if label == names[0]:
        return [mk(1, "Only one story from the primary feed")]
    return [mk(2, "Same headline across two sources about spectrum"), mk(3, "Another unique headline about satellites")] if label == names[1] else \
           [mk(4, "Same headline across two sources about spectrum")]
F._parse = fake_parse
F.FALLBACKS = dict(F.FALLBACKS); F.FALLBACKS[names[0]] = ["https://backup.example/feed"]
out = F.fetch_all()
assert f"{names[0]}(alt1)" in calls, "主來源只有 1 則時沒有嘗試備用網址"
titles = [x["title"] for x in out]
assert len(titles) == len(set(t.lower() for t in titles)), "結果沒有去重"
assert sum("Same headline across two sources" in t for t in titles) == 1
print("D2 ALL OK")
