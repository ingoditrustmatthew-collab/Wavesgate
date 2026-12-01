"""D4c 驗收：英文開場／結尾／署名、英文保底稿、英文統計表、不再帶入基底專案的更新紀錄。離線執行。
由人類維護；工具不得修改（見 AGENTS.md 與 PROTECTED.sha256）。"""
import importlib, os, re, sys, types
from datetime import date, datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
for _m in ("feedparser", "requests", "edge_tts"):
    try:
        importlib.import_module(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
os.environ["PRICES"] = "0"; os.environ["AUDIT"] = "0"
CJK = re.compile(r"[㐀-鿿]")

import texts_en as TX, frame as F, guard as G, episode as E, topics as T, updates as U, pipeline as P, analyzer as A

assert not CJK.search(open(os.path.join(SCRIPTS, "texts_en.py"), encoding="utf-8").read())
assert G.AUDIT_PROMPT is TX.AUDIT_PROMPT and E.MINIMAL_BODY is TX.MINIMAL_BODY
assert "NONE" in G.AUDIT_PROMPT

# 1. 開場
now = datetime(2026, 12, 1, 3, 4, tzinfo=timezone.utc)          # 美東 11/30 22:04、西岸 19:04
op = F.opening(now, "daily", date(2026, 11, 30))
assert op.startswith(TX.INTRO) and "Wavesgate" in op
assert "10:04 PM in New York, 7:04 PM in San Francisco and 3:04 AM UTC." in op, op
assert "This is the briefing for Monday, November 30." in op, op
hol = F.opening(now, "holiday", date(2026, 11, 29))
assert "Sunday, November 29" in hol and "US markets are closed for the weekend" in hol and "The next US trading day is Monday, November 30." in hol, hol
assert "weekly review" in F.opening(now, "review", date(2026, 12, 5)) and "look-ahead" in F.opening(now, "preview", date(2026, 12, 6))
assert F.date_en(date(2026, 12, 1)) == "Tuesday, December 1" and F.time_en(datetime(2026, 1, 1, 0, 5)) == "12:05 AM" and F.time_en(datetime(2026, 1, 1, 12, 0)) == "12:00 PM"
for m in ("daily", "holiday", "review", "preview"):
    assert not CJK.search(F.opening(now, m, date(2026, 11, 30))), m

# 2. 署名與結尾
used = {"groups": [{"name": "Networks and operators", "provider": "gemini", "model": "gemini-flash-lite-latest"},
                   {"name": "Spectrum and regulation", "provider": "gemini", "model": "gemini-flash-lite-latest"},
                   {"name": "Test and measurement", "provider": "groq", "model": "openai/gpt-oss-120b", "planned": "cloudflare"}],
        "writer": {"provider": "gemini", "model": "gemini-flash-lite-latest"},
        "auditor": {"provider": "groq", "model": "openai/gpt-oss-120b"}, "audit_status": "ok", "removed": 1, "safe_mode": False}
cr = F.credits(used)
for s in ("Google's Gemini model handled Networks and operators, Spectrum and regulation",
          "OpenAI's open-source gpt-oss model, running on Groq handled Test and measurement (originally assigned to an open-source model on Cloudflare, which was replaced)",
          "the full script was written by Google's Gemini model",
          "checked against the news by OpenAI's open-source gpt-oss model, running on Groq",
          "removed 1 sentence that could not be matched to the news", "Microsoft Edge text-to-speech"):
    assert s in cr, (s, cr)
assert "not written by AI" in F.credits({**used, "safe_mode": True})
assert "removed 3 sentences" in F.credits({**used, "removed": 3})
assert "less independent" in F.credits({**used, "audit_status": "same_model"})
assert "was not used" in F.credits({**used, "auditor": None, "audit_status": "skipped"})
for mode, tail in (("daily", "See you tomorrow!"), ("review", "See you next week!"), ("preview", "See you next week!"), ("holiday", "See you at the next briefing!")):
    c = F.closing(mode, used)
    assert not CJK.search(c), mode
    assert TX.RISK in c and TX.HEALTH in c
    assert c.endswith("God so loved the world, and Jesus loves you. " + tail), c[-120:]

# 3. 保底稿（英文）
row = lambda f, bg="無", imp="無": {"fact": f, "background": bg, "impact": imp, "score": 3}
gn = [("Networks and operators", [row("Fact A.", "Back A", "Impact A"), row("Fact A2")], "en"), ("Empty group", [], "en"),
      ("Spectrum and regulation", [row("Fact B。")], "en")]
assert G.safe_script(gn) == "First, networks and operators. Fact A. Back A. Impact A. Fact A2.\n\nNext, spectrum and regulation. Fact B.", G.safe_script(gn)
assert G.safe_script([("X", [], "en")]) == ""
assert G.safe_script([("網路", [row("事實一", "背景一", "影響一")], "zh")]) == "先來看網路。事實一。背景一。影響一。"

# 4. 統計表
assert T.count_by_tclass([{"tclass": "N1"}, {"tclass": "N1"}, {}, {"tclass": None}]) == {"N1": 2, "X": 2}
st = T.render_stats_en({"N1": 6, "N3": 5, "X": 31, "F1": 8}, {"N1": 3, "F1": 2})
assert st["total_covered"] == 5 and st["total_fetched"] == 50
assert st["md"].startswith("## Today's coverage") and "| Topic | Covered | Fetched |" in st["md"]
assert "| RAN and 5G/6G | 3 | 6 |" in st["md"] and "| Other | 0 | 31 |" in st["md"] and "| Fiber, optical and transport | 0 | 5 |" in st["md"]
assert "<table>" in st["html"] and "<td>RAN and 5G/6G</td><td>3</td><td>6</td>" in st["html"]
assert st["line"] == "Coverage: 5 news items (RAN and 5G/6G 3; Company and financial news 2)." , st["line"]
assert T.render_stats_en({}, {})["line"] == "Coverage: 0 news items."
assert not CJK.search(st["md"] + st["html"] + st["line"])

# 5. 不帶入基底專案的更新紀錄
assert U.UPDATES == [] and U.spoken_line("2026-11-30") == "" and U.render_md() == "" and U.render_html() == ""

# 6. 整集（假 AI、關審稿與價格）：英文開場、英文結尾、統計表；失敗時的保底
def mk(i, h, c):
    return {"source": f"Src{i % 3}", "title": h, "summary": "", "tclass": c, "tickers": [], "bucket": "X", "watch": False}
HEADS = ["Vodafone completes Open RAN trial across Welsh sites", "Verizon outage knocks out service across Midwest",
         "Corning expands optical fiber capacity for hyperscale campuses", "FCC schedules upper C-band spectrum auction",
         "Keysight unveils channel emulation platform for sixth generation research", "Nokia raises guidance after quarterly earnings"]
items = [mk(i, h, c) for i, (h, c) in enumerate(zip(HEADS, ["N1", "N2", "N3", "N5", "N6", "F1"]))]
body_sents = [f"{h}【N{i + 1}】." for i, h in enumerate(HEADS)] * 3
body = " ".join(body_sents)
assert len(body) > 500
notes_all = [{"id": i + 1, "fact": h, "tclass": c, "bucket": "X", "tickers": [], "score": 3, "background": "無", "impact": "無", "group": "G"}
             for i, (h, c) in enumerate(zip(HEADS, ["N1", "N2", "N3", "N5", "N6", "F1"]))]
pipe = {"body": body, "groups": [{"name": "Networks and operators", "provider": "gemini", "model": "m"}], "writer": {"provider": "gemini", "model": "m"},
        "notes_all": notes_all, "notes_compact": "\n".join(f"N{r['id']}. {r['fact']}" for r in notes_all),
        "groups_notes": [("Networks and operators", notes_all, "en")], "fed_items": items}
P.build_daily = lambda its, date_text, trace=None: pipe
r = E.build(now, "daily", items, "", [])
sc = r["script"]
assert sc.startswith(TX.INTRO) and "This is the briefing for Monday, November 30." in sc, sc[:300]
assert "【" not in sc and not CJK.search(sc), "整集稿子不應有漢字或標記"
assert sc.rstrip().endswith("God so loved the world, and Jesus loves you. See you tomorrow!")
assert r["stats"]["md"].startswith("## Today's coverage") and r["stats"]["total_covered"] == 6, r["stats"]["line"]
assert not CJK.search(r["stats"]["md"])

pipe["body"] = ""                                   # 統稿失敗 → 英文保底稿，不是空稿
r2 = E.build(now, "daily", items, "", [])
assert r2["used"]["safe_mode"] and "First, networks and operators." in r2["script"] and not CJK.search(r2["script"])

os.environ["TWO_STAGE"] = "0"                       # 一次寫完也失敗 → 英文的最短誠實版本
seen = {}
def boom(its, d, mode="daily", digest=""):
    seen["date"] = d
    raise RuntimeError("no ai")
A.build_body = boom
r3 = E.build(now, "daily", items, "", [])
assert seen["date"] == "Monday, November 30", seen
assert TX.MINIMAL_BODY in r3["script"] and not CJK.search(r3["script"])
print("D4c ALL OK")
