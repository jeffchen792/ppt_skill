---
name: diagram-design
description: >-
  Use this skill when designing, generating, or refining top-journal scientific
  flowcharts, multi-step research pipelines (e.g., DFT -> MLIP -> GCMC -> Screening),
  model architecture schematics with dashed zoom-in callouts, or presentation-ready
  process diagrams. Uses calibrated pastel-fill + crisp-stroke palettes from
  config/themes.json and ships a reusable Python SVG + Draw.io vector builder.
---

# Diagram & Flowchart Design Skill（頂刊科研流程圖與系統架構圖技能）

本技能專注於打造**頂刊等級（*Small* / *Nature* / IEEE / CVPR 風格）的研究管線圖、演算法架構圖與簡報流程圖**。可獨立呼叫用於論文／海報，或在 `ppt-deck-builder` Gate 3 按需聯動嵌回簡報。

> **視覺標竿（動手前先參考）**：
> - **型態 A｜多階段分艙管線圖**：[examples/ref_pipeline_4step_materials.jpg](examples/ref_pipeline_4step_materials.jpg)（圓角大框＋底部一體化 `Step 1–4` 霧藍標題條，內嵌真實資料／結構縮圖與篩選漏斗）
> - **型態 B｜虛線模組＋局部斜線放大架構圖**：[examples/ref_architecture_zoomin_dashed.jpg](examples/ref_architecture_zoomin_dashed.jpg)（淺冷底虛線大框包主幹，關鍵可調模組以兩條虛線斜引線往左右展開細部子流程＋數學符號圓點＋角落圖例）

---

## 1. 兩種模式分流（論文完整版 vs. 簡報漸進版）

| 模式 | 適用場景 | 資訊密度與輸出策略 |
| --- | --- | --- |
| **A. 論文／海報完整版（Publication Diagram）** | 期刊論文 Figure 1、碩博論文方法總圖、學術海報 | 純白底（`#FFFFFF`）、完整多階段分艙或局部展開子模組、保留數學符號（`⊕`、`⊗`、`Σ`、`σ`）與關鍵超參數，輸出無限縮放向量 **`.svg` ＋ 可二次編修 `.drawio`**（及 300 DPI `.png`）。 |
| **B. 口頭簡報版（Presentation Diagram）** | 投影片講解方法或踩坑追因 | **絕不把 40 個小字框直接縮成螞蟻字塞進一頁！** 採兩頁漸進揭露：① 全景只留 `3–4` 個主階段大框；② 下頁用「型態 B 虛線放大法」只展開本頁要講的 1 個關鍵突破模組，其餘退灰。 |

---

## 2. 頂刊粉彩框圖用色鐵律（讀取 `config/themes.json` → `diagram_palettes.journal_pastel_blocks`）

延續本系統「**色塊色與文字墨水色嚴格分家**」的核心美學——好看的顏色用來鋪清透粉彩底，文字永遠是俐落純黑（`#181C22`）：

| 語意角色（`roles`） | 淺粉彩填底 / 強調填底 | 同色系深邊框 | 適用元件（固定語意，禁止亂塗） |
| --- | --- | --- | --- |
| `backbone`（主幹冷藍） | `#DDEBF3` / `#96B2CA` | `#3B5E7D` | 固定主幹流程、基礎訓練集、Frozen 模組（如 DFT、LayerNorm、Attention） |
| `hero_tunable`（突破暖橘） | `#F4D5D0` / `#E4A993` | `#B85C3C` | **全圖唯一核心創新／可調／突破點**（如短程排斥補樣、Prompt/Bottleneck Adapter） |
| `feature_mint`（特徵薄荷） | `#C6F0EC` / `#DFF5DE` | `#387D73` | 特徵轉換、篩選器、資料前處理、物理描述子（如 Bond/Node Features、ECA） |
| `transform_lilac`（轉換丁香） | `#F1CFED` / `#D7E1F1` | `#7A4F8A` | 尺度轉換、卷積／池化、結構變換、GNN 層（如 UP、Conv、GAP） |
| `compute_amber`（運算鵝黃） | `#FAF0B6` / `#F5E273` | `#9E8022` | 核心計算引擎、能量/評分輸出、決策分支（如 DeepMD、DWT、Screening Score） |
| `phase_bar`（底部標題條） | `#C8DDEA` | `#33475B` | 型態 A 每個大階段底部的 `Step 1 / Step 2 / Step 3 / Step 4` 一體化標題條 |

- **線條與箭頭規則**：
  - 節點邊框統一 `1.3–1.6 px`（深同色邊框）；外層大容器虛線 `stroke-dasharray="6,4"`；
  - **90° 正交路由（Orthogonal Connectors）**：連線必須橫平豎直，禁止隨意斜線穿越節點（唯一例外：型態 B 的「局部放大展開虛線」）；
  - 箭頭顏色跟隨來源模組語意色（主幹深藍 `#29557A`、突破橘 `#C85A32`、分支紫 `#683F78`），避免整張圖密密麻麻全是黑線。

---

## 3. 兩大標準架構骨架（Geometry & Layout Rules）

1. **型態 A：四階段分艙管線（Phase Container Grid）**
   - 採 2 欄或上二下一的緊湊大圓角外框（`rx=10`），每個外框底部貼齊一條 `28–32 px` 高的 `phase_bar`（如 `Step 1: Dataset Construction`）。
   - 跨階段只留 **1 條粗主箭頭**串接，避免跨框亂飛多條蜘蛛網細線；階段內細部元件對齊內網格且保有 `12–16 px` 內距。
2. **型態 B：主幹＋局部斜線放大（Backbone + Zoom-in Callout）**
   - 中央放置垂直主幹（如 `Input → Adapter → LayerNorm → Attention → Output`），外圍以 `outer_cool` 虛線大框包覆；
   - 從單一關鍵暖橘節點的上下兩角拉出**兩條虛線斜引線**，指向左／右側的 `zoom_warm` 暖粉圓角展開區，詳列內部細部結構（含梯形 `Down`/`UP` 塊、多尺度分支 `3×3 / 5×5 / 7×7` 與 `⊕ / Σ` 運算圓點）；
   - 角落放一個帶虛線框的精簡 **Legend（圖例）** 解釋符號與狀態圖示。

---

## 4. 繪圖工具優先序與直接匯入引擎（禁止硬用 Mermaid 湊頂刊圖）

- ❌ **Mermaid 僅限內部草圖**：無法精準控制底部 Step 標題條、斜線局部放大展開、梯形塊、數學圓圈符號與內嵌真實圖片。
- ✅ **首選｜直接使用本技能內建的向量框圖引擎 [scripts/diagram_builder.py](scripts/diagram_builder.py)**：
  - 純 Python 標準庫實作（零額外套件依賴），自動讀取 `config/themes.json` 色票，提供：
    - `phase_box()`（型態 A 附底部標題條分艙框）
    - `dashed_container()`（型態 B 冷／暖虛線大框）
    - `node()` / `trapezoid()` / `op_circle()`（粉彩圓角節點、梯形 `Down/UP` 塊、`⊕/⊗/Σ/σ` 運算符圓點）
    - `ortho_arrow()` / `zoom_callout()`（正交折線箭頭、局部放大雙虛線引線）
    - `legend_box()`（角落符號圖例）
  - **一次同時輸出 `.svg`（向量高解析，可直接給論文或轉 Retina PNG 嵌入 PPT）＋ `.drawio`（Draw.io 原生 XML，使用者可隨時開啟微調每個方塊與線條）！**
- ✅ **簡報內極簡流程（3–5 步）**：若使用者希望在 PowerPoint 裡直接點選改字，改用 `scripts/layout_engine.py` + `scripts/generate_templates.py` 產出原生可編輯 PPTX 粉彩流程卡。

---

## 5. 交付前品質檢查清單

1. **零文字重疊／裁切**：所有標籤寬度留有緩衝，轉出 PNG 後實際目視確認無撞線、無壓字。
2. **動線單一清晰**：從入口到出口只需 1 條主閱讀視線（左→右 或 上→下），正交箭頭不穿越無關方塊。
3. **色碼語意一致**：同一張圖中「突破／可調」永遠暖橘、「主幹／固定」永遠冷藍，且文字一律深黑高對比。
4. **雙格式歸檔**：複雜科研架構圖優先同時交付 `.svg` 與 `.drawio`（若嵌進深色簡報頁，必包覆 `white_figure_plate` 同心白底板）。
