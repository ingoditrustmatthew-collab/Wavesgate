# D4b：電信分組、英文提示詞、英文金額寫法（稿子從這張卡起變成英文）
**目標**：讓兩階段流程改用 D3 的電信分類（`tclass`）分組、用英文提示詞寫稿、金額寫成 `$6 billion`；沒有分類的雜訊新聞不再送進 AI；每則筆記帶著公司股票代碼。
**成品**：修改 `scripts/pipeline.py`、`scripts/analyzer.py`、`scripts/numcheck.py`。卡包已附上 `scripts/prompts_en.py`（**人類提供的英文提示詞，不得修改**；它會隨卡包放進 `scripts/`）。
**驗收**（都從倉庫根目錄跑）：`python tests/test_d4b.py`、`python tests/test_protected.py`、`python tests/test_d2.py`、`python tests/test_d3.py`、`python tests/test_d4a.py`，以及在 `scripts/` 目錄裡跑 `python ../tests/test_v1103.py` 與 `python ../tests/test_v1104.py`。
**禁區**：`tests/`（卡包已附上改好的 `test_v1103.py` 與新的 `test_d4b.py`，不要自己改測試）、`PROTECTED.sha256`、`tools/`、`.github/`、`candidate/`（只讀）、`STATE.md`、`TOOLS_LOG.md`、`docs/`、`scripts/prompts_en.py`，以及 `scripts/` 裡除 `pipeline.py`、`analyzer.py`、`numcheck.py` 之外的所有檔案。只編輯這三個檔案；要動別的就先停下來回報。只用標準函式庫。
**預算**：最多重試 3 次、不超過 60 分鐘。
**細節**：
1. `analyzer.py`：刪掉原本中文的 `_AUDIENCE_RULES`、`_RULES_COMMON`、`SYSTEM`、`SYSTEM_HOLIDAY`、`SYSTEM_REVIEW`、`SYSTEM_PREVIEW`，改成從 `prompts_en` 匯入同名內容（`AUDIENCE_RULES`、`RULES_COMMON` 匯入後仍以 `_AUDIENCE_RULES`、`_RULES_COMMON` 這兩個名字存在於 analyzer）。`_items_block` 與 `_build_prompt` 裡面的中文標題文字改成英文（例如 `News items for {date}{tail}:`、`Full text of this week's daily scripts:`、`[Summary of this week's scripts]`、`[Latest news and announcements]`、`(No new news items were collected over the weekend)`）。其餘邏輯不動。
2. `numcheck.py`：`normalize_amounts` 的輸出改成：美元寫成 `$6 billion`、`$2.2 billion`（無單位寫成 `$500`）；非美元金額改成 `(non-USD amount)`。其他函式與檢查邏輯不動。
3. `pipeline.py`：
   - 刪掉中文的 `NOTE_RULES_ZH`、`NOTE_RULES_EN`、`SYSTEM_COMPOSE`，改成 `from prompts_en import NOTE_RULES, SYSTEM_COMPOSE`。
   - `GROUPS` 改成五組，順序固定：`networks`（N1、N2，gemini，pick 5、feed 14、max_out 2200）、`transport`（N3、N4，groq，4、12、1800）、`spectrum`（N5，gemini，3、10、1400）、`test`（N6，groq，3、10、1400）、`companies`（F1，gemini，4、12、1800）。每組欄位：`key`、`name`、`classes`（取代 `buckets`）、`short`、`provider`、`pick`、`feed`、`max_out`、`lang`（一律 `"en"`）。`short` 依序是 `Networks and operators`、`Fiber, optical and satellite`、`Spectrum and regulation`、`Test and measurement`、`Companies and markets`；`name` 用英文描述（測試只要求無漢字）。
   - 取分類的輔助函式 `_cls(item)`：回傳 `item["tclass"]`；沒有就是 `"X"`；`"X"` 但 `tickers` 不空的，當成 `"F1"`。`_group_block` 只收 `_cls` 屬於該組 `classes` 的新聞（`X` 且沒有代碼的哪一組都不收）。
   - 垃圾標題過濾 `_is_junk(item)`：標題符合這個不分大小寫的正規式就丟掉：`stock (?:price|quote)|stock (?:out|under)performs|how much you would have made|(?:lowers|raises|cuts|boosts) .{0,40}target|\bprice target\b|key facts:`。`_group_block` 不收垃圾標題。
   - `_group_block` 其餘邏輯（每個分類至少 2 則、輪流取來源、`watch` 優先、同事件最多 2 則）不變，但改用 `_cls`。送給 AI 的每行格式：`- [{T.T_NAMES[分類]}] {標題}`，有 `tickers` 時加 ` (tickers: NOK, ERIC)`；來源標頭仍是 `【來源】`。
   - 給 AI 的提示詞組法：筆記階段 `f"{rules}\n\nItems ({n} total):\n{block}"`；統稿階段 `SYSTEM_COMPOSE + "\n\nToday's editor notes (importance 5 is highest):\n" + 筆記文字`。
   - `_parse_notes(text, pick, used, default_class)`：參數名改為 `default_class`（呼叫時傳 `g["classes"][0]`）。每則筆記多兩個欄位 `tclass`、`tickers`：從對回的素材帶出（`tclass` 用 `_cls`，`tickers` 複製 list）；對不到素材時 `tclass` 用 `default_class`、`tickers` 為 `[]`。`bucket` 欄位保留：對得到素材就用素材的 `bucket`，否則 `"X"`。欄位分隔仍同時接受半形 `|` 與全形 `｜`；「無」的內部標記維持 `"無"`，並且 `none`、`n/a`、空字串也視為「無」（原本就如此）。
   - `_notes_text` 改成英文格式（內部「無」要顯示為 `none`）：
     - 一般：`N{id}. [{source}] Fact: {fact} | Background: {bg} | Possible impact: {impact} | Importance: {score}`，有 `tickers` 時再接 ` | Tickers: NOK, ERIC`；影響只有 `score >= IMPACT_MIN_SCORE` 才顯示，否則 `none`；沒有 `source` 時省略 `[{source}] `。
     - 審稿用（`compact=True`）：`N{id}. [{source}] {fact}; {background}; {impact}`（值為 none 的省略），有 `tickers` 時結尾加 `; tickers: NOK`。
     - 組標頭仍是 `【{組名}】`。
   - `build_daily` 其他流程（跨主題去重、`MIN_GROUPS`、保底稿所需的三元組結構）不動；`MIN_GROUPS` 維持 3。
   - 日誌訊息可維持原樣，不用翻譯。
4. 不要改 `topics.py`、`episode.py`、`guard.py`、`frame.py`、`prices.py`、`trial.py`；不要改任何 `__version__`、`version.py`。
5. 提醒：這張卡之後，稿子本體變成英文，但開場、結尾、價格段、保底稿、統計表仍是中文，混用是預期中的中間狀態，D4c、D4d 會處理。
**回報**：照 AGENTS.md 的回報格式；另外貼 `python tests/test_d4b.py` 的完整輸出。
