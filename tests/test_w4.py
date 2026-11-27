import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _load import load
m = load("candidate/W4/numcheck_en.py", "w4")
e = m.extract_numbers("Nokia won a $1.8 billion deal, up 12%, across 1,200 sites and $450 million in options")
assert {1.8e9, 12.0, 1200.0, 4.5e8} <= set(e), e
assert not (set(m.extract_numbers("5G and 6G with Q3 results in 2026 using 3GPP")) - set()), "5G、Q3、年份、3GPP 不可當數字"
a = m.allowed_values("Nokia won $1.8 billion", "up 12 percent", "1,200 sites")
assert {1.8e9, 12.0, 1200.0} <= set(a), a
assert m.check_text("Revenue rose 12% to $1.8 billion", {12.0, 1.8e9}) == []
assert m.check_text("Revenue rose 13% to $1.8 billion", {12.0, 1.8e9}) == [13.0]
assert m.check_text("Revenue was $1.805 billion", {1.8e9}) == [], "0.5% 內容許"
assert m.check_text("Revenue was $1.9 billion", {1.8e9}) == [1.9e9]
assert m.check_text("5G and 3 vendors in 2026 during Q3", set()) == [], "小整數、年份、5G、Q3 不誤報"
print("W4 ALL OK")
