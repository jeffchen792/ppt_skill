---
name: diagram-design
description: >-
  Scientific flowcharts, research pipelines, and architecture block diagrams.
  Uses DiagramCanvas (diagram_builder.py) for editable Draw.io + vector SVG in
  standalone papers, and bridges cleanly to native PPTX shapes when embedded in
  slides.
---

# Diagram Design Skill（科研流程圖與架構框圖）

先從素材盤點主流程、分支條件、回饋路徑與原始命名／單位，再依用途選模式；嵌入簡報時遵守 [`ppt-design`](../ppt-design/SKILL.md) 配色優先序。

## 1. 兩張視覺標竿與兩種核心骨架

| 標竿圖 | 骨架類型 | 構圖要點 |
| --- | --- | --- |
| [`examples/ref_pipeline_4step_materials.jpg`](examples/ref_pipeline_4step_materials.jpg) | **Horizontal Pipeline（分艙管線）** | 有編號分艙＋同高同色底部階段條；跨艙僅用主箭頭，艙內展開輸入→轉換→輸出細節。 |
| [`examples/ref_architecture_zoomin_dashed.jpg`](examples/ref_architecture_zoomin_dashed.jpg) | **Closed-Loop / Zoom-in（回饋／局部放大）** | 正交箭頭標明分支條件（如 `Pass / Fail`）、回饋線繞行主幹外；雙虛線僅代表局部放大（無箭頭），角落附圖例。 |

## 2. 雙模式配色橋接規則

- **獨立論文／期刊模式**：白底套用 `config/themes.json` → `diagram_palettes.journal_pastel_blocks`（角色：`backbone`、`hero_tunable`、`feature_mint`、`transform_lilac`、`compute_amber`、`neutral_white`），輸出可編輯 SVG + Draw.io。
- **嵌入簡報模式（PPT Bridge）**：優先改用 `scripts/pptx_helpers.py` 的原生形狀與 **`add_connector_arrow`**，採簡報單色系主幹＋1–2 個重點角色；若須保留多類科研粉彩圖置於深底簡報，必加同心 `white_figure_plate` 底板。

## 3. 最小 `DiagramCanvas` 範例（零依賴 Python 標準庫）

完整方法（`dashed_container`、`trapezoid`、`op_circle`、`block_arrow`、`zoom_callout`、`legend_box`）見 `scripts/diagram_builder.py` docstring 與 `examples/demo_*.svg`：

```python
from pathlib import Path
from diagram_builder import DiagramCanvas  # 路徑：.agents/skills/diagram-design/scripts/

d = DiagramCanvas(640, 240)
d.title_banner(32, 31, "Reference data and model fit")
d.phase_box(32, 62, 576, 145, "Step 1 · Model calibration")
d.node(56, 92, 206, 60, "參考資料", "Energy & force labels", role="backbone")
d.node(378, 92, 206, 60, "模型擬合", role="hero_tunable")
d.ortho_arrow([(262, 122), (378, 122)], label="Training set")
d.save(Path("output/calibration"), "Calibration")  # 自動驗重疊/穿框/對比並產出 .svg + .drawio
```

```bash
python3 .agents/skills/diagram-design/scripts/diagram_builder.py --out-dir /tmp/diagram-review
```
交付前按實際欄寬或投影片比例檢視文字長度、箭頭交叉與 Draw.io 可編輯元素。
