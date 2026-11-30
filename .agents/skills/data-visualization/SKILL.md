---
name: data-visualization
description: >-
  Use this skill when designing, generating, styling, or reviewing scientific
  plots, experimental/simulation charts, or presentation data visualizations
  (Matplotlib, MATLAB, Seaborn, Plotly, or native PPTX charts). Shares color
  tokens and typography from config/themes.json while strictly separating
  publication-grade scientific rigor from presentation-oriented storytelling charts.
---

# Data Visualization & Chart Skill（數據圖表與科學繪圖技能）

> **狀態**：預留架構（Draft Scaffold — 已接軌共用設計系統 `config/themes.json`，細部繪圖模板、範例與驗證腳本待後續補充）。

本技能專注於**科學研究圖表（論文／模擬／實驗數據）與簡報用數據圖表**。核心原則：**科學圖表絕不為了迎合簡報美學而犧牲數據的可讀性、精確度與嚴謹性**。

## 1. 兩種模式分流（嚴格區隔場景）

動手繪圖前，必須先確認目標用途屬於哪一種模式：

| 模式 | 適用場景 | 視覺與排版策略 |
| --- | --- | --- |
| **A. 學術論文／嚴謹科學模式（Publication Mode）** | 期刊論文、碩博論文、實驗與模擬數據歸檔（如 Matplotlib / MATLAB） | 純白底色（`#FFFFFF`）、完整座標軸與刻度（Ticks）、單位與誤差棒（Error Bars / CI）、清楚圖例（Legend）、高解析度向量輸出（PDF / SVG / ≥ 300 DPI PNG）；可依需求遵守期刊或 MATLAB 繪圖規範。 |
| **B. 簡報溝通模式（Presentation Mode）** | 口試簡報、工程彙報、主管／面試簡報 | 對齊 `config/themes.json` 對應主題（`T01–T05`）、直接資料標註（Direct Labeling）減少視線跳轉、以主題強調色突顯關鍵曲線或轉折點、去除多餘格線；字體放大至投影可讀水準。 |

## 2. 與共用設計系統（Design System）的對接

- **色票與色覺友善**：讀取 [config/themes.json](../../../config/themes.json) 的色覺友善數據色盤（避開紅綠衝突，優先藍／橘／青／赭紅對比）。
- **字體一致**：英文數值與軸標籤優先 `Helvetica`（或期刊指定字體），中文標籤統一 `PingFang TC`。
- **深底簡報貼白底科學圖鐵律**：若將「模式 A」產出的白底科學圖放進深色簡報（如 `T01` / `T05`），務必依 `ppt-visual-design` 規範加上同心圓角淺色底板（`white_figure_plate`），不直接生硬貼上。

## 3. 數據圖表專屬品質檢查（獨立於簡報與流程圖）

- **數據誠實性**：確認座標軸起點、對數刻度（log scale）、誤差範圍與樣本數標示正確，不截斷誤導趨勢。
- **軸線、刻度與圖例**：軸標題必須含物理量與單位（例如 `Capacity (mAh/g)`、`Temperature (K)`）；圖例不可遮擋數據曲線。
- **視覺降噪**：去背框（依期刊習慣保留或移除 top/right spines）、格線低對比（subtle grid）、重點數據與背景參考線在線寬與透明度上有明確區分。
- **跨媒體可讀性**：縮放到實際版面寬度（如單欄 8.5 cm 或投影片半頁寬）後，刻度數字與圖例文字仍清晰可辨。

## 4. 目錄預留區

- `examples/`：放置常用科學圖與簡報圖範例（如充放電曲線、等溫吸附線、誤差分佈圖、多子圖對比）。
- `scripts/`：放置共用繪圖樣式檔與腳本（例如 `matplotlib` `.mplstyle`、MATLAB 配色/字體腳本、圖表自動檢查工具）。

## 5. 個人補充規範區（TODO — 供日後持續擴充）

- [ ] 常用繪圖工具與預設樣式檔（Python `matplotlib` / `seaborn` `.mplstyle`、MATLAB 腳本）
- [ ] 常用科學圖類型模板（折線圖、散點圖＋擬合、Parity plot、雙 Y 軸、多子圖 subplot、熱圖）
- [ ] 期刊欄位寬度、字級、線寬（pt）與 marker 大小慣例
- [ ] 匯出格式標準（PDF / SVG / 300–600 DPI PNG）
