"""D4b 驗收：電信分組、英文提示詞、英文金額寫法。離線執行，不連網、不呼叫 AI。
由人類維護；工具不得修改（見 AGENTS.md 與 PROTECTED.sha256）。"""
import importlib, os, re, sys, types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
for _m in ("feedparser", "requests", "edge_tts"):
    try:
        importlib.import_module(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
CJK = re.compile(r"[㐀-鿿]")

import prompts_en as PE, analyzer as A, numcheck as N, pipeline as P, topics as T

# 1. 提示詞：來自 prompts_en（人類提供，不得改），沒有任何漢字
assert not CJK.search(open(os.path.join(SCRIPTS, "prompts_en.py"), encoding="utf-8").read())
assert P.NOTE_RULES is PE.NOTE_RULES and P.SYSTEM_COMPOSE is PE.SYSTEM_COMPOSE
for nm in ("SYSTEM", "SYSTEM_HOLIDAY", "SYSTEM_REVIEW", "SYSTEM_PREVIEW"):
    assert getattr(A, nm) is getattr(PE, nm), f"analyzer.{nm} 要直接用 prompts_en 的版本"
assert A._RULES_COMMON is PE.RULES_COMMON and A._AUDIENCE_RULES is PE.AUDIENCE_RULES
PE.NOTE_RULES.format(name="x", pick=3)
assert "Possible impact" in PE.NOTE_RULES and "ticker" in PE.SYSTEM_COMPOSE and "【N" in PE.SYSTEM_COMPOSE
for prompt in (A._build_prompt([], "2026-11-30", "review", "DIGEST"),
               A._build_prompt([], "2026-11-30", "preview", "DIGEST"),
               A._build_prompt([{"source": "S", "title": "Nokia wins deal", "summary": "More here"}], "2026-11-30", "holiday"),
               A._build_prompt([{"source": "S", "title": "Nokia wins deal", "summary": "More here"}], "2026-11-30", "daily")):
    assert not CJK.search(prompt), "analyzer 提示詞還有漢字"
assert "DIGEST" in A._build_prompt([], "d", "review", "DIGEST") and "Nokia wins deal" in A._build_prompt([{"source": "S", "title": "Nokia wins deal", "summary": ""}], "d")

# 2. 金額寫法：美元寫成「$X billion」，非美元標成英文記號
s = "Verizon eyes $6B deal; AOI deal worth $2.2 billion, vendor paid €5 million and C$3 bn; US$1.5 trillion plan; fee $500."
o = N.normalize_amounts(s)
assert "$6 billion" in o and "$2.2 billion" in o and "$1.5 trillion" in o and "$500" in o, o
assert o.count("(non-USD amount)") == 2 and "€" not in o and "C$" not in o, o
assert not CJK.search(o), o
it = N.prepare_items([{"title": "Deal worth $6B", "summary": "Costs €5 million"}])[0]
assert it["ai_title"] == "Deal worth $6 billion" and "(non-USD amount)" in it["ai_summary"] and it["title"] == "Deal worth $6B"
allowed = N.allowed_values(N.normalize_amounts("Verizon reportedly eyes a $6B deal for Fidium."))
assert N.check_text("Verizon is in talks to buy Fidium for $6 billion.", allowed) == []
assert N.check_text("Analysts expect a $50 billion windfall.", allowed) != []

# 3. 分組
assert [g["key"] for g in P.GROUPS] == ["networks", "transport", "spectrum", "test", "companies"]
cls = [c for g in P.GROUPS for c in g["classes"]]
assert sorted(cls) == ["F1", "N1", "N2", "N3", "N4", "N5", "N6"], cls
assert all(g["provider"] in ("gemini", "groq") and g.get("lang") == "en" for g in P.GROUPS)
assert all(not CJK.search(g["name"] + g["short"]) for g in P.GROUPS)
order = [g["short"] for g in P.GROUPS]
pos = [PE.SYSTEM_COMPOSE.find(x) for x in ("Networks and operators", "Fiber, optical and satellite", "Spectrum and regulation", "Test and measurement", "Companies and markets")]
assert all(p >= 0 for p in pos) and pos == sorted(pos), "SYSTEM_COMPOSE 的主題順序要與 GROUPS 一致"
assert order == ["Networks and operators", "Fiber, optical and satellite", "Spectrum and regulation", "Test and measurement", "Companies and markets"]
assert P.MIN_GROUPS <= len(P.GROUPS)

# 4. 垃圾標題過濾
for bad in ("Keysight Technologies, Inc. (KEYS) Stock Price, News, Quote", "Keysight Technologies Inc. stock outperforms competitors on",
            "Here’s How Much You Would Have Made Owning Keysight Techs St", "Key facts: Truist Lowers Keysight Target to $350; Director t",
            "Truist Lowers Keysight Target to $350"):
    assert P._is_junk({"title": bad}), bad
for good in ("Keysight unveils new 6G test platform", "Nokia raises full-year guidance after strong quarterly earnings",
             "Verizon in talks to bulk up with $6B Fidium Fiber buy"):
    assert not P._is_junk({"title": good}), good

# 5. 素材區塊：只收有分類的、X 且沒有公司代碼的不收、X 但有代碼的歸公司組、垃圾標題不收
def mk(src, title, tclass, tickers=(), summary=""):
    return {"source": src, "title": title, "summary": summary, "tclass": tclass, "tickers": list(tickers), "bucket": "B6", "watch": False}
items = [mk("Light Reading", "Corning expands optical fiber capacity for AI data centers", "N3", ["GLW"]),
         mk("Fierce Network", "Open RAN deployment expands at Vodafone sites", "N1"),
         mk("Mobile World Live", "Ericsson Mobility Report shows GenAI traffic up five-fold", "X", ["ERIC"]),
         mk("Mobile World Live", "Samsung poised to unveil first humanoid robot", "X"),
         mk("Keysight", "Keysight Technologies, Inc. (KEYS) Stock Price, News, Quote", "N6", ["KEYS"]),
         mk("Keysight", "Keysight unveils new 6G test platform for channel emulation", "N6", ["KEYS"])]
g = {x["key"]: x for x in P.GROUPS}
blk, n, used = P._group_block(items, g["transport"])
assert n == 1 and "【Light Reading】" in blk, blk
assert "- [Fiber, optical and transport] Corning expands optical fiber capacity for AI data centers (tickers: GLW)" in blk, blk
blk, n, used = P._group_block(items, g["companies"])
assert n == 1 and "Ericsson Mobility Report" in blk and "(tickers: ERIC)" in blk and "[Company and financial news]" in blk, blk
blk, n, used = P._group_block(items, g["test"])
assert n == 1 and "6G test platform" in blk and "Stock Price" not in blk
blk, n, used = P._group_block(items, g["networks"])
assert n == 1 and "Open RAN" in blk and "(tickers" not in blk
assert all("humanoid" not in P._group_block(items, x)[0] for x in P.GROUPS)

# 6. 解析筆記（ASCII 直線、舊的全形線都收）；來源與分類、代碼從對應素材帶回
used = [{"source": "Mobile World Live", "title": "Verizon in talks to buy Fidium for $6 billion", "summary": "", "bucket": "B6", "tclass": "F1", "tickers": ["VZ"]}]
txt = ("Mobile World Live | Verizon reportedly entered talks over a $6 billion deal to acquire Fidium. | none | Would bolster Verizon's offering. | 5\n"
       "Verizon | Verizon reportedly entered talks over a $6 billion deal to acquire Fidium. | none | none | 3\n"
       "garbage line without separators")
rows = P._parse_notes(txt, 5, used, "N2")
assert len(rows) >= 1
r0 = rows[0]
assert r0["source"] == "Mobile World Live" and r0["background"] == "無" and r0["score"] == 5 and r0["impact"].startswith("Would bolster")
assert r0["tclass"] == "F1" and r0["tickers"] == ["VZ"] and r0["bucket"] == "B6"
rows2 = P._parse_notes("Verizon | Verizon reportedly entered talks over a $6 billion deal to acquire Fidium. | none | none | 3", 5, used, "N2")
assert rows2 and rows2[0]["source"] == "Mobile World Live", "來源要被修正成真正的媒體名"
rows3 = P._parse_notes("Some Site ｜ Totally unrelated event happened somewhere today ｜ none ｜ none ｜ 2", 5, used, "N5")
assert rows3[0]["tclass"] == "N5" and rows3[0]["tickers"] == [] and rows3[0]["bucket"] == "X"

# 7. 筆記文字格式
def row(i, fact, imp, score, tk=(), bg="無"):
    return {"id": i, "group": "G", "source": "S", "fact": fact, "background": bg, "impact": imp, "score": score, "bucket": "X", "tickers": list(tk)}
nt = P._notes_text([("Networks and operators", [row(1, "Fact A", "ImpactA", 5, ["NOK", "ERIC"]), row(2, "Fact B", "ImpactB", 3, bg="Back B")])])
assert "【Networks and operators】" in nt
assert "N1. [S] Fact: Fact A | Background: none | Possible impact: ImpactA | Importance: 5 | Tickers: NOK, ERIC" in nt, nt
assert "N2. [S] Fact: Fact B | Background: Back B | Possible impact: none | Importance: 3" in nt and "Tickers" not in nt.split("N2.")[1], nt
ct = P._notes_text([("G", [row(1, "Fact A", "ImpactA", 5, ["NOK"]), row(2, "Fact B", "無", 3)])], compact=True)
assert "N1. [S] Fact A; ImpactA; tickers: NOK" in ct and "N2. [S] Fact B" in ct and "none" not in ct and "無" not in ct, ct

# 8. 整條流程（假 AI）：分組、提示詞、筆記帶分類與代碼
P._GAP = {}
note_prompts, compose = [], []
def fake_call(provider, prompt, max_out):
    note_prompts.append(prompt)
    out, src = [], ""
    for ln in prompt.splitlines():
        m = re.match(r"【(.+)】$", ln.strip())
        if m:
            src = m.group(1)
        elif ln.startswith("- [") and src:
            title = re.sub(r"^- \[[^\]]*\] ", "", ln).split(" (tickers")[0]
            out.append(f"{src} | {title}. | none | none | 4")
    return "\n".join(out[:2])
def fake_chain(prompt):
    compose.append(prompt)
    A.LAST_WINNER["provider"] = "gemini"; A.LAST_MODEL["gemini"] = "fake"
    return "Today's briefing body【N1】."
P._call, A._run_chain = fake_call, fake_chain
many = []
HEADS = ["Vodafone completes Open RAN trial across Welsh sites", "Ericsson Mobility Report shows GenAI traffic up five-fold",
         "Verizon outage knocks out service across Midwest", "Corning expands optical fiber capacity for hyperscale campuses",
         "AST SpaceMobile launches direct-to-cell satellites", "FCC schedules upper C-band spectrum auction",
         "Keysight unveils channel emulation platform for sixth generation research", "Nokia raises guidance after quarterly earnings",
         "Verizon eyes Fidium acquisition worth billions"]
for i, ((c, tk), h) in enumerate(zip([("N1", []), ("N1", ["ERIC"]), ("N2", []), ("N3", ["GLW"]), ("N4", ["ASTS"]), ("N5", []), ("N6", ["KEYS"]), ("F1", ["NOK"]), ("F1", ["VZ"])], HEADS)):
    many.append(mk(f"Src{i % 3}", h, c, tk))
trace = []
res = P.build_daily(many, "2026-11-30", trace)
assert res["body"] == "Today's briefing body【N1】."
assert len(res["groups"]) >= 3 and all(not CJK.search(x["name"]) for x in res["groups"])
assert note_prompts and all(p.startswith("You are the news editor") for p in note_prompts)
assert len(compose) == 1 and compose[0].startswith("You are the host of a daily English podcast") and "Fact:" in compose[0]
assert "Tickers: ERIC" in compose[0] or "Tickers: NOK" in compose[0], compose[0]
assert res["notes_all"] and all(r["tclass"] in {"N1", "N2", "N3", "N4", "N5", "N6", "F1"} for r in res["notes_all"])
assert not CJK.search(compose[0].split("Today's editor notes")[0].replace("【", "").replace("】", "").replace("、", ""))
print("D4b ALL OK")
