import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _load import load
m = load("candidate/W2/topics_en.py", "w2")
CASES = [
 ("Ericsson and Telstra trial 6G RAN with AI-native radio", "N1"),
 ("Verizon outage knocks out service across the Midwest", "N2"),
 ("Corning expands optical fiber capacity for AI data centers", "N3"),
 ("AST SpaceMobile launches new direct-to-cell satellites", "N4"),
 ("FCC schedules upper C-band spectrum auction", "N5"),
 ("Keysight unveils new 6G test platform for channel emulation", "N6"),
 ("Nokia raises full-year guidance after strong quarterly earnings", "F1"),
 ("Open RAN deployment expands at Vodafone sites", "N1"),
 ("Subsea cable consortium announces new transatlantic fiber route", "N3"),
 ("Ofcom opens consultation on mmWave spectrum sharing", "N5"),
 ("Viavi launches handheld fiber inspection and test tool", "N6"),
 ("Starlink direct-to-cell service adds new carrier partner", "N4"),
 ("T-Mobile network upgrade completes 5G standalone rollout", "N2"),
 ("Amphenol to acquire cable maker in $2 billion deal", "F1"),
 ("Lumentum shares jump after quarterly results beat estimates", "F1"),
]
ok = sum(1 for t, e in CASES if m.classify(t, "") == e)
assert ok >= 13, f"15 題至少答對 13 題，目前 {ok}"
assert m.classify("", "") == "X" and m.classify("Local bakery opens new store", "") == "X"
assert m.classify("5G", "RAN trial") in {"N1", "N2", "N3", "N4", "N5", "N6", "F1", "X"}
print(f"W2 ALL OK（{ok}/15）")
