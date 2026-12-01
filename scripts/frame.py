"""
節目的固定框架（v1.9.0）：開場、風險提醒、AI 署名、結尾祝福，全部由程式寫，不交給 AI。
這樣三地時間、日期、署名都不會被 AI 寫錯，而且署名反映的是「這一集實際上誰做了什麼」。
D4c：固定文字改成英文（texts_en.py），日期與時間改成英文寫法；價格段仍由 prices.py 負責。
"""
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import market
from texts_en import BLESSING, HEALTH, INTRO, RISK, TAIL

__version__ = "1.9.0"

ET = ZoneInfo("America/New_York")
PT = ZoneInfo("America/Los_Angeles")


def date_en(d: date) -> str:
    """Monday, November 30（星期與月份全名、日不補零；不依賴系統語系）。"""
    return f"{d.strftime('%A')}, {d.strftime('%B')} {d.day}"


def time_en(dt: datetime) -> str:
    """12 小時制：10:04 PM、12:05 AM、12:00 PM。"""
    hour = dt.hour % 12 or 12
    return f"{hour}:{dt.minute:02d} {'AM' if dt.hour < 12 else 'PM'}"


def opening(now_utc: datetime, mode: str, slot: date) -> str:
    et, pt = now_utc.astimezone(ET), now_utc.astimezone(PT)
    parts = [INTRO,
             f"It is {time_en(et)} in New York, {time_en(pt)} in San Francisco and "
             f"{time_en(now_utc.astimezone(timezone.utc))} UTC."]
    if mode == "daily":
        parts.append(f"This is the briefing for {date_en(slot)}.")
    elif mode == "holiday":
        why = "the weekend" if slot.weekday() >= 5 else "a market holiday"
        parts.append(f"Today is {date_en(slot)}, and US markets are closed for {why}, so this is a short briefing.")
        parts.append(f"The next US trading day is {date_en(market.next_trading_day(slot))}.")
    elif mode == "review":
        parts.append("This episode is the weekly review of the week's main threads.")
    elif mode == "preview":
        parts.append("This episode is the look-ahead: this week's threads and what to watch next week.")
    return " ".join(parts)


def vendor(provider: str, model: str = "") -> str:
    p, m = (provider or "").lower(), (model or "").lower()
    if p == "gemini":
        return "Google's Gemini model"
    if p == "groq" and "qwen" in m:
        return "Alibaba's Qwen model, running on Groq"
    if p == "groq":
        return "OpenAI's open-source gpt-oss model, running on Groq" if "gpt-oss" in m else "an open-source model on Groq"
    if p == "cloudflare":
        return "Meta's Llama model, running on Cloudflare" if "llama" in m else "an open-source model on Cloudflare"
    if p == "openrouter":
        return "a free model on OpenRouter"
    if p == "deepseek":
        return "the DeepSeek model"
    return provider or "an AI model"


def credits(used: dict) -> str:
    """used 的格式見 episode.py。只講實際發生的事。"""
    parts: list[str] = []
    groups = used.get("groups") or []
    if groups:
        by: dict[str, list[str]] = {}
        for g in groups:                                  # 同一個模型負責的主題併成一句，避免署名太長
            v = vendor(g["provider"], g.get("model", ""))
            name = g["name"]
            if g.get("planned") and g["planned"] != g["provider"]:
                name += f" (originally assigned to {vendor(g['planned'])}, which was replaced)"
            by.setdefault(v, []).append(name)
        parts.append("For the news notes, " + "; ".join(f"{v} handled {', '.join(ns)}" for v, ns in by.items()))
    w = used.get("writer")
    if used.get("safe_mode"):
        parts.append("the script of this episode was not written by AI; the program assembled it directly "
                     "from the news notes, so the wording is plain")
    elif w:
        parts.append(("the full script was written by " if groups else "the script was written by ")
                     + vendor(w["provider"], w.get("model", "")))
    a = used.get("auditor")
    status = used.get("audit_status", "")
    if a and status == "ok":
        parts.append(f"the script was then checked against the news by {vendor(a['provider'], a.get('model', ''))}")
    elif a and status == "same_model":
        parts.append("the script was checked by the same model, which is less independent")
    elif status in ("skipped", "unreliable"):
        parts.append("the cross-check could not be completed or was unreliable, so it was not used")
    n = used.get("removed") or 0
    parts.append("a program checked every number"
                 + (f" and removed {n} sentence{'s' if n != 1 else ''} that could not be matched to the news" if n > 0 else ""))
    parts.append("the voice is synthesized by Microsoft Edge text-to-speech")
    return ("A quick note on how this episode was made. " + "; ".join(p for p in parts if p)
            + ". This content is for information only, and corrections are welcome.")


def closing(mode: str, used: dict) -> str:
    return "\n\n".join([RISK, HEALTH, credits(used), BLESSING + " " + TAIL.get(mode, TAIL["daily"])])
