---
name: data-visualization
description: >-
  Use this skill when designing, generating, styling, or reviewing scientific
  plots, experimental/simulation charts, heatmaps/contours, or presentation data
  visualizations (Matplotlib, MATLAB, Seaborn, Plotly, or native PPTX charts).
  Enforces chart-to-slide color harmony, single-hero vs. dual-protagonist rules,
  Okabe-Ito/Paul Tol, and Viridis/Cividis/Crameri perceptual colormaps.
---

# Data Visualization & Scientific Color Skill（科學繪圖與數據配色技能）

本技能專注於**科學研究圖表（論文／模擬／實驗數據）與簡報用數據圖表**。核心鐵律：**圖表配色必須兼顧「與簡報母色系同調」、「主角層級分明」與「感知均勻／色覺無障礙（OKLCH & CVD-safe）」，絕不為裝飾犧牲數據精確度。**

---

## 1. 兩種模式分流（動手前先確認場景）

| 模式 | 適用場景 | 視覺與排版策略 |
| --- | --- | --- |
| **A. 學術論文／嚴謹科學模式（Publication Mode）** | 期刊論文、碩博論文、模擬歸檔（Matplotlib / MATLAB） | 純白底（`#FFFFFF`）、完整座標軸與刻度（Ticks）、物理量＋單位、誤差棒（Error Bars / CI）、高解析向量輸出（PDF / SVG / ≥ 300 DPI PNG）。 |
| **B. 簡報溝通模式（Presentation Mode）** | 口試簡報、工程彙報、主管／面試簡報 | **圖表主角色繼承本頁簡報主色**（與旁邊表格高亮欄一致）、直接標註曲線減少視線跳轉、去除多餘格線與預設灰框、字體放大至投影可讀。 |

---

## 2. 科學圖表選色邏輯（調用 `config/themes.json`）

### A. 簡報圖表先決定「有幾個主角」（極重要！）

1. **情境一｜單一主角突破 vs. 基準組（Single Hero vs. Baselines）**
   - **配法**：唯一主角曲線套用本簡報主題的 `data_palette[0]`（與版面重點色同調，線寬加粗 `3.0–3.5 pt`），其餘對照組與基準線一律壓為**低彩度中性灰**（`baseline_muted` 虛線或淡灰實線）。
2. **情境二｜雙機制權衡對決（Dual-Protagonist Trade-off，如 `6F-HBC` 高容量 vs. `6Cl-HBC` 結構鎖定）**
   - **配法**：**不可把第二主角壓成灰色**（否則觀眾會誤以為它是無關緊要的背景對照組）！同時點亮 `data_palette[0]`（主角 A）與冷暖互補之 `data_palette[1]`（主角 B，維持相近 OKLCH 明度），僅將未修飾基準材料（如 `Pure HBC`）退為 `baseline_muted` 虛線。
3. **情境三｜既有不可重繪之實驗圖（Existing Raster Plots）**
   - 若簡報內嵌既有的論文圖片且已固定材料色碼（例如紅線＝材料 A、藍線＝材料 B），同頁與後續頁的表格高亮、圖說標籤**必須直接繼承該圖片色碼**，維持跨頁一致。

### B. 離散分類標準色庫（無主題綁定或獨立論文出圖時）

1. **首選黃金標準：Okabe-Ito Palette（*Nature Methods* 推薦）**
   - **淺底／白底安全序**：深藍 `#0072B2` ＋ 朱紅 `#D55E00`（雙主角首選）→ 藍綠 `#009E73` → 琥珀橘 `#E69F00` → 紫紅 `#CC79A7`。
   - **⚠️ 白底陷阱**：黃色 `#F0E442` 對白底僅 `1.32:1`，**白底細折線、散點與文字嚴禁使用 `#F0E442`**。
   - **深色簡報底高亮度序**：冰鋼藍 `#7EB2DD`（或天藍 `#56B4E9`）＋ 暖琥珀 `#E69F00` → 薄霧青 `#88BFC0` → 紫紅 `#CC79A7`（深藍 `#0072B2` 在深底過暗，不宜作暗底細線）。
2. **多組別（5–9 組）**：採用 **Paul Tol Muted**（見 `config/themes.json` → `scientific_palettes.paul_tol_muted`）。

### C. 連續數值、場分佈與熱圖（PES 吸附能面、CAE 溫度／應力場 Contour）

- ❌ **絕對禁用 `Rainbow` / `Jet` 色圖**：亮度不均會製造假物理邊界且色盲無法判讀。
- ✅ **單向連續數值（Sequential）**：強制使用 **`Viridis`**、**`Cividis`** 或 **Fabio Crameri `Batlow`**（科學界公認最耐看無失真色圖）。
- ✅ **正負雙向發散數值（Diverging，如膨脹 `+` vs. 收縮 `-`）**：使用感知對稱之 Crameri **`Vik`** 或 **`RdBu`**，且**數值 `0` 必精確鎖定在中間中性白／灰**。

---

## 3. 與簡報系統對接與交付檢查

- **空間鄰近直接標註（Direct Labeling）**：重點數值與曲線名直接貼在線端或轉折點旁，減少眼睛去遠處圖例來回對照。
- **跨頁同色同位鎖死（Cross-Slide Consistency）**：同一比較組在整份簡報所有圖表與表格中固定同色、同側。
- **深底簡報放白底論文圖**：原生可編輯圖表（`add_chart`）在深色頁應直接設為**透明底融入深色畫布**；唯有貼入不可改底色的外部白底圖片時，才包在淺色同心圓角底板（`white_figure_plate`，`R_outer = R_inner + P`）內。
- **交付前檢查清單**：① 座標軸具備物理量與單位；② 白底未誤用高亮度淺黃細線；③ 熱圖無 `Jet`/`Rainbow` 且附 Colorbar；④ 左側圖表主角顏色與右側表格／重點標註完全一致。

## 4. 擴充預留區

- `examples/`：放置標準範例圖（充放電曲線、Parity plot、PES 熱圖、CAE 流場圖）。
- `scripts/`：放置共用 `matplotlib` `.mplstyle` 或自動繪圖檢查腳本。
