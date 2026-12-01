---
name: ppt-deck-builder
description: >-
  Primary Hub-and-Spoke orchestrator for creating or redesigning complete PowerPoint
  (.pptx) presentations end-to-end. Use this skill FIRST whenever asked to build a
  presentation deck: it enforces a 4-gate pipeline coordinating content storytelling,
  case-driven color direction, layout pairing, diagram/chart specialist skills,
  and final QA.
---

# PPT Deck Builder（總導演編排 Skill｜Hub-and-Spoke）

當任務是**製作或改版整份簡報**時，以本 Skill 為唯一總入口，依序串接 4 個獨立專業 Skill，確保「內容有靈魂」、「選色有想法」與「視覺去 AI 味」嚴密對齊（若只需單獨畫圖或流程圖，直接呼叫 `data-visualization` 或 `diagram-design` 即可）。

---

## 1. 模式分流（新建 vs. 舊檔改版）

- **新建模式（From Scratch）**：直接進入下方 Gate 1 → Gate 4。
- **改版模式（Refactor Existing PPTX）**：進入 Gate 1 前**必須先執行素材保護**：解包提取舊檔所有內嵌圖片（`ppt/media/*`）與每頁文字／表格清單，確認所有模擬截圖與實驗照片一張不漏地對應到新藍圖，並記錄既有實驗圖內已固定的曲線顏色以便全檔繼承。

---

## 2. 四關強制流水線（Strict Stage Gates）

| 關卡 | 載入 Skill / 檔案 | 必須產出與過關條件（Gate） |
| --- | --- | --- |
| **Gate 1｜故事與錨點藍圖** | [ppt-content-storytelling](../ppt-content-storytelling/SKILL.md) | 鎖定聽眾、時間、Take-Home Message，產出「逐頁藍圖表」（結論標題＋講者錨點＋正文／Appendix 分流）。**未過 Gate 1 禁止寫任何 PPTX 程式碼。** |
| **Gate 2｜全檔定調 × 版型配對** | 本頁下方「Case 選色表」＋「骨架矩陣」 | ① **先鎖定整份簡報唯一的「母色系家族」**（嚴禁逐頁跨冷暖色系亂跳；若需深淺交替呼吸，僅限同家族雙生配對如 `T01 ↔ T04`）；② 為每頁指定視覺骨架，確認**連續兩頁不重複骨架**；③ **同比較組全份鎖定同色同側**。 |
| **Gate 3｜專項圖元與生成** | 載入 [ppt-visual-design](../ppt-visual-design/SKILL.md) ＋ [config/themes.json](../../../config/themes.json)；匯入 `scripts/layout_engine.py`（`Rect` / `VStack` 防重疊切分）、`scripts/generate_templates.py` 內建元件函式與 `scripts/export_pdf.py`。途中需流程圖轉入 [diagram-design](../diagram-design/SKILL.md)，需數據圖轉入 [data-visualization](../data-visualization/SKILL.md) | 產出原生可編輯 `.pptx` 並**同步匯出同名 `.pdf`** 方便快速開啟檢視（以網格與 `VStack` 數學切分保證零碰撞與安全留白；嚴守色塊／墨水色分家、圖表與表格同色、寫入 `a:ea="PingFang TC"` 與 `0.30 cm` 物理圓角）。 |
| **Gate 4｜自動化＋視覺 QA** | 執行 `.venv/bin/python scripts/validate_pptx.py <output.pptx>` ＋ `.venv/bin/python scripts/export_pdf.py <output.pptx>` ＋ 視覺檢視 | 腳本必須回傳 **`[PASS]`**（驗證 16:9、零溢位、**零文字/圖表重疊、零文字撐爆父卡片、留白率達標**、全檔 `a:ea`、無禁用官腔與空洞名詞標題），並確認同名 `.pdf` 已產出且通過 3 秒掃描測試才交付。 |

---

## 3. 第一步選色：依報告情境鎖定「整份簡報母色系」（Deck-Level Case Selector）

**整份簡報只選一個靈魂色系**，先看外部硬約束（白底論文圖佔比、學校／目標企業代表色、場地明暗），再對號入座：

| 報告情境（Case） | 美術選色想法（為什麼這樣配好看） | 主題鎖定（含允許的深淺呼吸配對） |
| --- | --- | --- |
| **Case A｜敘事故事、個人面試、新創／設計提案** | **冷暖色塊互襯**：清透鼠尾草綠／奶油燕麥鋪底，配溫潤焦糖赤陶主角塊，文字全用濃縮咖啡深黑，溫暖有品味且不髒濁 | 整份鎖定 `T02_Morandi_Editorial` |
| **Case B｜系統工程、AI／SaaS 架構、研發面試拆解** | **同色系極限明暗對撞**：以冰霧鋼鐵藍為靈魂；淺底頁並排「純白卡 × 唯一午夜炭黑重點卡」，不湊紅綠燈卻極具張力 | `T01_Cold_Dark_Tech`（深）↔ `T04_Engineering_Slate`（淺）可同檔交替呼吸 |
| **Case C｜前沿科學願景、能源材料、暗場主題演講** | **自然暗調微光**：深邃墨松青底＋薄霧青毛玻璃，以「發光奶油香檳白」提亮取代俗氣土豪黃 | 主軸 `T05_Glassmorphic_Teal`（若後段有密集白底論文圖可切 `T03`） |
| **Case D｜碩博口試、研討會、高佔比白底期刊圖** | **版面退讓法**：純白紙感＋單一學院深海藍錨點，把最鮮明的冷暖撞色 100% 留給圖表裡的兩條實驗曲線 | 主體鎖定 `T03_Swiss_Academic`（僅封面／過場可配 `T01`） |
| **Case E｜硬體晶片、GPU／HPC／CAE 極限效能發表** | **消光控場＋10% 單一電光點睛**：90% 消光深炭黑灰階＋唯一電光色（科技青／運算綠／航太橘擇一，絕不混用） | 整份鎖定 `T06_Hardcore_Tech` |

> **若有特定學校／企業識別色或既有圖片固定色**：以該色相替換主強調色（透過 OKLCH 校準明度，不直接貼刺眼純原色），詳見 `ppt-visual-design` 第 2 節。

---

## 4. 第二步排版：單頁敘事 × 視覺骨架矩陣（Slide-Level Layout Matrix）

母色系鎖定後，依每頁「要講什麼」切換版面骨架與明暗呼吸（**連續兩頁禁止同一骨架**）：

| 單頁敘事角色 | 最佳視覺骨架（反 AI 等分卡片牆） | 明暗與用色重點 | 聯動專項 Skill |
| --- | --- | --- | --- |
| **開場封面／核心願景** | 50%+ 高留白編輯封面（`44–48 pt` 大標題） | 深色系可加極淡單色環境微光；淺色系用乾淨色塊與細線 | `ppt-visual-design` |
| **段落地圖導航（Wayfinding）** | 極簡進度過場頁（只高亮當前站點，其餘淡灰） | 可用同家族深色雙生頁做章節呼吸切換 | `ppt-visual-design` |
| **研究動機／SCQA 衝突** | 左大標題留白＋右極簡細線條列，或冷暖重點卡對照 | 只用 1 塊 `hero_block` 點出核心痛點，其餘退回中性底 | `ppt-content-storytelling` |
| **單一重大突破／核心數字** | **大字焦點無框頁**（`64–92 pt` 唯一數字＋細線要點，80-15-5） | 全頁僅唯一大數字帶主色，零多餘外框 | `ppt-visual-design` |
| **方法流程／踩坑追因** | **非對稱 38/62**（左因果結論＋右步驟疊卡）或單向管線圖 | **禁止三步塗三種彩虹色**！只高亮關鍵突破步，其餘同調退後 | `diagram-design` |
| **多組規格／實驗參數總覽** | **非等分 Bento Grid**（大小不一圓角格）或 **編輯風三線表** | 僅主角格套用 `hero_block`（如炭黑卡／赤陶卡／微光框） | `ppt-visual-design` |
| **科學曲線／熱圖證據** | **無縫直敘圖表頁**（主角上色、基準降灰、直接標註） | **圖表主角線必與右側表格高亮欄同色**；白底外部圖放深底必加同心板 | `data-visualization` |
| **總結對比／限制與未來** | 精簡編輯風比較表（主角欄微光）＋1 句 Take-Home 粗豎線 | 呼應開場母色系收尾；細部參數移至 **Appendix** | `ppt-content-storytelling` |

---

## 5. 標準中間產物：逐頁藍圖格式（Gate 1 + Gate 2 輸出）

寫程式產 PPTX 前先列此表（注意「主題」欄維持**同一母色系或允許之深淺雙生對**，絕不四頁換四種無關色票）：

```markdown
母色系鎖定：Case B（冰霧鋼鐵藍家族：深色封面/過場 T01 ↔ 淺底內容 T04）｜主角固定色：6F-HBC = 鋼鐵藍、6Cl-HBC = 暖琥珀橘

| 頁 | 敘事角色 | 結論型標題（Assertion） | 講者錨點（≤3點） | 視覺骨架（不可連頁重複） | 色票（同家族） | 專項 Skill |
|---|---|---|---|---|---|---|
| 01 | 封面 | ... | ... | 高留白深色控光封面 | T01 (深) | visual |
| 02 | SCQA突破 | 邊緣氟化使高潛勢容量倍增... | ~230 vs ~110... | 大數字焦點無框頁 | T04 (淺) | visual |
| 03 | 方法追因 | 補入短程排斥消除非物理重疊 | 1,200 frames... | 非對稱38/62（唯一炭黑重點卡） | T04 (淺) | diagram |
| 04 | 核心證據 | 6F 漸進增容；6Cl 提早停滯 | 曲線轉折與復原率 | 無縫折線圖＋同調三線表 | T04 (淺) | data-viz |
```
