---
name: data-visualization
description: >-
  Scientific plotting and presentation chart skill (Matplotlib/MATLAB/PPTX).
  Covers publication vs. presentation mode, dual-protagonist and inherited
  colors, scientific rigor (units, error bands, Okabe-Ito/Viridis/Batlow/Vik,
  width-based font scaling), and plot_template.py CLI usage.
---

# Data Visualization Skill（科學繪圖與數據配色）

嵌入簡報時一律遵守 [`ppt-design`](../ppt-design/SKILL.md) 配色優先序：**既有論文原圖色碼 > 簡報主題色**、**雙主角 > 單重點色**、**同組同色同側鎖死**。不為裝飾犧牲數據精確度。

## 1. 模式分流

| 模式 | 場景 | 核心策略 |
| --- | --- | --- |
| **Publication（論文嚴謹）** | 期刊／碩博論文歸檔 | 純白底 `#FFFFFF`、完整軸框與刻度、物理量＋單位、PNG 300 dpi + SVG/PDF 向量檔。 |
| **Presentation（簡報溝通）** | 口試／工程／面試簡報 | 繼承既有科學色碼、直接標註（Direct Labeling）減少圖例掃視、按投影實寬調字級。 |

## 2. 主角配色與既有色繼承

- **單主角 vs. 基準**：主角用主題或 Okabe-Ito 首位亮色，輔助基準降為 `baseline_muted` 灰虛線。
- **雙主角對決（Dual-Protagonist）**：兩組同等重要主角（如 6F vs. 6Cl）**皆保持彩度**（`data_palette[0]` + `[1]`），絕不把第二主角壓灰；僅未修飾基準組退灰虛線。
- **既有不可重繪實驗圖**：簡報同頁與後續表格、標籤**直接繼承原圖材料色碼**，不強行重塗。

## 3. 四條科學嚴謹守則

1. **物理量與比較基準**：必標軸單位、分母與參考態；僅換 X 軸顯示單位時沿用原分箱與 Y 值並逐組驗算換算係數。
2. **誤差與視覺層定義**：清楚區分原始點、分箱均值、平滑線與擬合，保留缺測斷口（NaN），圖說（`--layer-label`）明確寫出 SD、SEM 或 CI 定義。
3. **色覺安全與感知均勻色圖**：
   - 離散分類首選 **Okabe-Ito**（白底：`#0072B2`、`#D55E00`、`#009E73`、`#E69F00`、`#CC79A7`；深底：`#7EB2DD`、`#E69F00`、`#88BFC0`、`#CC79A7`）；5–9 組用 `themes.json` 的 `paul_tol_muted`。
   - 連續場用 **`Viridis` / `Cividis` / Crameri `Batlow`**；正負發散場用 **`Vik` / `RdBu`**（`0` 鎖定中性白／灰）。
   - ❌ **禁用 `Jet` / `Rainbow`**；❌ **白底細線與文字禁用 `#F0E442`**（對比僅 1.32:1）。
4. **依最終寬度定字級**：先指定 `--width-in` 與 `--profile`（`paper` 10/8pt、`report` 15/12pt、`slides` 20/16pt），縮放後按實際印刷或投影片尺寸目視確認刻度不互擠。

## 4. 範本腳本快速指令（`plot_template.py`）

支援 `trend`（`series,x,y,trend`）、`band`（`series,x,y,lower,upper`）、`panels`（`panel,series,x,y`）三模式（範例 CSV 見 `examples/templates/`），完整參數執行 `--help`：

```bash
PLOT=.agents/skills/data-visualization/scripts/plot_template.py
python3 "$PLOT" --help
python3 "$PLOT" band .agents/skills/data-visualization/examples/templates/band.csv \
  --width-in 6.0 --profile slides --colors '#0072B2' '#D55E00' \
  --x-label "Capacity (mAh/g)" --y-label "Binding energy (eV)" \
  --layer-label "Bands: ±1 SD about mean." --out output/fig_band
```
預設輸出 300 dpi PNG、可編輯 SVG 與 `.caption.txt`（需 PDF 加 `--formats png svg pdf`）。
