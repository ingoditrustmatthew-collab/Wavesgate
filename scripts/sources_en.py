"""W1：來源清單、標題正規化、去重、容錯抓取。

17 個來源的網址於 2026-11-28 逐一實測（HTTP 200 且有 item/entry）。
原本 404 或擋機器人的 7 個，改用 Google News 的搜尋 RSS；它的標題尾巴會帶
「 - 媒體名」，正好交給 normalize_title 處理。
本模組只用 Python 標準函式庫；測試以注入的 fetch 執行，不需要網路。
"""

from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

_GOOGLE_NEWS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"

SOURCES = [
    # telecom
    {"name": "RCR Wireless", "url": "https://rcrwireless.com/feed", "category": "telecom"},
    {"name": "Light Reading", "url": "https://www.lightreading.com/rss.xml", "category": "telecom"},
    {"name": "Mobile World Live", "url": "https://www.mobileworldlive.com/feed", "category": "telecom"},
    {"name": "Fierce Network", "url": "https://www.fierce-network.com/rss/xml", "category": "telecom"},
    {"name": "SDxCentral", "url": _GOOGLE_NEWS.format(query="site:sdxcentral.com+when:7d"), "category": "telecom"},
    {"name": "Telecoms.com", "url": _GOOGLE_NEWS.format(query="site:telecoms.com+when:7d"), "category": "telecom"},
    # optical
    {"name": "Lightwave", "url": _GOOGLE_NEWS.format(query="site:lightwaveonline.com+when:7d"), "category": "optical"},
    {"name": "Fibre Systems", "url": "https://www.fibre-systems.com/rss.xml", "category": "optical"},
    # satellite
    {"name": "Via Satellite", "url": "https://www.satellitetoday.com/feed/", "category": "satellite"},
    {"name": "SpaceNews", "url": "https://spacenews.com/feed/", "category": "satellite"},
    # policy
    {"name": "FCC", "url": _GOOGLE_NEWS.format(query="FCC+(spectrum+OR+wireless+OR+satellite)+when:7d"), "category": "policy"},
    {"name": "NTIA", "url": "https://www.ntia.gov/rss.xml", "category": "policy"},
    {"name": "Ofcom", "url": _GOOGLE_NEWS.format(query="Ofcom+(spectrum+OR+mobile+OR+telecoms)+when:7d"), "category": "policy"},
    # finance
    {"name": "CNBC Technology", "url": "https://www.cnbc.com/id/19854910/device/rss/rss.html", "category": "finance"},
    {"name": "MarketWatch Top Stories", "url": "https://feeds.content.dowjones.io/public/rss/mw_topstories", "category": "finance"},
    # vendor
    {"name": "Keysight", "url": _GOOGLE_NEWS.format(query="Keysight+when:7d"), "category": "vendor"},
    {"name": "Viavi Solutions", "url": _GOOGLE_NEWS.format(query="Viavi+Solutions+when:7d"), "category": "vendor"},
]

_TRACKING_PREFIXES = ("utm_",)
_TRACKING_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source"}

# 常見的「標題 - 來源名稱」分隔符，也包含 RSS 常用的直線。
_TITLE_SEPARATOR = re.compile(r"\s+[-\u2013\u2014|]\s+")

# 尾巴若含這些常見詞，多半是標題本體（例如 "A New Era"），不是來源名。
_STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "in", "on", "at", "to", "for", "with",
    "from", "by", "as", "is", "are", "was", "were", "will", "can", "new", "how",
    "why", "what", "this", "that", "its", "our", "your", "via", "after",
    "before", "over", "into", "than", "vs",
}


def _looks_like_source_name(tail: str) -> bool:
    """判斷最後一段像不像來源名：1–4 個詞、每詞開頭大寫、無數字、無常見詞。

    「Nokia - Q3 results」「Nokia - new CEO」都不符合，所以不會被誤砍。
    """
    words = tail.split()
    if not 1 <= len(words) <= 4:
        return False
    if any(character.isdigit() for character in tail):
        return False
    if not all(word[:1].isupper() for word in words):
        return False
    return not any(word.lower().strip(".") in _STOPWORDS for word in words)


def normalize_title(title: str) -> str:
    """把標題轉成可比較的形式：去掉結尾來源名、大小寫、標點，並壓縮空白。

    只去掉「最後一個分隔符」後面、看起來像來源名的那一段；不會把第一個
    分隔符之後的內容整段丟掉（否則「Nokia - Q3 results」會變成「nokia」）。
    """
    if not title:
        return ""
    text = title.strip()
    parts = _TITLE_SEPARATOR.split(text)
    if len(parts) >= 2 and _looks_like_source_name(parts[-1]):
        text = " ".join(parts[:-1])
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def _normalize_link(link: str) -> str:
    """去掉追蹤參數與 fragment，讓同一篇文章的不同連結視為相同。"""
    if not link:
        return ""
    parts = urlsplit(link.strip())
    query = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith(_TRACKING_PREFIXES)
        and key.lower() not in _TRACKING_KEYS
    ]
    path = parts.path.rstrip("/") or "/"
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), path, urlencode(query), "")
    )


def dedupe(items):
    """依正規化標題或正規化連結去重；保留第一則並維持原順序。"""
    seen_titles = set()
    seen_links = set()
    result = []

    for item in items:
        title_key = normalize_title(item.get("title", ""))
        link_key = _normalize_link(item.get("link", ""))

        if title_key and title_key in seen_titles:
            continue
        if link_key and link_key in seen_links:
            continue

        if title_key:
            seen_titles.add(title_key)
        if link_key:
            seen_links.add(link_key)
        result.append(item)

    return result


def fetch_all(fetch, sources=None):
    """逐一抓取來源；單一來源失敗只記入 errors，不影響其他來源。"""
    items = []
    errors = []

    for source in SOURCES if sources is None else sources:
        try:
            fetched = fetch(source["url"])
            if fetched is None:
                continue
            if isinstance(fetched, dict):
                fetched = fetched.get("items", [])
            for item in fetched:
                if "source" not in item:
                    item = dict(item)
                    item["source"] = source["name"]
                items.append(item)
        except Exception:
            errors.append(source["name"])

    return items, errors
