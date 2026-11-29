"""W1：來源清單、標題正規化、去重、容錯抓取。

未驗證：以下公開 RSS 網址為憑記憶整理的清單，實際可用性待 W1 真實抓取時確認。
本模組只用 Python 標準函式庫；測試以注入的 fetch 執行，不需要網路。
"""

from __future__ import annotations

import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SOURCES = [
    # telecom
    {"name": "RCR Wireless", "url": "https://www.rcrwireless.com/feed", "category": "telecom"},
    {"name": "Light Reading", "url": "https://www.lightreading.com/rss.xml", "category": "telecom"},
    {"name": "Mobile World Live", "url": "https://www.mobileworldlive.com/feed", "category": "telecom"},
    {"name": "Fierce Wireless", "url": "https://www.fiercewireless.com/rss/xml", "category": "telecom"},
    {"name": "SDxCentral", "url": "https://www.sdxcentral.com/feed/", "category": "telecom"},
    {"name": "Telecoms.com", "url": "https://www.telecoms.com/feed", "category": "telecom"},
    # optical
    {"name": "Lightwave", "url": "https://www.lightwaveonline.com/rss", "category": "optical"},
    {"name": "Fibre Systems", "url": "https://www.fibre-systems.com/rss.xml", "category": "optical"},
    # satellite
    {"name": "Via Satellite", "url": "https://www.satellitetoday.com/feed/", "category": "satellite"},
    {"name": "SpaceNews", "url": "https://spacenews.com/feed/", "category": "satellite"},
    # policy
    {"name": "FCC", "url": "https://www.fcc.gov/news-events/rss", "category": "policy"},
    {"name": "NTIA", "url": "https://www.ntia.gov/rss.xml", "category": "policy"},
    {"name": "Ofcom", "url": "https://www.ofcom.org.uk/rss", "category": "policy"},
    # finance
    {"name": "CNBC Technology", "url": "https://www.cnbc.com/id/19854910/device/rss/rss.html", "category": "finance"},
    {"name": "MarketWatch Top Stories", "url": "https://feeds.marketwatch.com/marketwatch/topstories/", "category": "finance"},
    # vendor
    {"name": "Keysight", "url": "https://www.keysight.com/us/en/rss.xml", "category": "vendor"},
    {"name": "Viavi Solutions", "url": "https://www.viavisolutions.com/en-us/rss.xml", "category": "vendor"},
]

_TRACKING_PREFIXES = ("utm_",)
_TRACKING_KEYS = {"fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source"}


def normalize_title(title: str) -> str:
    """把標題轉成可比較的形式：去來源尾巴、大小寫、標點，並壓縮空白。"""
    if not title:
        return ""
    text = title.strip()
    # 常見格式：「標題 - 來源名稱」；只取第一個分隔點前的標題本體。
    text = re.split(r"\s+[-\u2013\u2014]\s+", text, maxsplit=1)[0]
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
