"""W2：英文主題分類（N1–N6、F1、X）。

規則式關鍵字計分，不呼叫網路或 AI。同分時依 _PRIORITY 的順序決定。
"""

from __future__ import annotations

import re

# 類別說明：
#   N1 RAN 與 5G/6G　N2 營運商網路部署/故障　N3 光纖與光通訊
#   N4 衛星/NTN/直連手機　N5 頻譜與政策　N6 測試量測與廠商
#   F1 市場與公司（財報、併購、指引、訂單）　X 無法分類
_PRIORITY = ("F1", "N1", "N2", "N3", "N4", "N5", "N6")

_KEYWORDS = {
    "N1": [
        ("open ran", 6),
        ("o-ran", 6),
        ("radio access network", 6),
        ("5g-advanced", 5),
        ("5g", 4),
        ("6g", 4),
        ("ran", 3),
        ("massive mimo", 4),
        ("network slicing", 3),
        ("baseband", 3),
        ("trial", 2),
        ("radio", 2),
        ("antenna", 2),
    ],
    "N2": [
        ("outage", 6),
        ("network upgrade", 6),
        ("service disruption", 6),
        ("network failure", 6),
        ("5g standalone", 5),
        ("rollout", 3),
        ("deployment", 3),
        ("deploy", 2),
        ("coverage", 3),
        ("downtime", 4),
        ("fault", 3),
        ("core network", 3),
        ("backhaul", 2),
        ("roaming", 2),
        ("subscriber", 2),
    ],
    "N3": [
        ("subsea cable", 6),
        ("optical", 5),
        ("dwdm", 5),
        ("fiber", 4),
        ("fibre", 4),
        ("subsea", 4),
        ("photonic", 4),
        ("wave division", 4),
        ("transatlantic", 3),
        ("transponder", 3),
        ("cable route", 3),
        ("data center", 2),
        ("laser", 2),
    ],
    "N4": [
        ("direct-to-cell", 6),
        ("direct to cell", 6),
        ("ntn", 5),
        ("starlink", 5),
        ("spacemobile", 5),
        ("satellite", 4),
        ("satellites", 4),
        ("vsat", 4),
        ("constellation", 3),
        ("ground station", 3),
    ],
    "N5": [
        ("spectrum sharing", 5),
        ("spectrum", 5),
        ("mmwave", 5),
        ("fcc", 5),
        ("ofcom", 5),
        ("ntia", 5),
        ("auction", 4),
        ("c-band", 4),
        ("regulator", 4),
        ("net neutrality", 4),
        ("consultation", 3),
        ("allocation", 3),
        ("policy", 3),
        ("licence", 3),
        ("license", 3),
    ],
    "N6": [
        ("test platform", 5),
        ("test tool", 5),
        ("test equipment", 5),
        ("channel emulation", 5),
        ("network tester", 5),
        ("keysight", 5),
        ("viavi", 5),
        ("anritsu", 5),
        ("rohde & schwarz", 5),
        ("field test", 4),
        ("conformance test", 4),
        ("emulation", 3),
        ("measurement", 3),
        ("calibration", 3),
        ("inspection", 2),
        ("test", 2),
    ],
    "F1": [
        ("quarterly results", 6),
        ("quarterly earnings", 6),
        ("shares jump", 6),
        ("shares rise", 6),
        ("shares fall", 6),
        ("shares surge", 6),
        ("guidance", 6),
        ("earnings", 6),
        ("acquire", 6),
        ("acquisition", 6),
        ("merger", 6),
        ("buyback", 5),
        ("revenue", 4),
        ("profit", 4),
        ("beat estimates", 4),
        ("market cap", 4),
        ("dividend", 4),
        ("ipo", 4),
        ("stock", 3),
        ("investor", 3),
        ("full-year", 3),
        ("fiscal", 3),
        ("deal", 2),
    ],
}


def _compile(token: str) -> re.Pattern:
    """以英數字邊界比對，避免 ran 命中 France、test 命中 contest。"""
    return re.compile(
        r"(?<![a-z0-9])" + re.escape(token) + r"(?![a-z0-9])", re.IGNORECASE
    )


_PATTERNS = {
    category: [(_compile(token), weight) for token, weight in tokens]
    for category, tokens in _KEYWORDS.items()
}


def score(text: str) -> dict:
    """回傳各類別的分數，方便除錯與人工檢查。"""
    lowered = re.sub(r"\s+", " ", (text or "").lower())
    return {
        category: sum(weight for pattern, weight in patterns if pattern.search(lowered))
        for category, patterns in _PATTERNS.items()
    }


def classify(title: str, summary: str = "") -> str:
    """把標題與摘要分到 N1–N6 或 F1；沒有足夠線索時回傳 X。"""
    text = f"{title or ''} {summary or ''}".strip()
    if not text:
        return "X"

    scores = score(text)
    best = max(scores.values())
    if best <= 0:
        return "X"
    for category in _PRIORITY:
        if scores[category] == best:
            return category
    return "X"
