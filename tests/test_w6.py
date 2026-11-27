import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _load import load
m = load("candidate/W6/publish_check.py", "w6")
good = "Today in telecom... This is general information, not investment advice."
src = ["https://www.lightreading.com/a", "https://www.fcc.gov/b"]
assert m.check_publishable(good, src) == []
assert set(m.check_publishable("Today in telecom...", src)) == {"missing_disclaimer"}
assert set(m.check_publishable(good, [])) == {"no_sources"}
assert set(m.check_publishable(good, ["ftp://x", "not a url"])) == {"bad_source"}
assert set(m.check_publishable(good + " You should buy ACME now.", src)) == {"advice_language"}
assert set(m.check_publishable("You should sell everything.", [])) == {"missing_disclaimer", "no_sources", "advice_language"}
assert m.check_publishable(good.upper(), src) == [], "免責聲明比對不分大小寫"
print("W6 ALL OK")
