"""
數據抓取（v1.10.4 / D2）：來源改為 Wavesgate 的英文電信來源，清單在 scripts/sources_en.py。
抓取、備用網址、時間窗、去重與診斷機制沿用主專案 v1.10.4；Google News RSS 只當標題來源（無摘要）。
新網址未必都有效，試跑 Summary 的「來源診斷」會逐一列出。
"""
__version__ = "1.10.4"
import html as _html, re, time, logging
from datetime import datetime, timedelta, timezone

import feedparser, requests

import sources_en as _EN

log = logging.getLogger(__name__)

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PodcastBot/1.0)"}
DEFAULT_AGE_H = 30
# 依來源分類放寬時間窗（小時）：政策與廠商發文少，窗口太短會一直是 0 則
AGE_BY_CATEGORY = {"telecom": 72, "optical": 96, "satellite": 72, "policy": 168, "vendor": 168}
MAX_AGE_H = {s["name"]: AGE_BY_CATEGORY.get(s["category"], DEFAULT_AGE_H) for s in _EN.SOURCES}
DIAG: dict[str, dict] = {}      # 每個來源最後一次嘗試的結果（試跑 Summary 會列出）
MAX_PER = 8
# ── 來源清單：(顯示名稱, RSS) ────────────────────────────────
# 唯一來源是 sources_en.SOURCES（Wavesgate 的英文電信來源），不在這裡另外維護。
SOURCES = [(s["name"], s["url"]) for s in _EN.SOURCES]

# 主專案用 Google News 主題搜尋補中文缺口；Wavesgate 的 Google News 來源已直接
# 寫在 sources_en 裡，這裡不再額外產生來源。
GNEWS_TOPICS = []
GN_HINTS = {}

# 備用網址（依序嘗試，條目併入；主來源條目不足 2 則才會啟動）
FALLBACKS = {
    "RCR Wireless": ["https://www.rcrwireless.com/feed/"],
}

# 基底測試 test_v1104.py 會檢查這個鍵（該測試已凍結不能改），留著不影響抓取。
TIMEOUT = {"Nasdaq": 8}


def _parse(url: str, label: str) -> list[dict]:
    """解析單個 RSS URL，返回標準化條目；同時把診斷結果記進 DIAG。"""
    base = re.sub(r"\(alt\d*\)", "", label)
    cutoff = datetime.now(timezone.utc) - timedelta(hours=MAX_AGE_H.get(base, DEFAULT_AGE_H))
    diag = {"url": url, "status": "-", "entries": 0, "fresh": 0, "newest": "-", "error": ""}
    DIAG[label] = diag
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT.get(base, 15))
        diag["status"] = r.status_code
        r.raise_for_status()
        feed  = feedparser.parse(r.content)
        diag["entries"] = len(feed.entries)
        items = []
        newest = None
        # Google News 的 RSS 只有標題，沒有可用的摘要（判斷網址而不是來源名稱，
        # 因為新來源的顯示名稱不再以「Google News」開頭）。
        is_gnews = "news.google.com" in url
        for e in feed.entries[:MAX_PER]:
            # 解析發布時間
            pub = datetime.now(timezone.utc)
            for attr in ("published_parsed", "updated_parsed"):
                t = getattr(e, attr, None)
                if t:
                    try:
                        pub = datetime(*t[:6], tzinfo=timezone.utc)
                        break
                    except Exception:
                        pass
            if getattr(e, "published_parsed", None) or getattr(e, "updated_parsed", None):
                newest = max(newest, pub) if newest else pub
            if pub < cutoff:
                continue
            _title = _html.unescape(re.sub(r"<[^>]+>", " ", getattr(e, "title", ""))).strip()
            _suf = f" - {base}"
            if _title.endswith(_suf) and len(_title[:-len(_suf)].split()) <= 4:     # v1.10.4：人物簡介／公司頁（例如「Yan Sorkin - SDxCentral」）不是新聞
                continue
            if len(_title) < 8 or "{" in _title or "}" in _title:       # v1.9.1：壞掉的範本標題（例如 {PAGE_DESCRIPTION}）不收
                continue
            items.append({
                "source":  base,
                "title":   _title,
                "summary": "" if is_gnews else re.sub(r"<[^>]+>", " ", getattr(e, "summary", ""))[:400].strip(),
                "hint":    GN_HINTS.get(base, ""),
                "url":     getattr(e, "link",    ""),
            })
        diag["fresh"] = len(items)
        diag["newest"] = newest.strftime("%m-%d %H:%M UTC") if newest else "無時間欄位"
        return items
    except Exception as ex:
        diag["error"] = f"{type(ex).__name__}: {str(ex)[:100]}"
        log.warning(f"   {label} RSS 失敗: {ex}")
        return []


def source_health() -> dict:
    """主網址失敗但備援補上的、完全沒內容的，分開列出（試跑 Summary 用）。"""
    bases: dict[str, dict] = {}
    for label, d in DIAG.items():
        b = re.sub(r"\(alt\d*\)", "", label)
        x = bases.setdefault(b, {"primary_ok": False, "fresh": 0, "primary_err": ""})
        x["fresh"] += d.get("fresh", 0)
        if label == b:
            x["primary_ok"] = d.get("status") == 200
            x["primary_err"] = d.get("error", "")
    return {"rescued": sorted(b for b, x in bases.items() if not x["primary_ok"] and x["fresh"] > 0),
            "dead": sorted(b for b, x in bases.items() if x["fresh"] == 0),
            "quiet": sorted(b for b, x in bases.items() if x["primary_ok"] and x["fresh"] == 0)}


def _dedupe(items: list[dict]) -> list[dict]:
    """同一則新聞常被多個來源／Google News 重複收錄：依網址與標題前 60 字去重，保留先出現的。"""
    seen_u, seen_t, out = set(), set(), []
    for it in items:
        key = re.sub(r"[^a-z0-9]+", "", re.sub(r"\s+[-–|]\s+[^-–|]+$", "", it["title"].lower()))[:60]
        if (it["url"] and it["url"] in seen_u) or (key and key in seen_t):
            continue
        seen_u.add(it["url"]); seen_t.add(key); out.append(it)
    return out


def fetch_all() -> list[dict]:
    results = []
    for label, rss_url in SOURCES:
        items = _parse(rss_url, label)

        # 官方源條目不足 → 依序嘗試備用網址，條目「併入」（不丟掉官方源已抓到的）
        if len(items) < 2:
            seen = {it["url"] for it in items}
            for i, alt in enumerate(FALLBACKS.get(label, []), 1):
                log.info(f"   {label} 條目不足，嘗試備用源 {i}...")
                for it in _parse(alt, f"{label}(alt{i})"):
                    if it["url"] not in seen:
                        items.append(it)
                        seen.add(it["url"])
                if len(items) >= 3:
                    break

        if items:
            log.info(f"   ✓ {label}: {len(items)} 則")
        else:
            log.warning(f"   ✗ {label}: 0 則（跳過）")

        results.extend(items)
        time.sleep(1.0)

    results = _dedupe(results)
    total = len(results)
    log.info(f"抓取完成，共 {total} 則（已去除重複）")

    # 保底：若總量太少，返回基本提示讓 AI 知道數據不足
    if total < 5:
        log.error("抓取數據嚴重不足！請檢查網路或 RSS 源")

    return results
