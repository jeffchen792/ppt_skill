---
name: diagram-design
description: Design, revise, or generate scientific flowcharts, research pipelines, model architectures, and technical block diagrams for papers or slides. Use for editable draw.io source and vector SVG, including staged workflows and dashed magnified callouts. For plots of numerical data, use the data-visualization skill.
---

# 科研框圖設計

先讀[共用視覺規範](../../../docs/VISUAL_FOUNDATIONS.md)，把 PPT 與框圖共用的資訊層級、留白、碰撞例外、角色配色與對比用在圖稿上。

1. 先從使用者素材列出主流程、分支條件、回饋方向與待確認關係。保留原始模組名稱、符號、單位與數據來源。示範用標籤或數據須明確標記。
2. 選版型。資料或訊號依序轉換時，用 **分艙管線**；一個模組需要交代內部機制時，用 **主幹＋局部放大**。先讀[設計規範](references/design-standard.md)中對應章節及兩張標竿。
3. 用 [Python 引擎](scripts/diagram_builder.py)建立共用幾何。角色色票由專案的 `config/themes.json` 提供。依[操作與匯出說明](references/builder.md)輸出 SVG 與可編輯 Draw.io；對 PowerPoint 原生可編輯的要求，使用簡報技能的原生形狀與連接線。
4. 先用引擎檢查前景節點重疊、主線穿框與文字色票，再按期刊欄寬或投影片比例檢視。沿箭頭走一遍並檢查標籤、單位、字型、圖例及裁切。交付可編輯檔前，另查 Draw.io 的運算符、虛線、圖例與標籤是否保留。

論文優先保留可驗證的關係和必要圖說。簡報可先放主路徑，再用下一頁放大一個模組。需要同一流程的兩種版本時，沿用方向、命名、配色與標號。
