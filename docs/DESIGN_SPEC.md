# 設計規格與色票手冊（Design Specification）

更新日期：2026-12-01  
單一設定檔來源：`config/themes.json`（v0.2.0 — 已整合 OKLCH 校準、Radix 12 階語意與 Okabe-Ito 科學色盤）

---

## 一、核心視覺與幾何規則

1. **品味與減法優先**：打破連續等分卡片牆，依重要性拉開字級反差（核心數字 `44–86 pt` → 標題 `26–36 pt` → 重點 `18–22 pt` → 輔助 `11–14 pt`）；不影響核心論點的資訊一律刪除。
2. **畫布尺寸**：標準 16:9 **`13.333 × 7.5 英吋`（`33.87 × 19.05 cm`）**。
3. **字體組合**：
   - **標題**：英文 **`Palatino Linotype`**（襯線）＋ 中文 **`PingFang TC`**（無襯線黑體，備援 `Noto Sans TC`／`Microsoft JhengHei`）
   - **內文／標籤**：英文 **`Helvetica`**（無襯線）＋ 中文 **`PingFang TC`**（Windows 跨平台回退 `Arial`／`Microsoft JhengHei`）
4. **圓角與同心公式**：
   - 單框圓角取短邊 **4%～8%**（標籤 `0.18 cm`、一般卡片預設 **`0.30 cm`**、大型底板 `0.50–0.70 cm`）。
   - **同頁固定物理半徑**，並遵守同心圓角公式 $R_{\text{外框}} = R_{\text{內圖}} + P$。

---

## 二、色彩系統底層架構（First Principles）

1. **OKLCH 感知均勻校準**：同階層機能色（如 `primary` 與 `secondary`）對齊相近感知亮度 `L`，避免傳統 HSL 造成的視覺輕重失衡。
2. **面積鐵律**：結構化卡片頁採 **`60 - 30 - 10`**（中性底 / 結構色 / 強調色）；高留白觀點頁收斂至 **`80 - 15 - 5`**。
3. **Tinted Neutrals ＋ Hue Shifting**：禁用純灰 `#808080`；灰階混入主題色溫（Slate / Stone / Sage），明暗變化時亮部微偏暖、暗部微偏冷。
4. **Radix 12 階語意對位**：`1–2` 底色 → `3–5` 柔底塊／浮起層 → `6–8` 邊框細線 → `9–10` 主色／強調色 → `11–12` 輔助字／主文字。
5. **科學繪圖標準色盤（`scientific_palettes`）**：
   - **離散分類**：*Nature Methods* 推薦 **Okabe-Ito**（區分淺底安全序與深底高亮度序，白底細線避開 `#F0E442` 黃）與 **Paul Tol Muted**；基準線統一降為中性灰。
   - **連續熱圖／Contour**：強制使用感知均勻之 **`Viridis` / `Cividis` / Crameri `Batlow`**（正負發散用 **`Vik` / `RdBu`**），嚴禁 `Rainbow` / `Jet`。

---

## 三、五套預設主題總覽（`config/themes.json`）

| 代號 | 名稱 | 色彩靈感與校準 | 背景 / 卡片 | 主色 / 輔色 / 強調色 |
| --- | --- | --- | --- | --- |
| **T01** | 冷冽深色科技風 | Radix Slate Dark + Okabe-Ito Dark | `#0D1520` / `#152232` | `#56B4E9` / `#3DD1C2` / `#F0B45A` |
| **T02** | 清新文青莫蘭迪風 | 和田三造 / Stone 暖灰（`L≈0.50–0.53` 等重） | `#F4F1EC` / `#FCFBF8` | `#4F695E` / `#536A7A` / `#9B563F` |
| **T03** | 學術極簡純白風 | Swiss Grid + Okabe-Ito Light-Safe | `#FFFFFF` / `#F6F8FA` | `#1D4A75` / `#0072B2` / `#D55E00` |
| **T04** | 工程結構冷灰風 | Tailwind / Radix Slate & Cyan | `#F1F4F6` / `#FFFFFF` | `#244C5A` / `#2F6D75` / `#9A5F16` |
| **T05** | 深海毛玻璃風 | Dark Teal + OKLCH 等重雙青藍（`L≈0.71–0.77`） | `#0C1A24` / `#132736` | `#5EC4D4` / `#5CB0CA` / `#E8C97A` |
| **T06** | 硬核科技風 | SpaceX 光影控場 + NVIDIA Bento Grid（70/20/10） | `#0B0D10` / `#14161A` | `#00D2FF` / `#E5E7EB` / `#00D2FF`（可換 `#76B900`・`#FF5500`） |
