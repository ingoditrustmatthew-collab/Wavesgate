"""D4a 驗收：guard / episode 支援英文稿，中文行為不變。離線執行，不連網、不呼叫 AI。
由人類維護；工具不得修改（見 AGENTS.md 與 PROTECTED.sha256）。"""
import importlib, os, re, sys, types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
for _m in ("feedparser", "requests", "edge_tts"):
    try:
        importlib.import_module(_m)
    except ImportError:
        sys.modules[_m] = types.ModuleType(_m)
import guard as G, episode as E

def sents(text):
    return [s for p in G.split_body(text) for s in p]

# 1. 英文切句
t = "Verizon is in talks to buy Fidium for $6.5 billion. The deal follows the $20 billion Frontier takeover! Is more coming?"
assert sents(t) == ["Verizon is in talks to buy Fidium for $6.5 billion.",
                    "The deal follows the $20 billion Frontier takeover!", "Is more coming?"], sents(t)
assert len(sents("Regulators in the U.S. Senate backed it. Next item follows.")) == 2
assert len(sents("Nokia Corp. said revenue rose 3.5% in Q3. Ericsson Inc. disagreed.")) == 2
assert len(sents("Sales in the U.S. market grew. Analysts agreed.")) == 2
assert len(sents("Mr. Smith of Acme Ltd. spoke, e.g. about 5G. Then the call ended.")) == 2
assert sents("5G adoption hit 3.5% last year【N1】. Next sentence【N2】.") == ["5G adoption hit 3.5% last year【N1】.", "Next sentence【N2】."]
# 中文與段落
assert sents("你好。再見！真的嗎？") == ["你好。", "再見！", "真的嗎？"]
assert len(G.split_body("First para here.\n\nSecond para here. Another one.")) == 2
# 2. 還原
for x in ("Verizon is in talks. The deal is big! Is more coming?", "第一句。第二句！第三句？", "Mixed 句子。Then English follows. 再來中文。"):
    assert G.join_body(G.split_body(x)) == x, (x, G.join_body(G.split_body(x)))

# 3. 標記歸位
assert E._normalize_marks("Text here. 【N1】") == "Text here【N1】."
assert E._normalize_marks("Text here.【N2、N3】 Next.") == "Text here【N2、N3】. Next."
assert E._normalize_marks("中文句子。【N1】") == "中文句子【N1】。"
assert E._normalize_marks("Already fine【N1】.") == "Already fine【N1】."
assert E._normalize_marks("Grew 3.5% in Q3【N1】.") == "Grew 3.5% in Q3【N1】."

# 4. 英文稿的數字檢查與刪句（不開 AI 審稿）
src = "Verizon reportedly entered talks over a deal worth $6 billion to acquire Fidium. Nokia won a Dutch utility contract."
notes = "N1. [Mobile World Live] Verizon in talks to buy Fidium for $6 billion\nN2. [x] Analysts expect a windfall\nN3. [y] Nokia won a Dutch utility contract"
body = ("Verizon is in talks to buy Fidium for $6 billion【N1】. Analysts expect a $50 billion windfall【N2】. "
        "Nokia won a Dutch utility contract【N3】.")
out, rep = G.clean_body(body, [src], notes, "gemini", enable_audit=False)
assert "Verizon" in out and "Nokia" in out and "$50 billion" not in out and "Analysts" not in out, out
assert ". Nokia" in out, "句子之間要有空格：" + out
assert rep["removed"] == 1 and rep["sentences"] == 3, rep

# 5. 英文稿的混串／放錯主題刪句
def mk(i, g, fact, score=3):
    return {"id": i, "group": g, "fact": fact, "background": "無", "impact": "無", "score": score, "bucket": "X"}
ns = [mk(1, "AI", "Nvidia CEO Jensen Huang exits board of Acme chipmaker", 5),
      mk(2, "Metals", "Copper acute shortage warns Chile mining ministry", 3),
      mk(3, "AI", "Nvidia Jensen Huang sells shares Acme chipmaker board", 3),
      mk(4, "AI", "TSMC raises capex forecast", 4), mk(5, "AI", "Micron memory prices rise", 4),
      mk(6, "Metals", "Gold hits record high Kitco", 3)]
eb = ("Nvidia CEO Jensen Huang exits the board of Acme chipmaker【N1、N2】. Nvidia's CEO is leaving the Acme board【N1】. "
      "He also sold shares【N3】. TSMC raised its capex forecast【N4】. Micron memory prices are rising【N5】. Gold hit a record high【N6】.")
o2, rem = E._drop_mixed_and_misplaced(eb, ns)
assert any("串了" in r["why"] for r in rem) and any("放錯" in r["why"] for r in rem), rem
assert "TSMC" in o2 and "Gold hit" not in o2 and "exits the board" not in o2, o2
o3, rem3 = E._drop_mixed_and_misplaced("He left and sold shares【N1、N3】.", ns)
assert not rem3 and "sold shares" in o3

# 6. _fix_english：英文稿原樣、中文稿照舊
en = "Revenue reached 104 billion USD, up 3 percent in April. Lawmakers said oil prices could rise."
b, left = E._fix_english(en)
assert b == en and left == [], (b, left)
b2, _ = E._fix_english("營收達到104 billion USD，另有 3 million USD 的費用。")
assert "104 billion 美元" in b2 and "USD" not in b2
b3, _ = E._fix_english("格林ville 與 oil prices 上漲。")
assert "格林維爾" in b3 and "油價" in b3
print("D4a ALL OK")
