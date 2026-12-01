"""
給讀者看的版本更新紀錄（白話、一句話）。開發者的詳細紀錄在 CHANGELOG.md。
每次發版在 UPDATES 最後加一筆：(日期, 版本, 一句白話)。
  - R2 文稿頁底部會累積顯示全部紀錄（新的在上）。
  - 發版後 SPEAK_DAYS 天內的日更集數，會口播最新一筆（只有一句）。
日期要填「實際上線的日期」（美東交易日），過了口播期就不會再念。
"""
from datetime import date

__version__ = "1.10.4"
SPEAK_DAYS = 3

UPDATES: list[tuple[str, str, str]] = [
    # D4c：基底專案的更新紀錄不再出現在 Wavesgate；之後只有 Wavesgate 自己的紀錄才加在這裡。
]


def spoken_line(slot_iso: str) -> str:
    try:
        d = date.fromisoformat(slot_iso)
    except Exception:
        return ""
    recent = [(dt, v, t) for dt, v, t in UPDATES if 0 <= (d - date.fromisoformat(dt)).days < SPEAK_DAYS]
    if not recent:
        return ""
    dt, v, t = recent[-1]
    return f"另外跟大家報告一下，本節目有更新：{t}"


def render_md() -> str:
    if not UPDATES:
        return ""
    lines = ["## 版本更新紀錄", ""]
    lines += [f"- **v{v}**（{dt}）：{t}" for dt, v, t in reversed(UPDATES)]
    return "\n".join(lines) + "\n"


def render_html() -> str:
    if not UPDATES:
        return ""
    import html as _h
    items = "".join(f"<li><strong>v{_h.escape(v)}</strong>（{dt}）：{_h.escape(t)}</li>" for dt, v, t in reversed(UPDATES))
    return f"<h2>版本更新紀錄</h2><ul>{items}</ul>"
