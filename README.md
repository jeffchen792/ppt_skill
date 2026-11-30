# 個人簡報設計系統｜Presentation Design System

這是一個可由 Codex、Antigravity 或其他具備檔案操作能力的工具共同接手的專案。目標是逐步建立以學術與工程溝通為優先、可編輯且可重複使用的 PowerPoint 設計系統。

## 目前進度

- **階段：**Phase 1 視覺研究已整理；Phase 2 配色與新增的三組風格仍為候選，等候使用者回饋。
- **已完成：**整理素材與交接文件、建立配色預覽與 8 頁色卡，並新增三種風格各 3 頁的樣稿。
- **尚未完成：**配色定案、完整設計 tokens、12 種 PowerPoint 自訂版面、元件庫與真實內容測試。
- **下一步：**先讀取 `AGENTS.md`、`docs/PROJECT_PLAN.md` 和 `docs/STATUS.md`，查看已知問題並與使用者確認風格方向。

## 開啟與交接

在 Antigravity 選擇「開啟資料夾」，選本 `Presentation_Design_System` 根目錄。可貼上：

> 請先閱讀本專案的 AGENTS.md、README.md、docs/PROJECT_PLAN.md、docs/STATUS.md 和 docs/PHASE_1_BRIEF.md。接續 Phase 1，分析 references/source 的素材，整理可供我選擇的視覺方向。先不要產生完整 PPTX，也不要自行定案偏好；完成後更新狀態與待決事項。

如其他工具未自動讀取 `AGENTS.md`，請明確要求它先讀取。各工具可依自身支援的操作方式使用這些普通 Markdown 檔案；此資料夾沒有綁定特定 Agent 或雲端服務。

## 資料夾導覽

- `references/source/`：三份素材的原始副本，以及使用者提供的構想文字；清單與雜湊見 `docs/SOURCE_INVENTORY.md`。
- `references/visual/`：未來加入的視覺參考與出處。
- `docs/`：計畫、現況、決策與第一階段工作單。
- `palettes/`：待選配色及使用範例。
- `layouts/`：版型草圖、尺寸與適用條件。
- `assets/`：圖示、圖表與流程圖等可重用素材。
- `scripts/`：日後的生成與檢查程式。
- `tests/`：真實內容測試及渲染檢查。
- `deliverables/`：確認後的正式系統與範本。

資料夾中的研究及簡報內容可能涉及個人或研究資訊；分享或上傳前先確認使用範圍。

## 本機環境

使用 Python 3 建立虛擬環境後，執行 `python -m pip install -r requirements.txt`，可提供色卡 PPTX 腳本所需的 `python-pptx`。本機 `.venv/` 與快取不納入版本控管。

目前 `themes.json` 已加入 T05，但預覽腳本尚未支援 T05，執行 `scripts/build_palette_previews.py` 會報錯；`scripts/gen_color_pptx.py` 目前只產出 T01–T04。修復並驗證前，請把現有預覽與 PPTX 視為候選樣稿。
