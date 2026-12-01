"""D4d 驗收：價格段改成電信股票與英文句型。離線執行，不連網。
由人類維護；工具不得修改（見 AGENTS.md 與 PROTECTED.sha256）。"""
import importlib, os, re, sys, types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
for _m in ("feedparser", "requests", "edge_tts"):
    try:
        importlib.import_module(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
CJK = re.compile(r"[㐀-鿿]")

import prices as PR, watchlist as W, topics as T

# 1. 觀察列表
need = {"IYZ", "FIVG", "VZ", "T", "TMUS", "CMCSA", "CHTR", "LUMN", "VOD", "AMX", "TELFY", "NOK", "ERIC", "CSCO", "CIEN", "GLW", "COHR", "LITE",
        "AAOI", "QCOM", "ADTN", "CALX", "CLFD", "VISN", "KEYS", "VIAV", "AMT", "CCI", "SBAC", "ASTS", "IRDM", "VSAT"}
assert set(W.WATCH) == need, set(W.WATCH) ^ need
for legacy in ("SPY", "QQQ", "TSLA", "NVDA", "SNDK", "PANW", "NET", "FTNT", "ZS", "XLE", "GLD", "COPX", "SMH"):
    assert legacy not in W.WATCH, legacy
assert {s for s, v in W.WATCH.items() if v[1] == "etf"} == {"IYZ", "FIVG"}
assert all(v[1] in ("etf", "stock") for v in W.WATCH.values())
assert all(not CJK.search(str(v)) for v in W.WATCH.values())
assert all((v[0] is None) == (v[1] == "etf") for v in W.WATCH.values())
assert W.WATCH["VZ"][0] == "Verizon" and W.WATCH["COHR"][0] == "Coherent Corp" and W.WATCH["KEYS"][2] == "Test and measurement"
assert W.LEAD == [("Telecom ETFs", ["IYZ", "FIVG"])]
kw = W.news_keywords()
assert "Ciena" in kw and "Nokia" in kw and "Tesla" not in kw and "Nvidia" not in kw
assert T.in_watchlist({"title": "Ciena wins new optical deal", "summary": ""}) and not T.in_watchlist({"title": "Tesla robotaxi expands", "summary": ""})
assert PR.PROBE == "SPY" and not hasattr(PR, "SPOKEN_SECS")

# 2. run()：用假資料源，整份列表都能算；SPY 只當日期探針，不出現在結果裡
def mkcloses(end):
    return [100.0, 80.0, 120.0] + [100.0] * 17 + [end]      # 21 筆；漲跌幅 = end/100-1；end 在 80~120 之間不觸發高低點
calls = []
def fake(sym):
    calls.append(sym)
    return mkcloses({"IYZ": 98.0, "FIVG": 101.0}.get(sym, 100.5)), "2026-11-30", "fake"
res = PR.run("2026-11-30", fake)
assert calls[0] == "SPY" and res["error"] == "" and not res["stale"], res["error"]
assert {r["sym"] for r in res["rows"]} == need and res["fail"] == [] and "SPY" not in {r["sym"] for r in res["rows"]}
assert all(not CJK.search(str(r)) for r in res["rows"])
iyz = next(r for r in res["rows"] if r["sym"] == "IYZ")
assert round(iyz["chg21"], 1) == -2.0 and iyz["sec"] == "Telecom ETFs" and iyz["kind"] == "etf" and iyz["state"] == ""
res_bad = PR.run("2026-11-30", lambda s: ([], "", "yahoo:HTTPError"))
assert res_bad["error"] == "Price sources unreachable (SPY: yahoo:HTTPError)", res_bad["error"]
PR.diagnose = lambda: "diag"
res_old = PR.run("2026-11-30", lambda s: (mkcloses(100.0), "2026-11-27", "fake"))
assert res_old["stale"] and res_old["error"] == "Latest price date 2026-11-27 does not match trading day 2026-11-30 (data stale or market not yet closed); not used this episode", res_old["error"]
assert PR.spoken(res_old) == ""
r_fail = PR.run("2026-11-30", lambda s: (mkcloses(100.0), "2026-11-30", "fake") if s in ("SPY", "VZ") else ([], "", "yahoo:Timeout"))
assert "NOK (yahoo:Timeout)" in r_fail["fail"] and len(r_fail["rows"]) == 1

# 3. 口播句型
def row(sym, chg, kind="stock", state="", sec="x"):
    return {"sym": sym, "name": (W.WATCH[sym][0] or sym) if sym in W.WATCH else sym, "chg21": chg, "kind": kind, "state": state, "sec": sec, "date": "2026-11-30"}
rows = [row("IYZ", -2.0, "etf", "low", "Telecom ETFs"), row("FIVG", 1.0, "etf", "", "Telecom ETFs"),
        row("CIEN", 12.3), row("LITE", 8.1), row("COHR", 5.0), row("AAOI", 4.0), row("VZ", 1.0),
        row("T", -0.5), row("TMUS", -3.2), row("NOK", -6.4), row("ERIC", -9.9), row("KEYS", -1.1)]
n = lambda s: W.WATCH[s][0]
sp = PR.spoken({"rows": rows, "alerts": [], "stale": False})
assert sp.startswith("First, a quick look at the market backdrop. All figures are changes in the closing price over the past 21 trading days."), sp
assert "In telecom exchange-traded funds, I Y Z is down 2.0% and F I V G is up 1.0%." in sp, sp
assert "I Y Z closed at a 21-day low today." in sp and "closed at a 21-day high today." not in sp
assert f"Among the companies we follow, the biggest gainers were {n('CIEN')} up 12.3%, {n('LITE')} up 8.1% and {n('COHR')} up 5.0%." in sp, sp
assert f"The biggest decliners were {n('ERIC')} down 9.9%, {n('NOK')} down 6.4% and {n('TMUS')} down 3.2%." in sp, sp
assert sp.endswith("These figures are calculated by the program from closing prices and are for reference only.")
assert not CJK.search(sp) and "transcript" not in sp
names8 = ["Nvidia", "Sandisk", "AST SpaceMobile", "Exxon", "Chevron", "Zscaler", "Cameco", "Freeport"]
alerts = [{"sym": s, "name": s, "state": "low", "kind": "stock"} for s in names8]
sp8 = PR.spoken({"rows": rows, "alerts": alerts, "stale": False})
assert "Nvidia, Sandisk, AST SpaceMobile, Exxon, Chevron and 3 others closed at a 21-day low. See the transcript for the full list." in sp8, sp8
sp2 = PR.spoken({"rows": rows, "alerts": alerts[:2] + [{"sym": "H", "name": "Hi Corp", "state": "high", "kind": "stock"}], "stale": False})
assert "Nvidia and Sandisk closed at a 21-day low; Hi Corp closed at a 21-day high." in sp2 and "transcript" not in sp2, sp2
assert PR.spoken({"rows": [], "alerts": [], "stale": False}) == "" and PR.spoken({"rows": rows, "alerts": [], "stale": True}) == ""
only_etf = PR.spoken({"rows": rows[:2], "alerts": [], "stale": False})
assert "In telecom exchange-traded funds" in only_etf and "gainers" not in only_etf and "decliners" not in only_etf
assert "gainers" not in PR.spoken({"rows": [rows[0]] + [row("T", -0.5)], "alerts": [], "stale": False})

# 4. 文稿頁表格
md = PR.render_md({"rows": rows, "alerts": [row("VZ", 5.0, state="high")], "fail": ["NOK (yahoo:Timeout)"], "sources": {"yahoo": 12}, "asof": "2026-11-30", "error": "oops", "diag": "d"})
for s in ("## Price moves (rolling 21 trading days)", "Succeeded: 12; failed: 1; sources: {'yahoo': 12}; data date: 2026-11-30", "⚠️ oops", "Diagnosis: d",
          "Failed: NOK (yahoo:Timeout)", "### Exchange-traded funds (ETF), last 21 trading days", "- [Telecom ETFs] FIVG: +1.0%", "- [Telecom ETFs] IYZ: -2.0% ⬇ closed at a 21-day low",
          "### Tracked companies at a 21-day high or low", "- VZ (Verizon): closed at the highest close in the last 21 trading days", "_Calculated by the program from closing prices; not investment advice._"):
    assert s in md, (s, md)
assert "- No company triggered today." in PR.render_md({"rows": rows, "alerts": [], "fail": [], "sources": {}, "asof": "", "error": ""})
assert not CJK.search(md)
print("D4d ALL OK")
