# D4d：價格段改成電信股票與英文句型
**目標**：把價格段從美股大盤、AI 與半導體、貴金屬、Tesla 之類的美股清單，改成電信入網與測試工程師會關心的公司與 ETF，並把口播句型與文稿頁表格改成英文。
**成品**：只修改 `scripts/watchlist.py` 與 `scripts/prices.py`。卡包另外附上改好的 `tests/test_v1103.py` 與 `tests/test_v1104.py`（只是把價格句型的斷言搬到新的 `tests/test_d4d.py`，不要自己改測試）。
**驗收**（都從倉庫根目錄跑）：`python tests/test_d4d.py`、`python tests/test_protected.py`、`python tests/test_d2.py`、`python tests/test_d3.py`、`python tests/test_d4a.py`、`python tests/test_d4b.py`、`python tests/test_d4c.py`，以及在 `scripts/` 目錄裡跑 `python ../tests/test_v1103.py` 與 `python ../tests/test_v1104.py`。
**禁區**：`tests/`、`PROTECTED.sha256`、`tools/`、`.github/`、`candidate/`（只讀）、`STATE.md`、`TOOLS_LOG.md`、`docs/`、`scripts/texts_en.py`、`scripts/prompts_en.py`，以及 `scripts/` 裡除 `watchlist.py`、`prices.py` 之外的所有檔案。只編輯這兩個檔案；要動別的就先停下來回報。只用標準函式庫。
**預算**：最多重試 3 次、不超過 45 分鐘。
**細節**：
1. `watchlist.py`：`WATCH` 改成下面 32 檔（格式不變：代號 → (新聞用名稱或 None, 類型, 區塊)；類型只有 `etf` 與 `stock`；ETF 的名稱是 None，其他都要有名稱）：
   - 區塊 `Telecom ETFs`（etf）：IYZ、FIVG。
   - 區塊 `Operators`（stock）：VZ Verizon、T AT&T、TMUS T-Mobile、CMCSA Comcast、CHTR Charter Communications、LUMN Lumen Technologies、VOD Vodafone、AMX América Móvil、TELFY Telefónica。
   - 區塊 `Equipment and optical`（stock）：NOK Nokia、ERIC Ericsson、CSCO Cisco、CIEN Ciena、GLW Corning、COHR Coherent Corp、LITE Lumentum、AAOI Applied Optoelectronics、QCOM Qualcomm、ADTN Adtran、CALX Calix、CLFD Clearfield、VISN Vistance Networks。
   - 區塊 `Test and measurement`（stock）：KEYS Keysight、VIAV Viavi。
   - 區塊 `Towers and satellite`（stock）：AMT American Tower、CCI Crown Castle、SBAC SBA Communications、ASTS AST SpaceMobile、IRDM Iridium、VSAT Viasat。
   - 舊的所有代號（SPY、QQQ、TSLA、NVDA、SNDK、PANW、NET、XLE、GLD……）都要移除。
   - `LEAD = [("Telecom ETFs", ["IYZ", "FIVG"])]`。
   - 檔案開頭的說明文字可以改成英文或保持，但不要影響程式。`news_keywords()` 不用改。
2. `prices.py`：
   - 刪掉 `SPOKEN_SECS`，新增 `PROBE = "SPY"`；`run()` 仍然用它先試連（只當「資料是不是最新交易日」的探針），但它不在 `WATCH` 裡，所以不出現在結果列表中。
   - `run()` 與其他函式裡給人看的字串改成英文，內容如下（完全照這個字串）：
     - 探針失敗：`Price sources unreachable (SPY: {來源或錯誤})`（用 `PROBE` 取代 SPY）。
     - 日期過期：`Latest price date {探針日期} does not match trading day {slot_iso} (data stale or market not yet closed); not used this episode`。
     - 個別代號失敗：`{代號} ({來源或錯誤})`，例如 `NOK (yahoo:Timeout)`。
     - `closes_for` 裡的資料不足錯誤：`{來源}:insufficient data({筆數})`；`_stooq` 的 `ValueError` 訊息：`stooq returned no rows (possibly rate-limited or format changed)`。
     - `diagnose()` 與重試日誌可以自由翻成英文，測試不檢查。
   - `spoken(res)` 改成下面的英文句型（資料不可用、`rows` 為空、或 `stale` 時回傳空字串）。句子之間用一個空格連接：
     1. 開頭固定句：`First, a quick look at the market backdrop. All figures are changes in the closing price over the past 21 trading days.`
     2. 依 `LEAD` 的順序，列出有資料的 ETF：`In telecom exchange-traded funds, {項目} and {項目}.`，每個項目是 `{代號逐字母用空格隔開} is up|down {百分比，取絕對值，一位小數}%`（例如 `I Y Z is down 2.0% and F I V G is up 1.0%`；漲幅大於或等於 0 說 up）。連接詞規則（`_join`）：1 項直接寫；2 項用 ` and `；3 項以上用 `, ` 加最後一個 ` and `。
     3. ETF 創新低／新高：`{代號逐字母空格} closed at a 21-day low today.`／`... closed at a 21-day high today.`（沒有就略過；ETF 只看 `LEAD` 裡的代號）。
     4. 個股漲幅榜：`kind` 不是 `etf` 的列，`chg21` 大於 0 的前 3 名（由大到小）：`Among the companies we follow, the biggest gainers were {名稱} up {百分比}%, {名稱} up {百分比}% and {名稱} up {百分比}%.`；沒有就略過。
     5. 個股跌幅榜：`chg21` 小於 0 的前 3 名（由小到大）：`The biggest decliners were {名稱} down {百分比}%, ... and ....`；沒有就略過。
     6. 觀察名單新高新低（來自 `res["alerts"]`）：新低的名稱一組、新高的名稱一組，各自用 `_join`；超過 5 個時只列前 5 個，格式 `A, B, C, D, E and 3 others`（3 是剩下的數量）。組合成 `{低名單} closed at a 21-day low; {高名單} closed at a 21-day high.`（只有一組時就一組，句末句號）；有超過 5 個而被截斷時，句末再接 ` See the transcript for the full list.`
     7. 結尾固定句：`These figures are calculated by the program from closing prices and are for reference only.`
     8. 如果第 2 到第 5 項都沒有任何內容（沒有 ETF、也沒有漲跌榜），整段回傳空字串。
   - `render_md(res)` 改成英文：標題 `## Price moves (rolling 21 trading days)`；摘要行 `Succeeded: {n}; failed: {m}; sources: {來源 dict 或 none}; data date: {日期或 none}`；有錯誤時 `⚠️ {error}`；有診斷時 `Diagnosis: {diag}`；有失敗清單時 `Failed: A, B`；`### Exchange-traded funds (ETF), last 21 trading days` 底下每個 ETF 一行 `- [{區塊}] {代號}: {+x.x%}{標記}`（標記是 ` ⬆ closed at a 21-day high` 或 ` ⬇ closed at a 21-day low` 或空）；`### Tracked companies at a 21-day high or low` 底下每個提醒一行 `- {代號} ({名稱}): closed at the highest|lowest close in the last 21 trading days`，沒有時一行 `- No company triggered today.`；最後一行 `_Calculated by the program from closing prices; not investment advice._`。
   - 其餘邏輯（`_yahoo`、`_stooq`、`closes_for`、`analyze`、`get`、快取、重試）不動。
3. 不要改 `__version__`、`version.py`。
4. 提醒：新增的代號（例如 VISN、TELFY）如果資料源暫時沒有，只會出現在失敗清單，不影響整段；`SPY` 探針失敗時整段價格會略過，這是原本的安全設計。
**回報**：照 AGENTS.md 的回報格式；另外貼 `python tests/test_d4d.py` 的完整輸出。
