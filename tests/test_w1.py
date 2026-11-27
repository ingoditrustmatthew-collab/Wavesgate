import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _load import load
m = load("candidate/W1/sources.py", "w1")
S = m.SOURCES
CATS = {"telecom", "optical", "satellite", "policy", "vendor", "finance"}
assert len(S) >= 12, f"至少 12 個來源，目前 {len(S)}"
for s in S:
    assert set(s) >= {"name", "url", "category"}, s
    assert s["url"].startswith("https://"), s
    assert s["category"] in CATS, s
assert len({s["url"] for s in S}) == len(S), "來源網址不可重複"
assert {"telecom", "optical", "satellite", "policy", "finance"} <= {s["category"] for s in S}, "類別不齊"
# normalize_title
assert m.normalize_title("Nokia Wins $1.2 Billion 5G Deal - Light Reading") == m.normalize_title("Nokia wins $1.2 billion 5G deal")
# dedupe：標題（去來源尾巴、大小寫、標點）或連結（去追蹤參數）相同視為重複，保留第一則並維持順序
items = [
    {"title": "Nokia wins $1.2 billion 5G deal", "link": "https://a.com/1", "source": "A"},
    {"title": "Nokia Wins $1.2 Billion 5G Deal - Light Reading", "link": "https://b.com/2", "source": "B"},
    {"title": "Ciena reports record optical revenue", "link": "https://c.com/3", "source": "C"},
    {"title": "Something else entirely", "link": "https://a.com/1?utm_source=x", "source": "D"},
    {"title": "FCC schedules spectrum auction", "link": "https://d.com/4", "source": "E"},
]
d = m.dedupe(items)
assert [x["source"] for x in d] == ["A", "C", "E"], [x["source"] for x in d]
# fetch_all：用注入的 fetch，單一來源失敗不能讓整體失敗
subset = [{"name": "ok", "url": "https://ok.example/rss", "category": "telecom"},
          {"name": "bad", "url": "https://bad.example/rss", "category": "optical"}]
def fake(url):
    if "bad" in url:
        raise TimeoutError("boom")
    return [{"title": "T", "link": "https://ok.example/1", "source": "ok"}]
items, errors = m.fetch_all(fake, sources=subset)
assert len(items) == 1 and errors == ["bad"], (items, errors)
print("W1 ALL OK")
