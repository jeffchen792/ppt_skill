# 個人簡報設計系統｜Presentation Design System

讓 AI Agent 以一致品味產出**有重點、去罐頭感、原生可編輯**簡報與科研圖表的精簡系統。

## 三個獨立 Skills（`.agents/skills/`）

1. **[`ppt-design/SKILL.md`](.agents/skills/ppt-design/SKILL.md)** — 整份簡報統一入口（內容去噪、視覺標竿、T01–T06 選色、跨 Skill 優先序與 QA 流程）。
2. **[`data-visualization/SKILL.md`](.agents/skills/data-visualization/SKILL.md)** — 科學繪圖與數據配色（論文／簡報分流、Okabe-Ito／Viridis／Batlow、`plot_template.py`）。
3. **[`diagram-design/SKILL.md`](.agents/skills/diagram-design/SKILL.md)** — 科研流程圖與架構框圖（2 張頂刊標竿、SVG + Draw.io 引擎 `diagram_builder.py`、PPT 橋接）。

## 專案地圖

```text
Presentation_Design_System/
├── AGENTS.md                        # AI Agent 協作守則與入口
├── config/themes.json               # 單一真相來源：T01–T06 色票、字體、圓角與科學色庫
├── .agents/skills/                  # 3 個精簡 Skills（ppt-design / data-visualization / diagram-design）
├── scripts/
│   ├── layout_engine.py             # Rect 切分、VStack 流式防重疊與字高估算
│   ├── pptx_helpers.py              # 薄型原語：實底安全卡片、原生連接箭頭、XY 圖表、側邊講稿
│   ├── generate_templates.py        # 依 themes.json 生成 T01–T06 範本與同名 PDF
│   ├── validate_pptx.py             # 自動化 QA（碰撞、溢位、細線、連頁骨架、實底對比、CJK a:ea）
│   └── export_pdf.py                # PPTX 轉 PDF 與 --pngs 逐頁渲染（供視覺審查）
├── templates/                       # T01–T06 預設風格範本（.pptx + .pdf）
└── references/                      # 唯讀風格標竿圖（style_images/）與原始素材（source/）
```

## 快速操作

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/generate_templates.py
.venv/bin/python scripts/validate_pptx.py templates/T0*.pptx
.venv/bin/python scripts/export_pdf.py templates/T04_工程結構冷灰風.pptx --pngs /tmp/t04_pngs
```
