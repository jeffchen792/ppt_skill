# 專案協作約定（AGENTS.md）

## 技能入口（`.agents/skills/`）

1. **整份簡報（主入口）**：`.agents/skills/ppt-design/SKILL.md`（內容篩選、個人品味、T01–T06 選色、跨 Skill 優先序與 3 步工作流）
2. **科學數據繪圖**：`.agents/skills/data-visualization/SKILL.md`（獨立論文／簡報圖表與 `plot_template.py`）
3. **流程與架構框圖**：`.agents/skills/diagram-design/SKILL.md`（SVG + Draw.io 向量框圖與 `diagram_builder.py`）

## 核心協作原則

- **單一真相來源**：色票、字體、圓角與 `min_rule_pt` 統一維護在 `config/themes.json`；修改後執行 `.venv/bin/python scripts/generate_templates.py` 同步更新 `templates/`。
- **先藍圖後寫程式**：製作或改版簡報前，必先完成 1 頁藍圖（母色系、結論標題、口說錨點、無連頁重複骨架）。
- **原生可編輯優先**：用 `scripts/layout_engine.py` 與 `scripts/pptx_helpers.py` 產出原生形狀、表格、XY 圖表與連接箭頭（必寫 `a:ea="PingFang TC"`）；講稿預設寫入 `<deck>.notes.md`。
- **素材保護與唯讀**：`references/source/` 保持唯讀；舊檔改版先完整保留 `ppt/media/*` 圖片與既有圖表色碼。
- **驗證後才宣稱完成**：交付前必跑 `scripts/validate_pptx.py`（`[PASS]`）與 `scripts/export_pdf.py --pngs`，並完成零歷史視覺審查。
- **以現行檔案與使用者指令為準**：跨 Agent 接手一律使用相對路徑；`references/source/原始構想.txt` 僅作背景參考。
