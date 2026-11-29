"""W4：英文數字核對。

抽出文章中的數字，確認每個數字都能在素材中找到；相對誤差 0.5% 內視為相同。
忽略 5G/6G、Q3、3GPP、年份（1900–2100 的無單位整數）與無單位小數字。
"""

from __future__ import annotations

import re

_MULTIPLIERS = {
    "trillion": 1e12,
    "billion": 1e9,
    "bn": 1e9,
    "million": 1e6,
    "mn": 1e6,
    "thousand": 1e3,
    "k": 1e3,
    "m": 1e6,
    "b": 1e9,
}

_UNIT_WORDS = "trillion|billion|million|thousand|bn|mn|k|m|b"

_NUMBER_RE = re.compile(
    r"(?<![A-Za-z0-9])"  # 前面緊接英數就跳過，排除 Q3、3GPP 這類寫法
    r"(?P<currency>\$)?"
    r"(?P<number>\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)"
    r"(?P<unit>%|\s?(?:percent|" + _UNIT_WORDS + r")\b)?",
    re.IGNORECASE,
)

_TOLERANCE = 0.005


def _value(raw: str, unit: str) -> float:
    """把字串數字轉成浮點數；逗號視為千分位，單位字換算成倍數。"""
    number = float(raw.replace(",", ""))
    unit = (unit or "").strip().lower()
    if unit:
        return number * _MULTIPLIERS.get(unit, 1.0)
    return number


def _keep(raw: str, currency: str, unit: str, value: float) -> bool:
    """判斷這個數字是否該保留（不是 5G、年份或無單位小數字）。"""
    if unit:
        return True
    if currency:
        return True
    if float(raw.replace(",", "")).is_integer():
        if 1900 <= value <= 2100:
            return False  # 年份
        if abs(value) >= 100:
            return True  # 1,200 sites 這類具體數量
        return False  # 3 vendors 這類小數字
    return abs(value) >= 100


def extract_numbers(text: str) -> set:
    """回傳文中可核對的數字集合（已換算 billion/million 與百分比）。"""
    found = set()
    if not text:
        return found

    for match in _NUMBER_RE.finditer(text):
        currency = match.group("currency")
        unit = match.group("unit")
        raw = match.group("number")
        tail = text[match.end():]

        # 5G、6G、3GPP：數字後面直接黏著字母，且不是單位字。
        if not unit and re.match(r"[A-Za-z]", tail):
            continue

        value = _value(raw, unit)
        if _keep(raw, currency, unit, value):
            found.add(float(value))
    return found


def allowed_values(*texts: str) -> set:
    """把多段素材合併成允許的數字集合（含 "12 percent" 這類寫法）。"""
    allowed = set()
    for text in texts:
        allowed |= extract_numbers(text)
    return allowed


def _close(value: float, allowed: float) -> bool:
    """相對誤差 0.5% 內視為同一個數字。"""
    if allowed == 0:
        return value == 0
    return abs(value - allowed) <= _TOLERANCE * abs(allowed)


def check_text(text: str, allowed) -> list:
    """回傳在素材中找不到對應的數字，由小到大排序。"""
    allowed = set(allowed or ())
    missing = [
        value
        for value in sorted(extract_numbers(text))
        if not any(_close(value, candidate) for candidate in allowed)
    ]
    return missing
