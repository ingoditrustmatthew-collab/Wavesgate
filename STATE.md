# STATE.md（上限 40 行；每次對話結尾更新）

更新：2026-11-30｜Wavesgate v0：W1–W6 完成；D1、D2 已合併；D3 卡包未收到

## 狀態
- 第 0 天：完成。repo `Wavesgate`（新帳號、目前仍公開）；Tests 綠燈
- W1–W6：OpenCode 單工具（`opencode/deepseek-v4.1-flash-free`）全部完成並合併進 main，每張卡 CI 綠燈；只有 W4 重試 1 次
- 成品：candidate/W1/sources.py、W2/topics_en.py、W3/tickers.py、W4/numcheck_en.py、W5/subs.py、W6/publish_check.py
- D1（`943004d`）：導入 v1.10.4 基底 27 檔，未改任何既有檔；Base tests＋Tests 綠燈
- D2（`792e795`＋`20f6959`）：來源 65→17，改用 `scripts/sources_en.py`；4 支測試全過；AI Trial #3 成功（17 來源、Groq 稽核 ok、1m01s）
- D3：**卡包未收到**（Downloads 與全機搜尋均無 `D3-card.zip`）→ 等 Claude 補寄
- 品牌：**保留個人品牌識別**；內容一律英文呈現，不改成泛用品牌
- 工具評測：暫停 A/B（先跑通產品）；結果只代表「OpenCode＋該模型」組合
- 放主專案程式碼或帳單細節之前，必須先把 repo 改成私有（**尚未執行**）
- 注意：`score` job 測試失敗不會讓 CI 變紅（只寫進摘要），綠燈不等於 W/D 卡全過
- dsh：暫不使用

## 待人工複審
- W3 股票代號表 56 筆：2026-11-27 已對照 Yahoo／Nasdaq／stockanalysis；DBRG、QRVO 已下市移除，CommScope→VISN、EchoStar SATS→ECHO、Telefónica TEF→TELFY（OTC）；Globalstar 收購進行中待查
- 5 個慢來源（RCR Wireless、Telecoms.com、Fibre Systems、Via Satellite、NTIA）目前 0 篇，等平日試跑再決定是否替換
- `TIMEOUT["Nasdaq"]` 因凍結的 `tests/test_v1104.py` 保留，屬 Claude 卡片設計疏漏
- OneDrive 舊副本（停在 `8a31f0c`）：刪 .git，只留檔案當備份；工作目錄為 `C:\dev\Wavesgate`

## 下一步
1. 等 Claude 補寄 `D3-card.zip` → 建 `opencode/D3` 分支施工
2. 平日觸發 AI Trial，看 5 個 0 篇來源是否復活
3. repo 改私有 → Cloudflare bucket／限權 token → Gemini/Groq key 已在 Secrets 且可用
4. D4/D5 換英文提示詞與英文語音；D6 獨立 feed＋試聽模式

## 已知風險
- 工具額度/價格/隱私多數「未驗證」；repo 不放金鑰與個資
- 英文術語需使用者抽查；招聘站爬取違反條款（暫不做）
- D3 之後輸出仍是「英文來源＋中文提示詞」的混合腳本，屬預期中間狀態，D4/D5 才修好

## 使用者時段
- 上班日上午：辦公室電腦；下午：圖書館（電腦只能網頁；自帶筆記本改造後可裝工具）；週末：家裡電腦
