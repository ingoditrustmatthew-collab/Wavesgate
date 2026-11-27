# AGENTS.md — Wavesgate 給所有 AI 編程工具的共同規則（Freebuff、Cursor、OpenCode、dsh、Antigravity、Lemon Code、Copilot…）

專案：Wavesgate — Daily Telecom & Network Brief（英語、每日 5–6 分鐘的電信/網路/測試新聞＋相關上市公司資訊播客）。
同時是「AI 工具評測場」：同一張任務單交給不同工具，用同一組自動測試評分。

## 絕對規則
1. **一個任務、一個改動**：只做任務單寫的事，不順手重構、不整理格式。
2. **成品只放** `candidate/<任務編號>/` 指定的檔名（見 `tasks/`），不要放別處。
3. **不准修改** `tests/`、`PROTECTED.sha256`、`tools/`、`.github/workflows/`。不准刪除或弱化測試去讓它通過。
4. **不准碰金鑰**：這個儲存庫沒有 Secrets，也不要要求。不要在任何檔案寫入 API 金鑰、權杖、密碼。
5. **自己先跑測試**：`python tests/test_w<編號>.py` 與 `python tests/test_protected.py`，兩個都通過才算完成。
6. **不編造**：沒跑過的測試不要說跑過；沒法確認的事（價格、額度、股票代號對照）要標「未確認」。
7. 只用 Python 標準函式庫（W1 的實際抓取才可用 `feedparser`，但測試只用注入的 fetch，不需要網路）。
8. 分支名：`<工具>/<任務編號>`，例如 `cursor/W3`。一個工具一個分支，不要動別人的分支。

## 內容原則（會寫進成品的）
- 英文內容；金額用美元，例如 `$1.8 billion`。
- 措辭中立，不給買賣建議；每集結尾有「not investment advice」聲明。
- 只標新聞裡真的出現的上市公司；對照表由人類最後審。

## 回報格式
- 改了哪些檔案；測試輸出最後幾行；沒做到或不確定的事；估計花的時間與額度（工具看得到才寫）。
