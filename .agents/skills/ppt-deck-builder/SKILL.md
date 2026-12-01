---
name: ppt-deck-builder
description: >-
  Primary Hub-and-Spoke orchestrator for creating or redesigning complete PowerPoint
  (.pptx) presentations end-to-end. Use this skill FIRST whenever asked to build a
  presentation deck: it enforces a 4-gate pipeline coordinating content storytelling,
  content-to-visual layout pairing, diagram/chart specialist skills, visual craft,
  and final QA.
---

# PPT Deck Builder（總導演編排 Skill｜Hub-and-Spoke）

當任務是**製作或改版整份簡報**時，以本 Skill 為唯一總入口，依序串接 4 個獨立專業 Skill，確保「內容有靈魂」與「視覺去 AI 味」嚴密對齊（若只需單獨畫圖或流程圖，直接呼叫 `data-visualization` 或 `diagram-design` 即可）。

---

## 1. 模式分流（新建 vs. 舊檔改版）

- **新建模式（From Scratch）**：直接進入下方 Gate 1 → Gate 4。
- **改版模式（Refactor Existing PPTX）**：若使用者提供既有的 `.pptx` 要美化或重排，進入 Gate 1 前**必須先執行素材保護**：解包提取舊檔所有內嵌圖片（`ppt/media/*`）與每頁文字／表格清單，確認所有模擬截圖與實驗照片一張不漏地對應到新藍圖，再重新組裝。

---

## 2. 四關強制流水線（Strict Stage Gates）

| 關卡 | 載入 Skill / 檔案 | 必須產出與過關條件（Gate） |
| --- | --- | --- |
| **Gate 1｜故事與錨點藍圖** | [ppt-content-storytelling](../ppt-content-storytelling/SKILL.md) | 鎖定聽眾、時間、Take-Home Message，產出「逐頁藍圖表」（結論標題＋講者錨點＋正文／Appendix 分流）。**未過 Gate 1 禁止寫任何 PPTX 程式碼。** |
| **Gate 2｜內容 × 視覺配對** | 本頁下方「搭配矩陣」 | 為每頁指定**視覺骨架**與**主題色系**；檢核：① **連續兩頁不重複骨架**；② **同比較組全份鎖定同色同側**；③ 標記需動用圖表或流程圖的頁面。 |
| **Gate 3｜專項圖元與生成** | 載入 [ppt-visual-design](../ppt-visual-design/SKILL.md) ＋ [config/themes.json](../../../config/themes.json)；直接 `import` `scripts/generate_templates.py` 內建特效函式（毛玻璃／毛邊／三線表）。途中需流程圖轉入 [diagram-design](../diagram-design/SKILL.md)，需數據圖轉入 [data-visualization](../data-visualization/SKILL.md) | 產出原生可編輯 `.pptx`（形狀、表格、圖表皆可編輯；寫入 `a:ea="PingFang TC"`；嚴守 `0.30 cm` 物理圓角與同心白底板）。 |
| **Gate 4｜自動化＋視覺 QA** | 執行 `.venv/bin/python scripts/validate_pptx.py <output.pptx>` ＋ 視覺檢視 | 腳本必須回傳 **`[PASS]`**（確認 16:9、零溢位、無頁碼遮擋、全檔 `a:ea`、無禁用官腔與空洞名詞標題），並通過 3 秒掃描測試才交付。 |

---

## 3. 內容 × 視覺搭配矩陣（Content-to-Visual Matrix）

用這張表把 Gate 1 的敘事節點直接映射到最適合的版面與風格，避免「內容歸內容、視覺亂套板」：

| 內容敘事節點 | 最佳視覺骨架（反 AI 卡片牆） | 建議主題（`config/themes.json`） | 聯動專項 Skill |
| --- | --- | --- | --- |
| **開場封面／核心願景** | 50%+ 高留白編輯封面（44–46 pt 大標題＋極微環境柔光） | `T01` / `T05` / `T06`（科技）或 `T02`（人文敘事） | `ppt-visual-design` |
| **段落地圖導航（Wayfinding）** | 極簡進度過場頁（只高亮當前站點，其餘淡灰） | 沿用該段落主色系 | `ppt-visual-design` |
| **研究動機／SCQA 衝突** | 左大標題留白＋右極簡細線條列，或溫潤對比卡 | `T02`（莫蘭迪敘事）或 `T03`（學術純白） | `ppt-content-storytelling` |
| **單一重大突破／核心數字** | **大字焦點無框頁**（`64–86 pt` 唯一數字＋細線要點，80-15-5） | `T01` / `T06`（暗底高張力）或 `T02`（淺底克制） | `ppt-visual-design` |
| **方法流程／踩坑追因** | **非對稱 38/62**（左開放因果＋右毛玻璃步驟卡）或單向管線圖 | `T01` / `T05`（毛玻璃）或 `T04`（工程冷灰） | `diagram-design` |
| **多組規格／實驗參數總覽** | **非等分 Bento Grid**（大小不一圓角格）或 **編輯風三線表** | `T06`（Bento Grid）或 `T04` / `T03`（三線表） | `ppt-visual-design` |
| **科學曲線／熱圖證據** | **白底無縫圖表頁**，或深底套**同心白底板**（主角上色、基準降灰、直接標註） | `T03`（首選白底論文圖）或 `T01`/`T05`/`T06`＋同心板 | `data-visualization` |
| **總結對比／限制與未來** | 精簡編輯風比較表（主角欄微光）＋1 句 Take-Home 粗豎線 | 呼應開場主題收尾；細部參數移至 **Appendix** | `ppt-content-storytelling` |

---

## 4. 標準中間產物：逐頁藍圖格式（Gate 1 + Gate 2 輸出）

寫程式產 PPTX 前，先列出此表（簡報超過 5 頁時建議先給使用者過目或內部自檢）：

```markdown
| 頁 | 敘事角色 | 結論型標題（Assertion） | 講者錨點（≤3點） | 視覺骨架（不可連頁重複） | 主題 | 專項 Skill |
|---|---|---|---|---|---|---|
| 01 | 封面 | ... | ... | 高留白封面 | T05 | visual |
| 02 | SCQA衝突 | ... | ... | 大數字焦點無框頁 | T02 | visual |
| 03 | 方法追因 | ... | ... | 非對稱38/62毛玻璃 | T01 | diagram |
| 04 | 核心證據 | ... | ... | 無縫折線圖＋三線表 | T03 | data-viz |
```
