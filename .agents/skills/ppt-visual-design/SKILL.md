---
name: ppt-visual-design
description: >-
  Visual execution, art-directed color pairing, and OOXML component-craft skill
  (Gate 3) for PowerPoint (.pptx). Teaches anti-AI-slop taste, case-driven color
  direction (block fills vs. crisp ink, light/dark sibling breathing, OKLCH/WCAG),
  frosted glass, soft edges, editorial tables, and T01-T06 presets. Do NOT use alone
  for building or redesigning a full deck—always start with ppt-deck-builder first.
---

# PPT Visual Design Skill（設計品味、美術指導選色邏輯與質感工藝）

> **反向門鎖（Reverse Guard）**：若任務是「新建或大幅改版整份簡報」且尚未完成故事藍圖與母色系鎖定，**必須先載入 [ppt-deck-builder](../ppt-deck-builder/SKILL.md)** 完成 Gate 1–2，不可直接跳過敘事階段開始排投影片。本 Skill 僅於 Gate 3 執行視覺落地、或單獨微調局部頁面樣式時使用。

這份 Skill 賦予 Agent **資深美術指導（Art Director）的審美與選色腦袋**；`config/themes.json` 與 `templates/` 是校準好的情境色票與可重用工藝庫，核心在於理解**「為什麼這樣配好看、顏色該放在色塊還是文字」**。

---

## 1. 去 AI 味五大品味原則（Taste First）

1. **節奏與不對稱（Rhythm & Asymmetry）**
   - 像電影剪輯切換畫面密度：**大留白觀點頁（40%–50% 留白）↔ 非對稱敘事頁（左大標題留白，右堆疊細節）↔ 高密度數據圖表頁**。
   - **禁忌**：禁止連續兩頁使用相同的「三等分卡片牆」或呆板 50/50 對稱；遇到核心轉折頁，敢於讓半張投影片留空（視覺基準見 `references/style_images/`）。
2. **一頁只有一個視覺主角（Single Focal Point）**
   - 先問：「觀眾掃 3 秒，眼神第一眼停在哪？」每頁只點亮 **1 個主角卡片／數字／曲線**，其餘主動退後（縮小字級、退回白／灰底、降對比）。**三個步驟塗三種鮮豔色＝沒有重點。**
3. **減法與克制畫框（No Box-in-Box）**
   - 對齊、留白與字級差本身就能分群；禁止「大卡套中卡再套膠囊」的俄羅斯娃娃裝飾、無意義 icon 與廉價彩虹光暈。
4. **字級即重要性＋極致減法（Scale = Importance）**
   - 核心數字／大觀點（`44–92 pt`）→ 主標題（`26–36 pt`）→ 核心要點（`18–22 pt`）→ 輔助條件與頁碼（`10.5–14 pt`）。不影響本頁論點的雜訊一律刪除。
   - **標準字體**：英文標題 **`Palatino Linotype`**、英文內文 **`Helvetica`**、中文統一 **`PingFang TC`**（必寫 `<a:ea typeface="PingFang TC"/>`）；工程規格／數據單位可混搭等寬字 **`Menlo` / `JetBrains Mono`**。
5. **物理圓角與同心手感（Corner Craft）**
   - 同頁大小卡片共用固定物理圓角（預設 **`0.30 cm`**，標籤 `0.18 cm`，大底板 `0.55 cm`），逐元件換算 `adj = radius_cm / min(width_cm, height_cm)`；外框包內圖遵守 `R_outer = R_inner + P`。

---

## 2. 美術指導的選色邏輯（Art-Director Color Playbook）

沒受過美術訓練最常踩的坑是「挑三個鮮豔色平分秋色」與「拿淺亮色寫小字，看不清就加黑壓成泥巴色」。請嚴格遵守以下 **5 條美術選色心法**：

### 心法一：「色塊色」與「文字墨水色」嚴格分家（保持色彩清透不髒濁）
- **好看的顏色拿來鋪「色塊底」，文字永遠用乾淨的深炭黑或霜白！**
  - 清透鼠尾草綠、溫潤焦糖赤陶、粉霧丁香灰、冰霧鋼鐵藍、奶油香檳白，之所以高級是因為**明度乾淨、不摻黑泥**（見 `references/style_images/`）。
  - 把它們當作**卡片或重點區塊的填滿色（`hero_block` / `surface_tint` / `sub_block`）**，上面搭配高對比的濃縮咖啡黑（`#1E1B18`）或純淨冰白（`#F4F7FB`）文字。
  - **絕對禁止**：為了拿亮橘／粉綠去寫 `12 pt` 小字而把顏色加黑壓成暗沉的「生鏽土黃」或「豬肝紅棕」。小字一律乖乖用中性灰黑階（`text_primary` / `text_secondary`）。

### 心法二：60-30-10 的真相——「30% 是結構灰階與同調底塊，不是第二種鮮豔色」
- **60%–80% 畫布底色（`bg`）**：帶極微色溫的紙白、燕麥奶白、冰霧灰或午夜墨黑（絕不用死純灰 `#808080`）。
- **15%–30% 結構層（`surface` / `surface_tint` / 文字墨水）**：撐起版面分區的無彩色或極低彩度同調色塊。
- **5%–10% 唯一視覺焦點（`hero_block` / `primary`）**：全頁唯一的主角卡片、關鍵大數字或主角曲線。**非數據比較頁禁止同時出現三種不同色相的彩色（No Traffic-Light Triads）！**

### 心法三：依不同 Case 套用「5 大有想法的配對公式」
動手前先問「這場報告要給聽眾什麼氣質印象？」再選配對邏輯：

| Case 情境 | 美術配對公式（為什麼好看） | 實戰用色手法 | 對應預設 |
| --- | --- | --- | --- |
| **A. 敘事故事／個人面試／產品概念** | **清透冷粉底 × 溫潤暖色塊**（Editorial 冷暖互襯） | 奶油燕麥與清透鼠尾草薄荷色塊打底，放 **1 塊焦糖赤陶主角卡**吸睛，全頁深炭黑字＋極細墨線 | `T02_Morandi_Editorial` |
| **B. 系統架構／AI 軟體／工程拆解** | **冰霧鋼鐵藍 × 純黑純白極限對撞**（同色系明暗呼吸） | 淺底冰霧灰（`#EAEEF4`）上並排**純白資訊卡＋唯一 1 張午夜炭黑重點卡（`#0E1622`）**；可與午夜深藍頁同檔交替呼吸 | `T04`（淺）↔ `T01`（深） |
| **C. 前沿科學願景／能源材料／開場** | **深邃自然暗調 × 奶油香檳微光**（氛圍光感法） | 深墨松青漸層至薄霧海青毛玻璃，用**發光奶油香檳白（`#EFE6CC`）**提亮關鍵數據，告別俗氣土豪正黃 | `T05_Glassmorphic_Teal` |
| **D. 碩博口試／滿滿白底期刊論文圖** | **瑞士紙白退讓 × 圖表雙主角撞色**（內容優先法） | 版面退讓為純白＋極淡冷灰＋單一學院深海藍錨點，將鮮明冷暖對決（寶藍 vs. 朱砂橘）100% 留給實驗曲線 | `T03_Swiss_Academic` |
| **E. 硬體晶片／GPU／航太極限發表** | **消光炭黑控光 × 單一 10% 電光色**（極致純粹法） | 90% 消光炭黑 `#0B0D10`＋深灰 Bento 格，整份簡報**只挑 1 個電光色**（電光青／運算綠／航太橘擇一，絕不混用） | `T06_Hardcore_Tech` |

### 心法四：遇到「指定品牌／學校代表色」或「既有實驗圖」怎麼動態選色？
1. **既有圖片優先（Image-First）**：若使用者已有大量不可重繪的白底論文圖，主體頁必選淺底（`T03` / `T04`），不選黑底硬貼十幾塊白補丁；若原圖已固定材料色碼，全檔表格與標籤必須**繼承原圖色碼**。
2. **自訂品牌色馴化公式（OKLCH Taming）**：若要對齊學校／目標公司識別色（如台大酒紅、TSMC 紅、NVIDIA 綠），**切勿直接拿刺眼純原色塗滿畫面**——保留其色相 `H`：
   - 做**淺底柔和次色塊**：拉高明度 `L ≈ 0.90–0.94`、壓低彩度 `C ≈ 0.02–0.04`；
   - 做**淺底重點文字／線條**：收斂明度至 `L ≈ 0.36–0.48`（確保對卡片底色 WCAG AA `≥ 4.5:1`）；
   - 做**深底發光強調色**：提亮至 `L ≈ 0.74–0.85`、彩度 `C ≈ 0.10–0.15`。

### 心法五：圖表同調 ＋ 淺底零髒光球 ＋ 多層底色對比度驗證
- **圖表認祖歸宗**：同頁左側圖表的主角曲線，必須與右側表格高亮欄／重點標記使用**同一個色系**，禁止圖表畫藍紅、旁邊表格卻塗綠配黃。
- **淺底禁放彩色柔光球**：高斯羽化柔光球僅用於深色氛圍頁（`T01` / `T05` / `T06`）營造景深；淺底頁（`T02` / `T03` / `T04`）一律不放彩色發光球，避免像紙面暈開汙漬。
- **全底層 WCAG AA 驗證**：文字色不僅對 `bg` 要 `≥ 4.5:1`，疊在 `surface` 與 `surface_tint` / `surface_elevated` 卡片上也必須 **`≥ 4.5:1`**（投影正文建議 `≥ 7:1`）。

---

## 3. 硬核科技美學進階技巧（SpaceX × NVIDIA 法則，適用 `T01` / `T05` / `T06`）

- **Dark Mode 用於控光**：以 `#0B0D10` / `#0B121C` 吸收雜光，搭配去背 3D 模型／架構圖與極端字級反差（`60–100 pt` 大數字配 `11–13 pt` 等寬短標）。
- **Bento Grid（非等分便當盒網格）**：單頁呈現 4–6 個規格時，切成**大小不一**的圓角方塊，僅主角大格套用 `hero_block` 或微亮細框，每格只放「1 個超大數字＋1 行短標」。
- **克制單色微光暈（12%–22% Alpha）**：僅在深底主視覺或毛玻璃後方放單一主色放射柔光，切忌雙色亂疊淪為電競風。

---

## 4. 幾何安全區、防重疊與留白控管（Geometric Precision & Anti-Overlap）

**絕對禁止憑感覺手寫裸座標（如亂猜 `Inches(2.76)`）！** 排每頁時強制遵守以下幾何規則並直接使用 [layout_engine.py](../../../scripts/layout_engine.py)：

1. **16:9 畫布安全憲法（`13.333 × 7.500 in`）**
   - **外圍留白邊距**：左右 `0.65 in`（可用寬度 `12.033 in`）、上 `0.45 in`、內容安全底線 **`6.88 in`**（`6.90–7.50 in` 為頁尾禁區，僅右下角 `y = 7.08 in` 可放頁碼）。
   - **標題區 vs. 內容區**：標題＋細線止於 `y = 1.49 in`，內容區從 **`y = 1.76 in`** 開始，中間必留 **`≥ 0.27 in`** 呼吸縫隙。
2. **間距與卡片內距鐵律（Gutters & Padding）**
   - **元件間距（Gutter）**：相鄰卡片、圖表、表格之間必留 **`0.22–0.32 in`**（禁止貼死或 `< 0.15 in`）。
   - **卡片內距（Inner Padding）**：文字框距離卡片外緣左右至少 **`0.24–0.30 in`**、上下至少 **`0.20–0.26 in`**；用 `card_rect.inset(0.28, 0.22)` 自動算出內部安全區。
3. **動態流式堆疊防文字撐爆（Auto-Flow `VStack`）**
   - `python-pptx` 不會自動回傳換行後高度，中英文混排最容易「字數多一行就撞穿下方文字框或撐爆卡片」。
   - **正確作法**：從 `scripts/layout_engine.py` 匯入 `content_rect()`、`Rect.split_h()`、`Rect.split_v()` 與 `VStack`：
     - 用 `split_h([38, 62], gap=0.45)` 或 `split_v([1, 1, 1], gap=0.26)` 切出保證零重疊的區塊；
     - 卡片內文字一律用 `VStack(card_rect.inset(0.28, 0.22), gap=0.14).place_text(text, font_pt, line_spacing)` 動態估算換行高度並依序往下排——**若高度撐爆卡片，腳本會在存檔前直接拋出 `LayoutOverflowError` 提醒精簡文字或加大卡片**。
4. **留白空位預算（Whitespace Budget）**
   - 封面與單一焦點觀點頁：**留白 ≥ 40%–50%**；
   - 流程、Bento、圖表與表格頁：**留白 ≥ 25%–35%**（`validate_pptx.py` 會計算所有前景元件聯集留白率，`< 24%` 警告、`< 15%` 直接攔截失敗）。

---

## 5. 進階質感素材工藝（毛玻璃、毛邊羽化與高級編輯風表格）

1. **原生毛玻璃卡片（Frosted Glassmorphism）**
   - **四層組合**：後方單色柔和光暈（深底限定）＋ `135°` 對角半透明漸層（`<a:gradFill>` `ang="8100000"`）＋ `1pt` 半透明微光細框 ＋ 柔焦懸浮陰影。
   - **OOXML 順序鐵律**：`<p:spPr>` 子元素嚴格依序排列 `xfrm` → `prstGeom` → `gradFill/solidFill` → `ln` → `effectLst`。
2. **毛邊／羽化柔化技術（Feathered Soft-Edges）**
   - **高斯環境柔光球（`add_feathered_orb`）**：Gaussian × Hann 平滑衰減至邊緣 `alpha = 0`，跨渲染器零硬邊（限深色主題使用）。
   - **圖片邊緣漸隱遮罩（`add_feathered_edge_mask`）**：背景色 `alpha="100000" → "0"` 線性漸變蓋在模擬圖邊緣消掉硬切線；或使用 `<a:softEdge rad="190500"/>`。
3. **高級編輯風三線表格（Editorial Hairline Table）**
   - 移除 `tableStyleId` 與所有垂直格線；僅留表頭頂底線、極淡列分隔線與收尾底線；數據靠右、文字靠左，並將**主角欄**填上與圖表主角同色之 `7%–15%` 預混微光底色。

---

## 6. 六套情境預設工具箱（`config/themes.json` v0.3.0）

| Theme ID | 範本檔 | 配對公式與代表情境 |
| --- | --- | --- |
| `T01_Cold_Dark_Tech` | `templates/T01_冷冽深色科技風.pptx` | **Case B（深）**：午夜深墨藍 `#0B121C` × 煙燻毛玻璃 × 冰川鋼藍 `#7EB2DD`（可與 `T04` 深淺交替） |
| `T02_Morandi_Editorial` | `templates/T02_清新文青莫蘭迪風.pptx` | **Case A**：奶油燕麥與清透鼠尾草薄荷塊 `#DCE6E0` × 溫潤焦糖赤陶塊 `#D28560` ＋ 濃縮咖啡黑字 |
| `T03_Swiss_Academic` | `templates/T03_學術極簡純白風.pptx` | **Case D**：零補丁純白 × 學院深海藍錨點 `#163A5F`，將寶藍／朱砂橘冷暖對決留給實驗數據曲線 |
| `T04_Engineering_Slate` | `templates/T04_工程結構冷灰風.pptx` | **Case B（淺）**：冰霧灰白 `#EAEEF4` × 純白資訊卡 × 唯一午夜炭黑重點卡 `#0E1622`（與 `T01` 雙生） |
| `T05_Glassmorphic_Teal` | `templates/T05_深海毛玻璃風.pptx` | **Case C**：深邃墨松青 `#0D1E23` × 薄霧海青毛玻璃 `#88BFC0` × 發光奶油香檳白 `#EFE6CC` |
| `T06_Hardcore_Tech` | `templates/T06_硬核科技風.pptx` | **Case E**：SpaceX × NVIDIA 消光炭黑 `#0B0D10` × Bento Grid × 單一 10% 電光色 `#00D2FF` |

---

## 7. 執行、可重用元件匯入與驗收規範

- **標準畫布**：`13.333 × 7.5 in`（`33.87 × 19.05 cm`），左右邊距 `0.65 in`，上下安全區 `0.45–6.88 in`。
- **直接匯入幾何排版與特效函式（禁止手湊座標與底層 XML）**：
  - 幾何切分與防撞：從 `scripts/layout_engine.py` 匯入 `Rect`、`content_rect`、`VStack`、`estimate_text_height`。
  - 原生視覺元件：從 `scripts/generate_templates.py` 匯入 `add_frosted_glass_card`、`add_feathered_orb`、`add_feathered_edge_mask`、`add_editorial_table`、`add_rounded_rect`、`add_text`、`style_transparent_chart`。
- **途中按需呼叫專項技能**：需流程圖載入 [diagram-design/SKILL.md](../diagram-design/SKILL.md)；需科學數據圖載入 [data-visualization/SKILL.md](../data-visualization/SKILL.md)。
- **更新預設範本**：修改 `config/themes.json` 後執行 `.venv/bin/python scripts/generate_templates.py`（自動同步產出同名 `.pptx` 與 `.pdf`）。
- **同步產出 PDF 預覽檔（必做）**：任何產出的 `.pptx` 交付時，必須同步執行 `.venv/bin/python scripts/export_pdf.py <output.pptx>`（或在程式內 `from export_pdf import export_pptx_to_pdf`）另存同名 `.pdf`，方便使用者直接雙擊預覽。
- **強制自動化 QA**：交付前必跑 `.venv/bin/python scripts/validate_pptx.py <output.pptx>` 確認 **`[PASS]`**（包含零重疊、零文字撐爆、留白率達標與全檔 `a:ea`），並實際檢視視覺效果。
