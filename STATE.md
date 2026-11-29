# STATE.md（上限 40 行；每次對話結尾更新）

更新：2026-11-28｜Wavesgate v0（W1–W6 完成＋W1/W3 修正，準備 Day 1 整合）

## 狀態
- 第 0 天：完成。repo `Wavesgate`（新帳號、目前公開）；Tests 綠燈
- W1–W6：OpenCode 單工具（`opencode/deepseek-v4.1-flash-free`）已全部完成並合併進 main，每張卡 CI 綠燈；只有 W4 重試 1 次
- W1/W3 修正：已合併（W1 標題尾巴判斷、W3 代號校正）；`guard` 綠燈，`tests/` 未動
- 成品：candidate/W1/sources.py、W2/topics_en.py、W3/tickers.py、W4/numcheck_en.py、W5/subs.py、W6/publish_check.py
- 來源存活檢查：`.github/workflows/check-feeds.yml`（手動觸發）已加入，尚未跑過
- 工具評測：暫停 A/B（使用者決定先跑通產品）；結果只代表「OpenCode＋該模型」組合，不下工具優劣結論
- 放主專案程式碼或帳單細節之前，必須先把 repo 改成私有
- 分支保護／secret scanning：未確認、暫不處理；靠 AGENTS.md 規則＋ guard 保護測試檔
- 注意：`score` job 測試失敗不會讓 CI 變紅（只寫進摘要），綠燈不等於 W 卡全過
- 主專案 v1.10.4 上傳驗證：等 Wavesgate 整合進度穩定後再做（使用者決定）
- dsh：暫不使用

## 待人工複審
- W3 股票代號表 56 筆：2026-11-27 已用 Yahoo／Nasdaq／stockanalysis 對照；DBRG、QRVO 已下市移除，CommScope→VISN、EchoStar SATS→ECHO、Telefónica TEF→TELFY（OTC）；Globalstar 收購進行中待查
- W1 的 17 個 RSS 網址未實測，接進流水線才知道哪些還活著
- OneDrive 那份舊副本（停在 8a31f0c）：刪掉其中的 .git，只留檔案當備份；工作目錄為 C:\dev\Wavesgate

## 下一步（Day 1）
1. 審 W3 代號表與 W1 網址清單
2. repo 改私有 → 加入 v1.10.4 FULL 基底（不含 feed.xml、episodes_queue.json）
3. Cloudflare 新帳號：wavesgate bucket、限權 token；Gemini/Groq 新 key → Actions Secrets
4. 整合任務卡（Claude 寫卡與驗收，OpenCode 施工）：換來源、換分類、英文提示詞、英文語音、獨立 feed；先試聽模式不發布

## 已知風險
- 工具額度/價格/隱私多數「未驗證」；Freebuff 對話與軌跡可能用於廣告/訓練 → repo 不放金鑰與個資
- 英文術語需使用者抽查；招聘站爬取違反條款（暫不做）
- 候選工具（Jules、Muse Code、Perplexity、Antigravity、Lemon Code、Copilot）全部未驗證，之後再評

## 使用者時段
- 上班日上午：辦公室電腦；下午：圖書館（電腦只能網頁；自帶筆記本改造後可裝工具）；週末：家裡電腦
