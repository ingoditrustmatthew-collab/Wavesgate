# TOOLS_LOG — 工具評測記帳（用數據決定誰做什麼）

## 每張卡一行
| 日期 | 卡 | 工具／模型（看得到就寫） | 網頁／桌面 | 通過？ | 重試次數 | 耗時 | 額度消耗 | 成品乾淨（沒多改）？ | tests/ 與保護檔未動？ | 簡單度（行數） | 備註 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-28 | W1 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | W2–W6 合計約 20–25 分（含 CI 約 3 分） | 工具未顯示 | 是（只動 candidate/W1/） | 是（guard 綠燈） | 未記 | 282b270；17 個 RSS 網址未實測 |
| 2026-11-28 | W2 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是（15/15） | 0 | W2–W6 合計約 20–25 分（含 CI 約 3 分） | 工具未顯示 | 是（只動 candidate/W2/） | 是（guard 綠燈） | 未記 | 關鍵字計分＋同分優先序 |
| 2026-11-28 | W3 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | W2–W6 合計約 20–25 分（含 CI 約 3 分） | 工具未顯示 | 是（只動 candidate/W3/） | 是（guard 綠燈） | 未記 | 55 家；代號待人工複審 |
| 2026-11-28 | W4 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 1 | W2–W6 合計約 20–25 分（含 CI 約 3 分） | 工具未顯示 | 是（只動 candidate/W4/） | 是（guard 綠燈） | 未記 | 第一次 $1.8 billion 單位字未吃空白，改 \s? 後過 |
| 2026-11-28 | W5 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | W2–W6 合計約 20–25 分（含 CI 約 3 分） | 工具未顯示 | 是（只動 candidate/W5/） | 是（guard 綠燈） | 未記 | SRT 時間軸、切句、150 字約 60 秒 |
| 2026-11-28 | W6 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | W2–W6 合計約 20–25 分（含 CI 約 3 分） | 工具未顯示 | 是（只動 candidate/W6/） | 是（guard 綠燈） | 未記 | 四個問題代碼 |
| 2026-11-28 | W1-fix | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | 本輪合計約 30 分（含行情查證與 CI） | 工具未顯示 | 是（只動 candidate/W1/） | 是（guard 綠燈） | 未記 | 只去掉像來源名的尾巴；Nokia - Q3 results 與 Nokia - new CEO 不再算重複 |
| 2026-11-28 | W3-fix | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | 本輪合計約 30 分（含行情查證與 CI） | 工具未顯示 | 是（只動 candidate/W3/） | 是（guard 綠燈） | 未記 | 56 家；DBRG/QRVO 移除、CommScope→VISN、EchoStar SATS→ECHO、Telefónica TEF→TELFY（OTC） |
| 2026-11-28 | D1 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | 約 18 分（含建 venv 補套件與 CI） | 工具未顯示 | 是（新增 27 檔，未改任何既有檔） | 是（guard 綠燈） | 27 檔 | 導入 v1.10.4 基底；publish.yml、feed.xml、episodes_queue.json 刻意未放入 |
| 2026-11-29 | D2 | OpenCode／deepseek-v4.1-flash-free | 桌面（本機） | 是 | 0 | 約 25 分（兩階段、4 支測試、CI） | 工具未顯示 | 是（7 檔全在白名單內） | 是（guard 綠燈） | 未記 | 來源 65→17；TIMEOUT["Nasdaq"] 因凍結的 test_v1104 保留 |

## 工具基本資料（逐項查證；查不到寫「未驗證」）
| 工具 | 在哪執行（雲端/本機） | 免費額度 | 付費方案 | 可用模型 | 隱私/資料政策 | 規則檔 | 適用時段 |
|---|---|---|---|---|---|---|---|
| Freebuff（Web／Cloud／CLI／Desktop） | 雲端與本機都有（據 README，待實測） | 靠文字廣告；按小時計，受限地區約每日 5 小時（VPN 約 4）— 以實際為準 | 有付費方案（細節未驗證） | DeepSeek 系，清單含 Meta Muse Spark／Ember（以畫面為準） | 對話與軌跡可能用於廣告／訓練；連接的 repo 不給廣告商（README 說法，未獨立驗證）；repo 可能被受限合作方評估 | | 任何時段（網頁） |
| Cursor | 本機 IDE | | | 未知（待你查） | | .cursor/rules | 上午/週末 |
| OpenCode | 本機客戶端（網頁介面也由本機服務提供） | 內建免費模型 11 個（以畫面為準）；本輪額度用量未顯示 | OpenCode Go 約 $10/月（對話中所見，未驗證） | 200+ 供應商；本輪用 deepseek-v4.1-flash-free | | AGENTS.md | 辦公室／自帶筆記本／週末；git 登入走 GCM 一次性本機回調，標籤頁過期屬正常 |
| dsh（已付費） | 本機 CLI | — | 已付 35 美元（細節待補） | DeepSeek + 另一個（待補） | | | 暫不使用 |

## 待查名單（第一輪不加；查到再填，查不到寫「未驗證」）
| 工具 | 已知（來源） | 要查證 |
|---|---|---|
| Jules（Google） | 雲端、克隆 repo、開 PR；據文章有免費層（每日約 15 任務） | 官網額度、隱私、能否跑測試 |
| Muse Code（Meta） | 終端工具、公開測試（報導）；只有本機版 | 免費額度、可用模型 |
| Perplexity | 有資料稱能克隆 repo、推分支、開 PR；非官方第三方專案不採用 | 官方 GitHub 對接、免費額度 |
| Antigravity | 未查證 | 能否網頁用、額度、隱私 |
| Lemon Code | 未確認是哪個工具 | 使用者提供連結 |
| Copilot 編碼 agent | 據文章付費 | 免費可用範圍 |

## 對照組（主專案沙盒）
同樣的工具也在沙盒跑 T1–T3，以便跨專案比較。
