import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _load import load
m = load("candidate/W3/tickers.py", "w3")
T = m.TICKER_MAP
assert len(T) >= 20, f"至少 20 家，目前 {len(T)}"
for k, v in T.items():
    assert isinstance(k, str) and v.isupper() and 1 <= len(v) <= 5, (k, v)
for name, tk in {"Nokia": "NOK", "Ericsson": "ERIC", "Keysight": "KEYS", "Viavi": "VIAV", "Corning": "GLW",
                 "Ciena": "CIEN", "American Tower": "AMT", "AST SpaceMobile": "ASTS", "Verizon": "VZ",
                 "AT&T": "T", "T-Mobile": "TMUS"}.items():
    assert T.get(name) == tk, f"{name} 應為 {tk}，目前 {T.get(name)}"
f = m.find_companies
assert f("Nokia and Ericsson win deals; Nokia expands") == ["NOK", "ERIC"]
assert f("Keysight and Viavi test tools") == ["KEYS", "VIAV"]
assert f("AST SpaceMobile and American Tower") == ["ASTS", "AMT"]
assert f("AT&T wins a contract") == ["T"]
assert f("The company said nothing about it") == []
assert f("Ciencia is a Spanish word") == [], "不可用子字串比對"
assert f("NOKIA announces") == ["NOK"] or f("NOKIA announces") == [], "大小寫處理需一致（可標或不標，但不可報錯）"
print("W3 ALL OK")
