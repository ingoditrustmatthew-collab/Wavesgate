# 第 0 天清單（依時段）
## 辦公室上午（可裝程式）
- [ ] 安裝 OpenCode；登入 Cursor；（dsh 看帳單細節後再裝）
- [ ] 對每個工具跑 `docs/TOOL_INTAKE.md` 第 9 項的最小測試，截圖或記下結果
- [ ] 在本機 clone 本 repo 並跑 `python tests/test_protected.py`
## 圖書館下午（只能網頁）
- [ ] GitHub 網頁建私有 repo `Wavesgate`；用 Add file → Upload files 上傳本資料包全部內容（保持資料夾結構）
- [ ] Settings → Branches：保護 main（需要 PR、Tests 綠燈）；Settings → Code security：開 secret scanning／push protection
- [ ] Actions 手動跑 Tests，確認「受保護檔案」綠燈
- [ ] Freebuff 網頁版：註冊並只授權此 repo；先讀隱私頁
- [ ] 要上主專案 v1.10.4 的事排在這之前（主專案優先）
## 之後（Day 1 才需要，現在不必）
- [ ] 重填 Secrets（Gemini、Groq、Cloudflare、R2）；R2 獨立路徑；決定沿用現有 Worker 另加 cron 或新建 Worker
