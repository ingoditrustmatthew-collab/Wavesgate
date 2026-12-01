"""
Price module (v1.10.4): the program computes every price fact, nothing goes through AI.
  1. Every watchlist symbol: is today's close the highest or lowest of the past 21 trading days?
  2. Telecom ETFs: change over the past 21 trading days
The daily episode speaks it as a short fixed set of sentences (spoken); the transcript page and trial summary show the full table (render_md).
Sources, in order: Yahoo chart API (adjusted close, so splits do not create fake lows) -> Stooq daily CSV.
Safety: PROBE (SPY) is fetched first; if both sources fail, the whole price section is skipped instead of waiting on 32 timeouts.
If the probe's latest date is not the trading day (data stale or market not closed yet), the section is skipped as well.
D4d: the watchlist and every spoken string are now telecom names in English.
User-Agent names the program honestly; it does not pretend to be a browser.
"""
import csv, functools, io, json, logging, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo

from watchlist import WATCH, LEAD

__version__ = "1.10.4"
log = logging.getLogger(__name__)
WINDOW = 21
PROBE = "SPY"                      # only used to check "is the data from the latest trading day?"; not part of WATCH
_UA = {"User-Agent": "TechStockMarket-daily/1.10 (podcast research script)"}
_ET = ZoneInfo("America/New_York")
_CACHE: dict[str, dict] = {}


def _get(url: str, timeout: int = 10) -> str:
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def _yahoo(sym: str) -> tuple[list[float], str]:
    d = json.loads(_get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=3mo&interval=1d"))
    res = d["chart"]["result"][0]
    ts = res.get("timestamp") or []
    adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose") or []
    raw = res["indicators"]["quote"][0]["close"]
    # v1.10.2：當天最新一根的「調整後收盤」常比一般收盤晚更新（為 null）；最新一根的調整後收盤本來就等於收盤，所以缺的時候用收盤補，
    # 否則最新日期會被誤判成前一天、整段價格被當成過期丟掉。
    closes = [(adj[i] if i < len(adj) and adj[i] is not None else raw[i]) for i in range(len(raw))]
    pairs = [(t, c) for t, c in zip(ts, closes) if c is not None]
    # v1.10.4：收盤後最新一根有時間戳但收盤價與調整後收盤都是 null（11/13、11/17 價格整段消失的原因）。
    # 這時用 meta 的 regularMarketPrice 補（只在「該價格的時間是美東 16:00 之後、且與這根同一天」時才補，避免拿到盤中價）。
    meta = res.get("meta") or {}
    rmp, rmt = meta.get("regularMarketPrice"), meta.get("regularMarketTime")
    if ts and rmp is not None and rmt and (not pairs or ts[-1] > pairs[-1][0]):
        dt_last = datetime.fromtimestamp(ts[-1], _ET)
        dt_rm = datetime.fromtimestamp(rmt, _ET)
        if dt_rm.date() == dt_last.date() and (dt_rm.hour, dt_rm.minute) >= (16, 0):
            pairs.append((ts[-1], float(rmp)))
    return [c for _, c in pairs], datetime.fromtimestamp(pairs[-1][0], _ET).date().isoformat()


def _stooq(sym: str) -> tuple[list[float], str]:
    rows = [r for r in csv.DictReader(io.StringIO(_get(f"https://stooq.com/q/d/l/?s={sym.lower()}.us&i=d")))
            if r.get("Close") not in (None, "", "null")]
    if not rows:
        raise ValueError("stooq returned no rows (possibly rate-limited or format changed)")
    return [float(r["Close"]) for r in rows], rows[-1]["Date"]


def closes_for(sym: str, expect: str = "") -> tuple[list[float], str, str]:
    """回傳 (收盤價由舊到新, 最新一筆日期, 來源或錯誤)。
    expect＝期望的最新日期（美東交易日）。第一個來源的最新日期不是它時，會再試第二個來源，取日期較新的那份。"""
    err, best = "", ([], "", "")
    for name, fn in (("yahoo", _yahoo), ("stooq", _stooq)):
        try:
            c, last = fn(sym)
            if len(c) >= WINDOW:
                if not expect or last >= expect:
                    return c, last, name
                if last > best[1]:
                    best = (c, last, name)
            else:
                err = f"{name}:insufficient data({len(c)})"
        except Exception as e:
            err = f"{name}:{type(e).__name__}"
    return best if best[0] else ([], "", err)


def diagnose() -> str:
    """When the data is stale: what each source last saw (for the trial summary)."""
    bits = []
    try:
        d = json.loads(_get(f"https://query1.finance.yahoo.com/v8/finance/chart/{PROBE}?range=1mo&interval=1d"))
        res = d["chart"]["result"][0]
        ts = res.get("timestamp") or []
        adj = ((res["indicators"].get("adjclose") or [{}])[0].get("adjclose") or [])[-3:]
        raw = res["indicators"]["quote"][0]["close"][-3:]
        days = [datetime.fromtimestamp(t, _ET).date().isoformat() for t in ts[-3:]]
        bits.append(f"yahoo last three dates {days}; close {raw}; adjusted close {adj}")
    except Exception as e:
        bits.append(f"yahoo diagnosis failed {type(e).__name__}")
    try:
        c, last = _stooq(PROBE)
        bits.append(f"stooq latest date {last}")
    except Exception as e:
        bits.append(f"stooq diagnosis failed {type(e).__name__}")
    return "; ".join(bits)


def analyze(closes: list[float]) -> dict | None:
    """closes：由舊到新。回傳滾動 21 個交易日的高低點狀態與漲跌幅。"""
    if len(closes) < WINDOW:
        return None
    w = closes[-WINDOW:]
    last = w[-1]
    chg = (last / w[0] - 1) * 100
    state = "high" if last >= max(w) else ("low" if last <= min(w) else "")
    return {"last": last, "chg21": chg, "state": state}


def run(slot_iso: str = "", fetch=closes_for) -> dict:
    """fetch 可替換（測試用）。回傳 {rows, alerts, fail, sources, asof, stale, error}。"""
    out = {"rows": [], "alerts": [], "fail": [], "sources": {}, "asof": "", "stale": False, "error": ""}
    if fetch is closes_for and slot_iso:
        fetch = functools.partial(closes_for, expect=slot_iso)
    probe_c, probe_d, probe_src = fetch(PROBE)
    if not probe_c:
        out["error"] = f"Price sources unreachable ({PROBE}: {probe_src})"
        return out
    out["asof"] = probe_d
    if slot_iso and probe_d != slot_iso:
        out["stale"] = True
        out["error"] = (f"Latest price date {probe_d} does not match trading day {slot_iso} "
                        f"(data stale or market not yet closed); not used this episode")
        try:
            out["diag"] = diagnose()
        except Exception:
            pass

    def one(sym):
        return sym, fetch(sym)

    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(one, list(WATCH)))
    for sym, (closes, last, src) in results:
        name, kind, sec = WATCH[sym]
        a = analyze(closes) if closes else None
        if not a:
            out["fail"].append(f"{sym} ({src})")
            continue
        out["sources"][src] = out["sources"].get(src, 0) + 1
        out["rows"].append({"sym": sym, "name": name or sym, "kind": kind, "sec": sec, "date": last, **a})
    out["alerts"] = [r for r in out["rows"] if r["state"] and r["kind"] != "etf"]
    return out


def get(slot_iso: str = "", fetch=closes_for) -> dict:
    """同一個交易日在同一次執行裡只抓一次（試跑與成稿共用）。"""
    if slot_iso not in _CACHE:
        res = run(slot_iso, fetch)
        # 正式發布（排程）會在等發布時刻前，資料還沒更新就每分鐘重試一次，最多 PRICE_WAIT_MIN 分鐘；試跑預設不等
        try:
            wait_min = int(os.environ.get("PRICE_WAIT_MIN", "0") or 0)
        except ValueError:
            wait_min = 0
        t0 = time.time()
        while slot_iso and wait_min > 0 and (res.get("stale") or (res.get("error") and not res.get("rows"))) \
                and time.time() - t0 < wait_min * 60:
            log.info("   price data has not reached the trading day yet; retrying in 1 minute")
            time.sleep(60)
            res = run(slot_iso, fetch)
        _CACHE[slot_iso] = res
    return _CACHE[slot_iso]


_ETF_PHRASES = {"Telecom ETFs": "In telecom exchange-traded funds"}


def _join(items: list[str]) -> str:
    """One item as is; two with " and "; three or more with commas plus a final " and "."""
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + " and " + items[-1]


def _letters(sym: str) -> str:
    """Ticker spoken letter by letter: IYZ -> I Y Z."""
    return " ".join(sym)


def spoken(res: dict) -> str:
    """One short paragraph for the daily episode (fixed wording, neutral, no advice). Empty when the data is unusable."""
    if not res.get("rows") or res.get("stale"):
        return ""
    by = {r["sym"]: r for r in res["rows"]}
    core: list[str] = []
    for sec, syms in LEAD:
        bits = [f"{_letters(s)} is {'up' if by[s]['chg21'] >= 0 else 'down'} {abs(by[s]['chg21']):.1f}%"
                for s in syms if s in by]
        if bits:
            core.append(f"{_ETF_PHRASES.get(sec, 'In ' + sec.lower())}, {_join(bits)}.")
    lead_syms = {s for _sec, syms in LEAD for s in syms}
    for state, text in (("low", "a 21-day low"), ("high", "a 21-day high")):
        for r in res["rows"]:
            if r.get("kind") == "etf" and r.get("state") == state and r["sym"] in lead_syms:
                core.append(f"{_letters(r['sym'])} closed at {text} today.")
    stocks = [r for r in res["rows"] if r.get("kind") != "etf"]
    ups = sorted([r for r in stocks if r["chg21"] > 0], key=lambda r: -r["chg21"])[:3]
    if ups:
        core.append("Among the companies we follow, the biggest gainers were "
                    + _join([f"{r['name']} up {r['chg21']:.1f}%" for r in ups]) + ".")
    downs = sorted([r for r in stocks if r["chg21"] < 0], key=lambda r: r["chg21"])[:3]
    if downs:
        core.append("The biggest decliners were "
                    + _join([f"{r['name']} down {abs(r['chg21']):.1f}%" for r in downs]) + ".")
    if not core:
        return ""
    alerts = res.get("alerts") or []
    lo = [a["name"] for a in alerts if a.get("state") == "low"]
    hi = [a["name"] for a in alerts if a.get("state") == "high"]
    segs, cut = [], False
    for names, text in ((lo, "a 21-day low"), (hi, "a 21-day high")):
        if not names:
            continue
        if len(names) > 5:
            cut = True
            txt = ", ".join(names[:5]) + f" and {len(names) - 5} others"
        else:
            txt = _join(names)
        segs.append(f"{txt} closed at {text}")
    tail: list[str] = []
    if segs:
        tail.append("; ".join(segs) + ".")
        if cut:
            tail.append("See the transcript for the full list.")
    return " ".join([
        "First, a quick look at the market backdrop. All figures are changes in the closing price over the past 21 trading days.",
        *core, *tail,
        "These figures are calculated by the program from closing prices and are for reference only.",
    ])


def render_md(res: dict) -> str:
    out = ["## Price moves (rolling 21 trading days)", ""]
    out.append(f"Succeeded: {len(res['rows'])}; failed: {len(res.get('fail') or [])}; "
               f"sources: {res.get('sources') or 'none'}; data date: {res.get('asof') or 'none'}")
    if res.get("error"):
        out.append(f"⚠️ {res['error']}")
    if res.get("diag"):
        out.append(f"Diagnosis: {res['diag']}")
    if res.get("fail"):
        out.append("Failed: " + ", ".join(res["fail"]))
    out += ["", "### Exchange-traded funds (ETF), last 21 trading days", ""]
    for r in sorted((x for x in res["rows"] if x["kind"] == "etf"), key=lambda x: (x["sec"], x["sym"])):
        tag = {"high": " ⬆ closed at a 21-day high", "low": " ⬇ closed at a 21-day low"}.get(r["state"], "")
        out.append(f"- [{r['sec']}] {r['sym']}: {r['chg21']:+.1f}%{tag}")
    out += ["", "### Tracked companies at a 21-day high or low", ""]
    alerts = res.get("alerts") or []
    if alerts:
        for r in alerts:
            word = "highest" if r["state"] == "high" else "lowest"
            out.append(f"- {r['sym']} ({r['name']}): closed at the {word} close in the last 21 trading days")
    else:
        out.append("- No company triggered today.")
    out += ["", "_Calculated by the program from closing prices; not investment advice._"]
    return "\n".join(out) + "\n"
