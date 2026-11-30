# D4a：稿件處理鏈支援英文（只加不改，中文行為不變）
**背景**：D4b 之後稿子會改成英文，但 `guard.py` 與 `episode.py` 的切句、標記、英文殘留處理都假設中文標點（。！？）。先讓它們同時支援中英文，之後換語言才不會整段被誤刪。
**目標**：英文稿能被正確切句、標記能被正確歸位、不被「中文化替換」弄壞；中文稿的行為完全不變。
**成品**：只修改 `scripts/guard.py` 與 `scripts/episode.py`。
**驗收**（都從倉庫根目錄跑）：`python tests/test_d4a.py`、`python tests/test_protected.py`、`python tests/test_d2.py`、`python tests/test_d3.py`，以及在 `scripts/` 目錄裡跑 `python ../tests/test_v1103.py` 與 `python ../tests/test_v1104.py`。
**禁區**：`tests/`、`PROTECTED.sha256`、`tools/`、`.github/`、`candidate/`（只讀）、`STATE.md`、`TOOLS_LOG.md`、`docs/`，以及 `scripts/` 裡除 `guard.py`、`episode.py` 之外的所有檔案。只編輯這兩個檔案；要動別的就先停下來回報。只用標準函式庫。
**預算**：最多重試 3 次、不超過 40 分鐘。
**細節**：
1. `guard.split_body`：
   - 中文句子照舊以 。！？ 結尾切開（結束符號留在句子上）。
   - 英文 `.` `!` `?` 當結束符號的條件：後面是空白或段落結尾，而且 `.` 的情況下，後面第一個非空白字元是大寫字母、數字、引號或段落結尾；小數（3.5）、`$6.5 billion` 不切。
   - 縮寫後面的 `.` 不切：Inc、Corp、Ltd、Co、Mr、Mrs、Ms、Dr、St、vs、No、Jr、Sr、etc、e.g、i.e，以及 `U.S`、`U.K`、`E.U` 這類字母加點的縮寫（不分大小寫）。
   - 標記放在結束符號前面（`...【N1】.`）時，標記屬於該句。
2. `guard.join_body`：句子之間，前一句以半形 `.` `!` `?` 結尾就補一個空格；中文照舊直接相連。`join_body(split_body(x))` 對單一段落的英文與中文都要能還原。
3. `episode._normalize_marks`：除了原本的 。！？，也處理英文 `.` `!` `?`：標記跟在結束符號後面（可有空白）就移到前面，例如 `Text. 【N1】` → `Text【N1】.`；標記後面原本的空白要保留（`Text.【N2】 Next.` → `Text【N2】. Next.`）。
4. `episode._fix_english`：只有在稿子以中文為主（非空白字元中中日韓字超過 20%）時才做原本的替換；英文稿原樣返回，殘留清單為空 list。
5. 不要改任何函式的名稱、參數與回傳型別；不要改 `__version__`、`version.py`。
**回報**：照 AGENTS.md 的回報格式；另外貼 `python tests/test_d4a.py` 的完整輸出。
