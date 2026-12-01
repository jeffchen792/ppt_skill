---
name: diagram-design
description: >-
  Use this skill when designing, generating, or refining flowcharts, research
  methodology pipelines (e.g., GCMC/DFT/MLIP workflows), system architecture
  diagrams, or process schematics. Shares color palettes, typography, and corner
  radius tokens from config/themes.json while enforcing diagram-specific layout,
  node hierarchy, and connector rules.
---

# Diagram & Flowchart Design Skill（流程圖與架構圖技能）

> **狀態**：預留架構（Draft Scaffold — 已接軌共用設計系統 `config/themes.json`，細部圖元規範、範例與生成腳本待後續補充）。

本技能專注於**流程圖、研究方法架構圖、系統模組圖與演算法管線（Pipeline）**。當任務只需要畫流程圖時，可獨立載入本技能，不需載入整套簡報規範；若用於簡報，則可與 `ppt-visual-design` 組合使用。

## 1. 與共用設計系統（Design System）的對接

- **單一真相來源**：配色、字體與圓角規範統一讀取 [config/themes.json](../../../config/themes.json)。
  - **字體**：英文 `Helvetica`（或標題 `Palatino Linotype`）＋ 中文 `PingFang TC`。
  - **色票與美術用色規則**：依目標情境讀取對應主題色（`T01–T06`），嚴守**「色塊色與文字墨水色分家」**與**「不湊三色紅綠燈」**——一般流程步驟節點統一使用乾淨底色（`surface` / `surface_tint`），全圖只將**唯一關鍵突破步驟／瓶頸節點**套用主角底色塊（`hero_block` 配 `hero_block_text`）或主色邊框。
  - **圓角與線條美學**：節點圓角維持一致視覺語彙，避免生硬 90° 直角與過粗邊框。

## 2. 流程圖專屬原則（獨立於簡報與數據圖表）

- **閱讀動線單一明確**：優先採用由左至右（`LR`）或由上至下（`TD`）單向主軸，避免箭頭來回交錯。
- **節點層級清晰**：區分「輸入／輸出」、「核心計算／處理步驟」、「決策分支」與「群組邊界（Subgraph / Container）」，同一層級節點維持等寬或等高對齊。
- **連接線與標註克制**：優先使用正交線（Orthogonal）或一致弧度曲線；箭頭樣式全圖統一，連線上的文字標籤保持簡短。
- **工具與輸出格式（依用途選擇）**：
  - 快速結構草圖／文件內嵌：Mermaid（`flowchart LR` / `flowchart TD`）
  - 高精度論文／海報向量圖：SVG / PDF（可由 Python / Graphviz / Draw.io 生成）
  - 需於簡報內直接微調：PowerPoint 原生可編輯形狀與連接線（搭配 `ppt-visual-design`）

## 3. 與其他 Skill 的組合方式

- **單獨畫流程圖**：僅使用本技能 + `config/themes.json`。
- **整合進研究簡報**：先用 `ppt-content-storytelling` 定主軸 → 本技能產出方法流程圖 → 透過 `ppt-visual-design` 嵌入對應主題投影片（若為白底向量圖置於深色投影片，須套用同心白底板 `white_figure_plate`）。

## 4. 目錄預留區

- `examples/`：放置個人偏好的流程圖範例（如 GCMC 模擬流程、多尺度計算管線、系統架構圖）。
- `scripts/`：放置自動生成／匯出／檢查流程圖的腳本（SVG/PNG/PPTX）。

## 5. 個人補充規範區（TODO — 供日後持續擴充）

- [ ] 偏好繪圖工具優先序（Mermaid / Graphviz / Draw.io / Matplotlib / python-pptx）
- [ ] 常用領域圖元慣例（例如：DFT、MLIP、GCMC、CAE 模擬流程的標準模組命名與配色分組）
- [ ] 箭頭樣式、線寬（pt）、虛線語意（如迭代回饋 loop）的固定規則
- [ ] 輸出解析度與字體最小級距檢查清單
