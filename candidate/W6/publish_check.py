"""W6：發布前檢查。

檢查四件事：有免責聲明、有來源、來源是 https 網址、沒有投資建議用語。
回傳問題代碼清單，全部通過時回傳空清單。
"""

from __future__ import annotations

import re
from urllib.parse import urlsplit

DISCLAIMER = "not investment advice"

ADVICE_PATTERNS = (
    "you should buy",
    "you should sell",
    "buy now",
    "sell now",
    "guaranteed return",
)


def _is_https(source: str) -> bool:
    """來源必須是完整的 https 網址。"""
    if not source:
        return False
    parts = urlsplit(source.strip())
    return parts.scheme.lower() == "https" and bool(parts.netloc)


def check_publishable(script: str, sources) -> list:
    """回傳問題代碼：missing_disclaimer / no_sources / bad_source / advice_language。"""
    problems = []
    text = re.sub(r"\s+", " ", script or "").lower()

    if DISCLAIMER not in text:
        problems.append("missing_disclaimer")

    source_list = [source for source in (sources or []) if source]
    if not source_list:
        problems.append("no_sources")
    elif not all(_is_https(source) for source in source_list):
        problems.append("bad_source")

    if any(pattern in text for pattern in ADVICE_PATTERNS):
        problems.append("advice_language")

    return problems
