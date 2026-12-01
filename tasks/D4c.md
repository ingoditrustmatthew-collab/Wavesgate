# D4c：英文開場／結尾／署名、英文保底稿、英文統計表
**目標**：讓一集的固定部分（開場、風險提醒、署名、結尾祝福）、保底稿、最短誠實版本、審稿提示詞、統計表全部變成英文，不再帶入基底專案的更新紀錄。價格段留給 D4d，這張卡不動它。
**成品**：修改 `scripts/frame.py`、`scripts/guard.py`、`scripts/episode.py`、`scripts/topics.py`、`scripts/updates.py`。卡包已附上 `scripts/texts_en.py`（**人類提供的固定英文文字，不得修改**；它會隨卡包放進 `scripts/`）。
**驗收**（都從倉庫根目錄跑）：`python tests/test_d4c.py`、`python tests/test_protected.py`、`python tests/test_d2.py`、`python tests/test_d3.py`、`python tests/test_d4a.py`、`python tests/test_d4b.py`，以及在 `scripts/` 目錄裡跑 `python ../tests/test_v1103.py` 與 `python ../tests/test_v1104.py`。
**禁區**：`tests/`（不要自己改測試）、`PROTECTED.sha256`、`tools/`、`.github/`、`candidate/`（只讀）、`STATE.md`、`TOOLS_LOG.md`、`docs/`、`scripts/texts_en.py`、`scripts/prompts_en.py`，以及 `scripts/` 裡除上述五個檔案之外的所有檔案（特別是 `prices.py`、`market.py`、`main.py`、`trial.py`、`pipeline.py`、`analyzer.py`）。只編輯這五個檔案；要動別的就先停下來回報。只用標準函式庫。
**預算**：最多重試 3 次、不超過 60 分鐘。
**細節**：
1. `frame.py`（改寫成英文，函式名稱與參數不變；新增 `date_en`、`time_en`）：
   - `from texts_en import INTRO, RISK, HEALTH, BLESSING, TAIL`；不要再用 `market.three_zone_line`、`market.date_zh`、`market.EARLY_CLOSE`、`market.holiday_name`。
   - `date_en(d)` → `Monday, November 30`（星期全名、月份全名、日不補零；不要依賴系統語系，用 `strftime("%A")`、`strftime("%B")` 即可）。`time_en(dt)` → `10:04 PM`、`12:05 AM`、`12:00 PM`（12 小時制、分鐘補零、AM/PM）。
   - `opening(now_utc, mode, slot)`：句子以一個空格連接。第一句是 `INTRO`；第二句是 `It is {紐約時間} in New York, {舊金山時間} in San Francisco and {UTC 時間} UTC.`（時區用 `zoneinfo`：America/New_York、America/Los_Angeles，UTC 時間也用 `time_en`）。接著依 mode：
     - `daily`：`This is the briefing for {date_en(slot)}.`
     - `holiday`：`Today is {date_en(slot)}, and US markets are closed for {why}, so this is a short briefing.`（週末 `why` 是 `the weekend`，否則 `a market holiday`），再接 `The next US trading day is {date_en(market.next_trading_day(slot))}.`
     - `review`：`This episode is the weekly review of the week's main threads.`
     - `preview`：`This episode is the look-ahead: this week's threads and what to watch next week.`
   - `vendor(provider, model)`：`gemini` → `Google's Gemini model`；`groq` 且模型名含 `qwen` → `Alibaba's Qwen model, running on Groq`；`groq` 且含 `gpt-oss` → `OpenAI's open-source gpt-oss model, running on Groq`；其他 `groq` → `an open-source model on Groq`；`cloudflare` 且含 `llama` → `Meta's Llama model, running on Cloudflare`，其他 `cloudflare` → `an open-source model on Cloudflare`；`openrouter` → `a free model on OpenRouter`；`deepseek` → `the DeepSeek model`；其他 → provider 名稱，空的話 `an AI model`。
   - `credits(used)`：開頭 `A quick note on how this episode was made. `，各段用 `; ` 連接（分號後面小寫開頭），結尾 `. This content is for information only, and corrections are welcome.`。各段：
     - 有 `groups`：`For the news notes, {vendor} handled {組名, 組名}`；不同 vendor 之間用 `; ` 連接；組名之間用 `, `；該組有 `planned` 且不等於實際 provider 時，組名後面加 ` (originally assigned to {vendor(planned)}, which was replaced)`（`vendor(planned)` 不帶模型名）。
     - `safe_mode`：`the script of this episode was not written by AI; the program assembled it directly from the news notes, so the wording is plain`；否則有 `writer`：有 groups 時 `the full script was written by {vendor}`，沒有時 `the script was written by {vendor}`。
     - 審稿：`auditor` 且狀態 `ok`：`the script was then checked against the news by {vendor}`；`same_model`：`the script was checked by the same model, which is less independent`；狀態 `skipped` 或 `unreliable`：`the cross-check could not be completed or was unreliable, so it was not used`。
     - 一律有：`a program checked every number`，`removed` 大於 0 時接 ` and removed {n} sentence that could not be matched to the news`（n 不是 1 時 `sentences`）。
     - 一律有：`the voice is synthesized by Microsoft Edge text-to-speech`。
   - `closing(mode, used)`：`RISK`、`HEALTH`、`credits(used)`、`BLESSING + " " + TAIL[mode]`，四段用空行連接；`mode` 不在 `TAIL` 時用 `TAIL["daily"]`。
2. `guard.py`：
   - 刪掉中文的 `AUDIT_PROMPT`，改成 `from texts_en import AUDIT_PROMPT`。`_audit_chunk` 組提示詞時的區段標題改成 `[News notes]` 與 `[Broadcast script]`。
   - `safe_script(groups_notes)`：語言是 `"zh"` 的組完全照舊（中文行為不變）。語言不是 `"zh"` 的組改成英文：沒有筆記的組跳過；每組開頭一句 `First, {組名首字母小寫}.`（整份稿子第一個有筆記的組用 `First`，之後的組用 `Next`）；然後每則筆記依序接 fact、background、impact，各自去掉結尾的 `。` 或 `.` 後補一個 `.`，值是 `無` 或 `none` 或空的就略過；句子之間用一個空格；組與組之間用空行。全部組都沒有筆記時回傳空字串。
3. `episode.py`：
   - 刪掉中文的 `MINIMAL_BODY`，改成 `from texts_en import MINIMAL_BODY`。
   - `build()` 裡傳給 `P.build_daily` 與 `A.build_body` 的日期文字，從 `market.date_zh(slot)` 改成 `frame.date_en(slot)`。
   - 統計：成稿比對到的筆記，用 `r.get("tclass", "X")` 累計；呼叫 `T.render_stats_en(T.count_by_tclass(items), covered)` 取代原本的 `T.render_stats(T.count_by_bucket(items), covered)`。
4. `topics.py`：新增 `count_by_tclass(items)`（依 `tclass` 計數，缺或空當 `"X"`）與 `render_stats_en(fetched, covered)`：回傳 dict，有 `md`、`html`、`line`、`total_covered`、`total_fetched`。
   - `md`：`## Today's coverage (v{_REL})`、空行、`This episode covers **{總涵蓋}** news items (matched to the script); {總抓到} items were fetched from sources today.`、空行，然後表格 `| Topic | Covered | Fetched |`、`|---|---|---|`，列依序是 N1、N2、N3、N4、N5、N6、F1（名稱用 `T_NAMES`），最後一列 `Other`（對應 `X`）。
   - `html`：同樣內容的 `<h2>`、`<p>`、`<table>`（`<th>Topic</th><th>Covered</th><th>Fetched</th>`，每列 `<tr><td>名稱</td><td>涵蓋</td><td>抓到</td></tr>`）。
   - `line`：`Coverage: {總涵蓋} news items`，有涵蓋的分類時接 ` ({名稱 數量}; {名稱 數量})`（依 N1…F1 順序，不含 Other），最後加 `.`。
   - `total_fetched` 是 `fetched` 全部加總（含 X）。
   - 舊的 `render_stats`、`count_by_bucket` 保留不動。
5. `updates.py`：`UPDATES` 改成空 list（Wavesgate 之後有自己的更新紀錄，基底專案的歷史不可出現在這裡）；`spoken_line` 照舊（空 list 時自然回傳空字串）；`render_md`、`render_html` 在 `UPDATES` 為空時回傳空字串。
6. 不要改 `__version__` 之外的版本機制；`frame.py` 的 `__version__` 改為 `1.9.0`；不要改 `version.py`。
7. 提醒：這張卡之後，價格段（`prices.py`）仍是中文美股 ETF，試跑摘要（`trial.py`）的標題仍是中文，這是預期中的中間狀態。
**回報**：照 AGENTS.md 的回報格式；另外貼 `python tests/test_d4c.py` 的完整輸出。
