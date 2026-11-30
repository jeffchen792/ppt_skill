# 專案協作約定（AGENTS.md）

## 專案核心目標

本儲存庫採用 **共用設計系統（`config/themes.json`）＋模組化 Agent Skills（`.agents/skills/`）** 架構，並搭配對應模板庫（`templates/`），讓 AI 可依任務獨立載入或組合使用以下技能：
1. **簡報視覺與模板**：見 `.agents/skills/ppt-visual-design/SKILL.md` 與 `config/themes.json`。
2. **簡報內容與敘事**：見 `.agents/skills/ppt-content-storytelling/SKILL.md`。
3. **流程圖與架構圖（預留擴充區）**：見 `.agents/skills/diagram-design/SKILL.md`。
4. **數據圖表與科學繪圖（預留擴充區）**：見 `.agents/skills/data-visualization/SKILL.md`。

## 開始工作

1. 先閱讀 `README.md`、`docs/HANDOFF.md` 與 `.agents/skills/` 內相關 `SKILL.md`。
2. 以使用者目前的明確要求為準；`references/source/原始構想.txt` 僅作背景參考。
3. 跨 Agent 接手一律使用共通檔案與相對路徑，不假設特定工具的私有記憶或外掛。

## 設計與執行原則

- **單一真相來源**：色彩、字體、畫布與圓角參數統一維護在 `config/themes.json`，修改後重跑 `scripts/generate_templates.py` 更新 `templates/`。
- **優先原生可編輯**：PPTX 內的形狀、表格、圖表與文字框皆須為 PowerPoint 原生可編輯物件（明確寫入中文字體 `a:ea`），不以整頁截圖冒充範本。
- **內容先於美工**：製作正式簡報前，先依 `ppt-content-storytelling` 確立聽眾、故事線與結論型標題，不產出空泛名詞標題與灌水條列。
- **唯讀素材**：`references/source/` 保持唯讀，新增或測試一律使用副本。
- **驗證後才宣稱完成**：修改腳本或 PPTX 後須檢查輸出結構，並同步更新 `docs/HANDOFF.md`。
