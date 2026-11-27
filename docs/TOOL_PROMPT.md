# 貼給任何 AI 工具的提示詞（把 <卡號> 與 <工具> 換掉）

你在 Wavesgate 專案工作。請先完整閱讀 `AGENTS.md` 與 `tasks/<卡號>.md`，然後只做這張卡。
1. 建立分支 `<工具>/<卡號>`。
2. 只在 `candidate/<卡號>/` 放成品；不要修改 `tests/`、`PROTECTED.sha256`、`tools/`、`.github/workflows/`。
3. 完成後執行 `python tests/test_<小寫卡號>.py` 與 `python tests/test_protected.py`，兩個都要通過。
4. 失敗時只改成品，不要改測試；最多重試 3 次，仍失敗就停下並回報卡在哪。
5. 不要編造；不確定的事標「未確認」。不要要求或寫入任何金鑰。
6. 最後用 AGENTS.md 的回報格式回報（改了哪些檔、測試輸出最後幾行、沒做到的事、花的時間與額度）。
