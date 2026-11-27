import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _load import load
m = load("candidate/W5/subs.py", "w5")
want = "1\n00:00:00,000 --> 00:00:03,500\nHello\n\n2\n00:00:03,500 --> 00:00:05,750\nWorld\n\n"
assert m.to_srt([("Hello", 3.5), ("World", 2.25)]) == want
assert m.to_srt([("A", 3661.5)]).startswith("1\n00:00:00,000 --> 01:01:01,500\n")
text = ("Wavesgate brings you the day's telecom and network news. Nokia announced a large order from a European carrier, "
        "and Ciena reported strong optical demand. The FCC will schedule a spectrum auction later this year. Stay curious.")
segs = m.split_sentences(text, max_chars=70)
assert all(len(s) <= 70 for s in segs), [len(s) for s in segs]
assert " ".join(segs).split() == text.split(), "切段後不可掉字"
words150 = " ".join(["word"] * 150)
sec = m.estimate_seconds(words150)
assert 50 <= sec <= 70, f"150 字約 60 秒，目前 {sec}"
assert m.estimate_seconds("") == 0
print("W5 ALL OK")
