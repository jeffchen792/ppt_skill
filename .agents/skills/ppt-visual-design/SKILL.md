---
name: ppt-visual-design
description: >-
  Visual execution, styling, and OOXML component-craft skill (Gate 3) for PowerPoint
  (.pptx). Teaches anti-AI-slop taste, OKLCH/Radix/Okabe-Ito color theory, frosted
  glass, soft edges, editorial tables, and T01-T06 presets. Do NOT use alone for
  building or redesigning a full deck—always start with ppt-deck-builder first.
---

# PPT Visual Design Skill（設計品味、去 AI 味與硬核色彩系統）

> **反向門鎖（Reverse Guard）**：若任務是「新建或大幅改版整份簡報」且尚未完成故事藍圖與版型配對，**必須先載入 [ppt-deck-builder](../ppt-deck-builder/SKILL.md)** 完成 Gate 1–2，不可直接跳過敘事階段開始排投影片。本 Skill 僅於 Gate 3 執行視覺落地、或單獨微調局部頁面樣式時使用。

這份 Skill 教的是**跨主題、跨畫布都通用的「好看的感覺」與可驗證的色彩底層原理**；`config/themes.json` 與 `templates/` 是經過 OKLCH 與 WCAG 校準的預設工具箱（Presets），**不是**要你把每一頁都死板套進同一種框框裡。

---

## 1. 去 AI 味五大品味原則（Taste First）

1. **節奏與不對稱（Rhythm & Asymmetry）**
   - 像電影剪輯一樣切換畫面密度：**大留白觀點頁（40%–50% 留白）↔ 非對稱敘事頁（例：左大片留白＋大標題，右堆疊細節）↔ 高密度數據圖表頁**。
   - **禁忌**：禁止連續兩頁使用相同的「三等分卡片牆」或呆板 50/50 對稱；遇到核心轉折或結論頁，敢於讓半張投影片留空（視覺校準見 `references/style_images/`）。
2. **一頁只有一個視覺主角（Single Focal Point）**
   - 先問：「觀眾掃這頁 3 秒，眼神第一眼會停在哪？」每頁只留 **1 個主角**，其餘主動退後（縮小字級、降對比度、移除邊框）。**每樣都強調＝沒有重點。**
3. **減法與克制畫框（No Box-in-Box）**
   - **不是所有文字都需要畫卡片框。** 對齊、留白與字級差本身就能分群；禁止「大卡片套中卡片、中卡片再套膠囊標籤」的俄羅斯娃娃式裝飾，也禁止無意義裝飾 icon 與廉價彩虹光暈。
4. **字級即重要性＋極致減法（Scale = Importance & Ruthless Subtraction）**
   - **越重要的資訊字體越大，其餘主動退小**：核心數字／大觀點（`44–86 pt`）→ 主標題（`26–36 pt`）→ 核心要點（`18–22 pt`）→ 輔助條件與頁碼（`10.5–14 pt` 降對比）。
   - **不需要呈現的資訊就完全不要放**：刪掉不影響本頁核心論點的眉標、模板名頁尾、重複副標或填充過渡句。
   - **標準字體組合**：英文標題 **`Palatino Linotype`**、英文內文 **`Helvetica`**（Windows 回退 `Arial`）、中文統一 **`PingFang TC`**（`python-pptx` 必寫 `<a:ea typeface="PingFang TC"/>`）；**數據、單位、座標軸與工程參數標籤**可混搭等寬字體（Monospace，如 `JetBrains Mono` / `IBM Plex Mono`，macOS 回退 `Menlo`），立即拉滿工程儀表板精準感。
5. **物理圓角與同心手感（Corner Craft）**
   - 圓角取**短邊長度的 4%–8%**（標準 16:9 下：標籤 `0.18 cm`、卡片預設 **`0.30 cm`**、大底板 `0.50–0.70 cm`）。
   - **同頁固定物理半徑**：同頁大小卡片共用相同物理圓角，逐元件換算 `adj = radius_cm / min(width_cm, height_cm)`（限制於 `[0, 0.5]`）。
   - **同心圓角公式**：底框包內圖且留內距 `P` 時，遵守 `R_outer = R_inner + P`。

---

## 2. 硬核色彩底層原理（First-Principles Color System）

決定配色高不高級的關鍵不是「色環口訣（互補／三角）」，而是**感知明度（Lightness）、彩度（Chroma）與面積比例**：

1. **改用 OKLCH 感知空間思考（取代盲調 HSL / RGB）**
   - HSL 的「50% 亮度」在黃色刺眼、在藍色卻暗沉；**OKLCH `(L, C, H)`** 具備感知均勻性：
     - **同階層等重原則**：並列的多個步驟色或分類標籤（如 `primary` 與 `secondary`），應維持相近的感知亮度 `L` 與彩度 `C`，視覺重量才會平衡（例如淺底機能色控制在 `L ≈ 0.40–0.55`，深底機能色控制在 `L ≈ 0.70–0.84`）。
     - **明度先行檢驗**：轉成黑白灰階仍須一眼分辨層級；正文與背景對比底線 **WCAG AA ≥ 4.5:1**（長文／投影建議 **≥ 7:1**）。
2. **面積鐵律：60-30-10（結構頁）↔ 80-15-5（高留白頁）**
   - **60%–80% 中性基調色**：背景、留白與大面積底色（低彩度 `C < 0.03`）。
   - **15%–30% 輔助結構色**：卡片面、側欄、分隔結構、大標題。
   - **5%–10% 強調色（Accent）**：關鍵數據、唯一主角曲線、核心轉折標記。只要大面積中性色控穩，最後 5%–10% 用高彩度冷暖跳色也絕不雜亂。
3. **兩大高級感微調技巧：Tinted Neutrals ＋ Hue Shifting**
   - **帶色相的中性灰（Tinted Neutrals）**：禁用死純灰 `#808080` 與純黑 `#000000` 硬撞純白；冷藍主題混一點藍灰（如 Tailwind `Slate`）、暖米白／赤陶主題混一點暖褐灰（如 `Stone`）、莫蘭迪綠混鼠尾草灰。
   - **色相偏移（Hue Shifting）**：同色系做明暗階梯時不要只加減黑白——**亮部色相微偏暖（往黃偏移）、暗部色相微偏冷（往藍／紫偏移）**，層次才乾淨不髒濁。
4. **Radix 12 階語意對位法（擴充新主題時的標準結構）**
   建立任何新色票時，依 **Radix Colors** 語意階梯對號入座，省去盲猜深淺：
   - `Steps 1–2` → 頁面底色與基礎卡片面（`bg` / `surface`）
   - `Steps 3–5` → 次級區塊、柔底塊與浮起卡片（`surface_tint` / `surface_elevated`）
   - `Steps 6–8` → 細分隔線與卡片邊框（`border`）
   - `Steps 9–10` → 實心主色與 5%–10% 強調焦點（`primary` / `secondary` / `accent`）
   - `Steps 11–12` → 低對比輔助文字（`text_muted` / `text_secondary`）與高對比主文字（`text_primary`）
5. **四大標竿色庫分工（不憑感覺亂湊色）**
   - **人文／編輯／復古氣質配色**：查 **和田三造《配色總鑑》（Sanzo Wada）** 或 **Nippon Colors（日本傳統色）** 挑低侵略性 2–4 色組合。
   - **系統化 UI 與中性灰階梯**：查 **Radix Colors** 或 **Tailwind CSS v4（OKLCH 校準色階）**。
   - **科學圖表與數據視覺化**：離散分類用 **Okabe-Ito** 或 **Paul Tol**；連續熱圖用 **Viridis / Cividis / Fabio Crameri（如 `Batlow`）**，**嚴禁 Rainbow / Jet**（詳見 `data-visualization` Skill 與 `config/themes.json` 的 `scientific_palettes`）。
   - **深色頁放白底科學圖鐵律**：必包在淺色同心圓角底板（`white_figure_plate`）內，禁直接貼白塊補丁。

### 不同色系適合出現在什麼地方？

| 色系氣質 | 最適合的場合與頁面類型 | 什麼時候**不要**用 |
| --- | --- | --- |
| **純白＋深海藍**（學術理性） | 滿是白底論文圖表的結果頁、公式推導、明亮教室／會議室、需列印講義 | 暗場大禮堂（大面積純白易刺眼） |
| **冷霧灰＋深鐵青**（工程結構，`Slate` 系） | CAE／機構／系統架構、規格與參數表、工程求職面試的技術拆解頁 | 偏感性、個人敘事類頁面 |
| **深炭藍／深海青＋霧面層次＋微金**（冷冽科技） | 開場封面、章節過場、暗場演講、核心大數字、願景與架構展示 | 塞滿密密麻麻小字或無處理的多張白底論文圖 |
| **燕麥米白＋莫蘭迪綠／霧藍／赤陶**（和田三造／`Stone` 編輯系） | 研究動機與故事、個人特質、概念比較、研究反思與結語 | 需極端高反差警示或大量螢光顯微影像時 |
| **極簡黑白灰＋單一亮點色**（極致克制） | 作品集、單一關鍵圖表特寫、高度自信的極簡短講 | 同時有 4–5 組數據需區分顏色的複雜圖表頁 |

---

## 3. 硬核科技美學進階技巧（SpaceX × NVIDIA 法則，適用深色與工程簡報）

製作 `T01`、`T05` 或高張力硬體／模擬展示頁時，額外套用以下原則：

- **Dark Mode 用於控光，而非炫技**：以 `#000000` 或極深冷炭灰 `#0B0D10`（投影層次優於純黑）吸收雜光，搭配 **Hardware-First**（實物／3D 模型／架構圖去背融入黑底，文字退居二線）與極端字級對比（`60–120 pt` Hero Numbers 配 `12–14 pt` 短標）。
- **兩種深色分支語彙**：
  - **SpaceX（冷峻航太工業）**：純黑＋白＋中性灰、大量留黑、極細水平線（Hairline）、HUD 抬頭顯示器風格標註、幾何無襯線全大寫加寬字距，幾乎不用高飽和裝飾色。
  - **NVIDIA（高對比運算硬體）**：極深黑 `#050505` / `#0B0D10`＋深灰容器 `#14161A`＋`1px` 微亮邊框（`#2A2E35` 或 15% 白）＋**單一**高明度強調色（≤10%，如 `#00D2FF`、`#FF5500`、`#76B900`）。
- **Bento Grid（非等分便當盒網格）**：單頁須呈現 4–6 個規格、模擬參數或優勢時，取代條列式文字——將畫面切成**大小不一**的圓角深灰方塊配 `1px` 細框，每格只放「1 個超大數字＋1 行短標」（與呆板 AI 等分卡片牆的差別在於**大小反差與單一核心數字**）。
- **克制微光暈景深（Subtle Glow）**：在核心主視覺背後放低透明度（10%–20%）的同色系放射狀漸層圓營造立體景深；切忌過亮淪為電競風。
- **圖表直接敘事**：刪除預設灰底、外框、多餘格線與遠距圖例（Legend），次要數據壓暗灰、主角數據點亮並直接將數值標於線端或柱頂。

---

## 4. 進階質感素材工藝（毛玻璃、毛邊羽化與高級編輯風表格）

當頁面需要層次質感或建立可重複複製的元件素材時，採用以下經 OOXML 實測零警告的原生作法：

1. **原生毛玻璃卡片（Frosted Glassmorphism）**
   - **四層組合**：後方柔和環境光暈 ＋ `135°` 對角半透明漸層填滿（`<a:gradFill>` `ang="8100000"`：深底白色 `alpha=19000 → 8500`；淺底白色 `alpha=86000 → 68000`）＋ `1pt` 半透明折射細框（`<a:ln w="12700">`）＋ 柔焦懸浮陰影（`<a:outerShdw blurRad="279400">`）。
   - **OOXML 子元素順序鐵律**：`<p:spPr>` 內必須嚴格依序排列 `xfrm` → `prstGeom` → `gradFill/solidFill` → `ln` → `effectLst`，避免觸發 PowerPoint 修復提示。
2. **毛邊／羽化柔化技術（Feathered Soft-Edges）**
   - **高斯環境柔光球（Feathered Orbs）**：使用平滑衰減至邊緣 `alpha = 0`（Gaussian × Hann window）的輕量 32-bit RGBA 透明光暈圖置於毛玻璃後方，跨 PowerPoint / Keynote / PDF 皆零硬邊。
   - **圖片邊緣漸隱遮罩（Feathered Edge Vignette）**：以背景色 `alpha="100000"` 線性漸變至 `alpha="0"` 的無邊框矩形蓋在照片或模擬圖邊緣，無縫羽化融入背景。
   - **原生 `<a:softEdge>` 柔邊**：在 `<a:effectLst>` 加入 `<a:softEdge rad="190500"/>`（`15 pt`；`1 pt = 12700 EMU`）可使形狀或貼圖邊緣產生原生柔邊。
3. **高級編輯風三線表格（Editorial Hairline Table）**
   - 移除預設 `tableStyleId` 與所有垂直格線（`<a:lnL><a:noFill/></a:lnL>`、`<a:lnR><a:noFill/></a:lnR>`）；僅保留表頭頂底線、資料列極淡分隔細線與收尾底線。
   - 設定 `anchor="ctr"` 垂直置中與寬鬆內距（左右 `0.167 in`、上下 `0.10 in`）；文字欄靠左、數據欄靠右對齊；並將**主角數據欄**填上 `7%–12%` 主色與背景預混之實心微光 RGB 底色。

---

## 5. 預設工具箱（Presets，已通過 OKLCH 與 WCAG 校準）

完整色碼與科學圖表標準色盤見 [config/themes.json](../../../config/themes.json)：

| Theme ID | 參考模板 | 色彩基調與定位 |
| --- | --- | --- |
| `T01_Cold_Dark_Tech` | `templates/T01_冷冽深色科技風.pptx` | 冷藍 Slate 暗調（`L=0.19`）＋冰藍／青碧／暖金（`L≈0.74–0.81`），適合封面、流程與 HPC/AI 展示 |
| `T02_Morandi_Editorial` | `templates/T02_清新文青莫蘭迪風.pptx` | 暖燕麥底＋鼠尾草綠／霧藍／赤陶（同處 `L≈0.50–0.53` 等重帶），適合動機敘事、個人特質與結語 |
| `T03_Swiss_Academic` | `templates/T03_學術極簡純白風.pptx` | 純白零補丁感＋深海藍＋Okabe-Ito 淺底安全序列，適合高密度白底科學論文圖表頁 |
| `T04_Engineering_Slate` | `templates/T04_工程結構冷灰風.pptx` | 冷霧灰＋純白卡片＋深機電青，適合 CAE／熱流／參數比較與面試連結 |
| `T05_Glassmorphic_Teal` | `templates/T05_深海毛玻璃風.pptx` | 深海霧面階梯＋等重雙青藍（`#5EC4D4` / `#5CB0CA`）＋暖金，適合非對稱大標題＋堆疊編號卡片頁 |
| `T06_Hardcore_Tech` | `templates/T06_硬核科技風.pptx` | SpaceX × NVIDIA 極深黑 `#0B0D10`＋非等分 Bento Grid＋單一電光強調色（`#00D2FF` / `#76B900` / `#FF5500`） |
| `T06_Hardcore_Tech` | `templates/T06_硬核科技風.pptx` | SpaceX × NVIDIA 硬核炭黑（`#0B0D10` / `#14161A`）＋單一高明度強調色（`#00D2FF` / 可替換 `#76B900`・`#FF5500`）＋Bento Grid 與等寬字體規格 |

另見 `templates/三種風格_簡報樣稿.pptx` 作為進階多頁構圖參考。

---

## 6. 執行、可重用元件匯入與驗收規範

- **標準畫布**：預設 `13.333 × 7.5 in`（`33.87 × 19.05 cm`），左右邊距 `0.65 in`，上下邊距 `0.45 in`。
- **直接匯入既有特效函式（禁止手湊底層 XML）**：產出新簡報時，直接從 `scripts/generate_templates.py` 匯入已驗證零警告的原生元件函式：
  - `add_frosted_glass_card`（毛玻璃卡片）、`add_feathered_orb`（高斯羽化柔光球）、`add_feathered_edge_mask`（圖片毛邊漸隱遮罩）、`add_editorial_table`（無垂直線三線表）、`add_rounded_rect`（自動算 `0.30 cm` 圓角）、`add_text`（自動寫入 `a:ea="PingFang TC"`）。
- **做簡報途中按需呼叫專項技能（On-Demand Handoff）**：
  - 發現該頁需要**流程圖、研究方法管線（如 DFT → MLIP → GCMC）、演算法決策樹或系統架構圖** → 立即載入 [diagram-design/SKILL.md](../diagram-design/SKILL.md) 設計動線與節點，再以本頁主題色嵌回投影片。
  - 發現該頁需要**科學數據圖表、折線／散點對比或熱圖 Contour** → 立即載入 [data-visualization/SKILL.md](../data-visualization/SKILL.md) 繪製，再依深淺底規則嵌回投影片。
- **原生可編輯**：形狀、文字、表格、圖表皆使用 PowerPoint 原生可編輯物件，不以整頁截圖冒充範本。
- **更新預設範本**：修改 `config/themes.json` 後執行 `.venv/bin/python scripts/generate_templates.py`。
- **強制自動化 QA**：任何產出的 `.pptx` 交付前必須實際執行 `.venv/bin/python scripts/validate_pptx.py <output.pptx>` 且回傳 `[PASS]`，再做視覺檢查。
