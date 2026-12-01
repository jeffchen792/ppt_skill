---
name: data-visualization
description: >-
  Use this skill when designing, generating, styling, or reviewing scientific
  plots, experimental/simulation charts, heatmaps/contours, or presentation data
  visualizations (Matplotlib, MATLAB, Seaborn, Plotly, or native PPTX charts).
  Enforces Okabe-Ito, Paul Tol, and Viridis/Cividis/Crameri perceptual color
  standards alongside publication vs. presentation mode rules.
---

# Data Visualization & Scientific Color Skill（科學繪圖與數據配色技能）

本技能專注於**科學研究圖表（論文／模擬／實驗數據）與簡報用數據圖表**。核心鐵律：**圖表配色嚴禁憑感覺亂配，必須遵守感知均勻性（OKLCH）與色覺無障礙（CVD-safe）標準，且絕不為裝飾犧牲數據精確度。**

---

## 1. 兩種模式分流（動手前先確認場景）

| 模式 | 適用場景 | 視覺與排版策略 |
| --- | --- | --- |
| **A. 學術論文／嚴謹科學模式（Publication Mode）** | 期刊論文、碩博論文、實驗與模擬歸檔（Matplotlib / MATLAB） | 純白底（`#FFFFFF`）、完整座標軸與刻度（Ticks）、物理量＋單位、誤差棒（Error Bars / CI）、高解析向量輸出（PDF / SVG / ≥ 300 DPI PNG）。 |
| **B. 簡報溝通模式（Presentation Mode）** | 口試簡報、工程彙報、主管／面試簡報 | 對齊 `config/themes.json` 主題、**主角上色＋基準線降為中性灰**、直接標註曲線減少視線跳轉、去除多餘格線、字體放大至遠距投影可讀。 |

---

## 2. 科學圖表標準調色盤（直接調用 `config/themes.json` → `scientific_palettes`）

### A. 離散分類數據（折線圖、柱狀圖、散點分群）

1. **首選黃金標準：Okabe-Ito Palette（Wong Palette，*Nature Methods* 推薦）**
   - 相容紅、綠、藍三種色覺辨識障礙，且黑白列印仍具明度區分度。
   - **完整 8 色 HEX**：橘 `#E69F00`｜天藍 `#56B4E9`｜藍綠 `#009E73`｜黃 `#F0E442`｜深藍 `#0072B2`｜朱紅 `#D55E00`｜紫紅 `#CC79A7`｜黑 `#000000`。
   - **實戰選色優先序（極重要）**：
     - **淺底／白底（`L ≥ 0.95`）**：雙組對比優先取 **深藍 `#0072B2` + 朱紅 `#D55E00`（或粗線橘 `#E69F00`）** → 第三組加 **藍綠 `#009E73`** → 第四組加 **紫紅 `#CC79A7`**。
     - **⚠️ 白底陷阱**：黃色 `#F0E442` 在白底上對比僅 **`1.32:1`（`OKLCH L=0.902`）**，**白底細折線、散點與文字嚴禁使用 `#F0E442`**（僅可用於深色背景或加黑邊框之填色柱狀圖）。
     - **深色簡報底（`L ≤ 0.25`，如 `T01` / `T05`）**：改取高感知亮度序列 **天藍 `#56B4E9` + 橘 `#E69F00`** → 藍綠 `#009E73` → 紫紅 `#CC79A7` → 黃 `#F0E442`（深藍 `#0072B2` 在深底對比僅 `3.54:1`，不宜作暗底細線）。
2. **多組別（5–9 組）或溫潤耐看學術風：Paul Tol's Colour Schemes**
   - 類別較多或搭配 `T02` 莫蘭迪／柔和投影時，採用 **Paul Tol Muted**（`#332288`, `#88CCEE`, `#44AA99`, `#117733`, `#999933`, `#DDCC77`, `#CC6677`, `#882255`, `#AA4499`）或 **Paul Tol Bright**。
3. **簡報溝通模式的「主角 vs. 配角」鐵律**
   - 對照組、無修飾基準材料（如 Pure HBC）、參考虛線一律降為**低彩度中性灰**（如 `#9AA5B1` 虛線），把高彩度色留給主角曲線。

### B. 連續數值、場分佈與熱圖（PES 吸附能面、CAE 溫度／壓力／應力場 Contour）

- ❌ **絕對禁用 `Rainbow` / `Jet` 色圖**：亮度不均勻會在無物理變化處製造假邊界（false artifacts），且色覺障礙者無法判讀。
- ✅ **單向連續數值（Sequential）**：強制使用感知亮度線性遞增的 **`Viridis`**、**`Cividis`**（色盲最佳化），或 **Fabio Crameri Scientific Colour Maps**（首推 **`Batlow`** — 科學界公認最耐看無失真色圖，以及 `Oslo` / `Lapaz`）。
- ✅ **正負雙向發散數值（Diverging，如膨脹 `+` vs. 收縮 `-`、誤差正負、電位差）**：使用感知對稱的雙向色圖（如 Crameri **`Vik`**、**`Berlin`** 或 ColorBrewer **`RdBu` / `BrBG`**），且**數值 `0` 必須精確鎖定在中間中性白／灰**。

---

## 3. 與簡報系統對接與品質檢查

- **簡報圖表三大直覺法則（與 `ppt-content-storytelling` 連動）**：
  - **空間鄰近直接標註（Direct Labeling）**：重點數值與曲線名直接貼在線端或轉折點旁，減少眼睛去遠處圖例來回對照。
  - **跨頁同色同位鎖死（Cross-Slide Consistency）**：同一比較組在整份簡報所有圖表中固定使用相同顏色與左右位置，讓聽眾看一次就記住。
  - **深底簡報放白底論文圖**：若不重繪為暗底圖，必須包在 `ppt-visual-design` 定義的淺色同心圓角底板（`white_figure_plate`）內，遵守 `R_outer = R_inner + P`。
- **交付前檢查清單**：
  1. 座標軸是否標明**物理量與單位**（如 `Capacity (mAh g⁻¹)`、`Force RMSE (eV/Å)`）？
  2. 白底圖是否誤用了高亮度低對比淺黃／淺青細線？
  3. 熱圖／Contour 是否已排除 `Jet` / `Rainbow` 並附上清楚 Colorbar 與單位？
  4. 縮放到投影片實際尺寸後，刻度與圖例是否依然清晰不重疊？

## 4. 擴充預留區

- `examples/`：放置標準範例圖（充放電曲線、Parity plot、PES 熱圖、CAE 流場圖）。
- `scripts/`：放置共用 `matplotlib` `.mplstyle` 或自動繪圖檢查腳本。
