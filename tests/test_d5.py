import os, sys, types
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
sys.modules.setdefault("edge_tts", types.ModuleType("edge_tts"))
import speech_est as S
import tts

# 1 空字串
assert S.estimate_seconds("") == 0
# 2 150 個詞 ≈ 60 秒
w150 = " ".join(["word"] * 150)
assert 57 <= S.estimate_seconds(w150) <= 63, S.estimate_seconds(w150)
# 3 句末與段間停頓：10 句 × 10 詞
sent = "one two three four five six seven eight nine ten."
t = " ".join([sent] * 10)
assert 40 <= S.estimate_seconds(t) <= 46, S.estimate_seconds(t)
two_paras = "Hello there.\n\nGood morning."
one_para = "Hello there. Good morning."
assert S.estimate_seconds(two_paras) >= S.estimate_seconds(one_para)
# 4 數字、5G、千分位、百分比各算一個詞；逐字母代號每個字母一個詞
assert S.estimate_seconds(" ".join(["1,200"] * 100)) == S.estimate_seconds(" ".join(["5G"] * 100)) == 40
assert S.estimate_seconds(" ".join(["V Z"] * 50)) == 40
# 5 網址與 markdown 符號不念、不計
assert S.estimate_seconds("**bold** https://example.com/a/b word") == S.estimate_seconds("bold word")
# 6 中文舊係數保留（舊測試相容）
assert S.estimate_seconds("測試" * 100) == int(200 * 0.223)
# 7 tts 模組沿用同一個估算與清理
assert tts.estimate_seconds is S.estimate_seconds or tts.estimate_seconds(t) == S.estimate_seconds(t)
assert tts._clean("# Title\n\n\n\nText https://x.y") == "Title\n\nText"
# 8 英文語音
assert tts.VOICE.startswith("en-") and tts.VOICE.endswith("Neural"), tts.VOICE
assert tts.RATE == "+0%" and tts.VOLUME == "+0%"
# 9 實際稿件規模：700 詞應落在 4.5–5.5 分
long = "\n\n".join([" ".join(["alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon."] * 2)] * 17)[:]
n = len(long.split()); sec = S.estimate_seconds(long)
assert 0.36 * n <= sec <= 0.50 * n, (n, sec)
print("D5 ALL OK")
