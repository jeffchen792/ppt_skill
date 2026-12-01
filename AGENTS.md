# 專案協作約定（AGENTS.md）

## 專案核心架構（Hub-and-Spoke 模組化 Skills）

本儲存庫採用 **共用設計系統（`config/themes.json`）＋ Hub-and-Spoke 模組化 Agent Skills（`.agents/skills/`）**，並搭配模板庫（`templates/`）：

- **總導演入口（Hub）**：
  - **`.agents/skills/ppt-deck-builder/SKILL.md`**：製作或改版**整份簡報**時優先載入，透過 4 關流水線與「內容 × 視覺搭配矩陣」串接下方四個獨立專業 Skill。
- **獨立專業 Skills（Spokes，可組合亦可單獨呼叫）**：
  1. **簡報內容與敘事**：`.agents/skills/ppt-content-storytelling/SKILL.md`
  2. **簡報視覺與質感工藝**：`.agents/skills/ppt-visual-design/SKILL.md`
  3. **流程圖與架構圖**：`.agents/skills/diagram-design/SKILL.md`
  4. **數據圖表與科學繪圖**：`.agents/skills/data-visualization/SKILL.md`

## 開始工作

1. 先閱讀 `README.md`、`docs/HANDOFF.md`；製作整份簡報從 `.agents/skills/ppt-deck-builder/SKILL.md` 啟動，單獨畫圖或流程圖直接呼叫對應專業 Skill。
2. 以使用者目前的明確要求為準；`references/source/原始構想.txt` 僅作背景參考。
3. 跨 Agent 接手一律使用共通檔案與相對路徑，不假設特定工具的私有記憶或外掛。

## 設計與執行原則

- **單一真相來源**：色彩、字體、畫布與圓角參數統一維護在 `config/themes.json`，修改後重跑 `scripts/generate_templates.py` 更新 `templates/`。
- **先藍圖後生成（Gatekeeping）**：未依 `ppt-deck-builder` 完成「結論標題＋講者錨點＋內容視覺配對藍圖（且確認無連頁重複骨架）」前，不直接開始寫 PPTX 生成程式。
- **優先原生可編輯**：PPTX 內的形狀、表格、圖表與文字框皆須為 PowerPoint 原生可編輯物件（明確寫入中文字體 `a:ea="PingFang TC"`），不以整頁截圖冒充範本。
- **唯讀素材**：`references/source/` 保持唯讀，新增或測試一律使用副本。
- **驗證後才宣稱完成**：修改腳本或 PPTX 後須檢查結構與視覺渲染，並同步更新 `docs/HANDOFF.md`。
