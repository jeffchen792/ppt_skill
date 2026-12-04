---
name: ppt-design
description: >-
  End-to-end PowerPoint (.pptx) design skill for creating or redesigning decks.
  Combines content storytelling triage, personal anti-AI-slop visual taste,
  T01-T06 multi-scenario theme selection, cross-skill color precedence, and
  programmatic build/QA commands.
---

# PPT Design Skill（簡報內容、品味與程式生成統一規範）

投影片是幫聽眾看懂故事的**視覺地圖**與講者**口說錨點**（No Slideuments），不是閱讀文件。

---

## 1. 內容刪減與保留鐵律（Keep vs. Cut）

- **結論型標題（Assertion）**：禁止純名詞（`Results`、`實驗結果分析`）；須直接說出判斷、取捨或有答案的提問（如 `6F-HBC 高潛勢達 ~230 mAh/g，但伴隨 31% Lz 膨脹`）。
- **極致去噪**：禁止裝飾性英文眉標、重複章節橫幅、頁尾口號、複述標題或圖表的副標；逐項自問「拿掉是否影響理解、讀圖或必要引用？」無用途即刪。僅留一致頁碼（封面省略）與長簡報按需章節頁。
- **真實因果、反 AI 腔**：禁用空話（`顯著提升`、`全面優化`、`賦能`、`多維度解析`、`展現卓越潛力`）與時間流水帳；依 **SCQA** 與 `預期 A → 瓶頸 B → 物理/工程成因 C → 取捨與解方 D` 推進，誠實交代假設與限制。
- **保留科學骨架**：絕不為「極簡」刪掉單位、RMSE/$R^2$、誤差定義（SD vs. SEM）、參考態或原始數據層。靠**口說錨點（每頁 ≤3–5 點）vs. Appendix／講稿側邊檔（`<deck>.notes.md`）**分流，絕不靠縮小字體塞字。
- **講稿相容提醒**：`python-pptx` 寫入 `slide.notes_slide` 在部分 macOS Keynote 環境有匯出卡頓風險，預設一律改用 `write_speaker_notes_md()` 輸出 `<deck>.notes.md`。
- **舊檔改版（Refactor）**：動手前必先盤點並完整保留原 `.pptx` 的 `ppt/media/*` 實驗／模擬圖片與既有曲線色碼，不可遺漏或隨意重塗。
- **跨頁同組鎖死**：同一比較組在全份簡報的所有圖表、表格與標註中固定**同色、同側**（例：`6F-HBC` 永遠藍＋左，`6Cl-HBC` 永遠橘＋右）。

---

## 2. 多情境主題總表（Cases A–E）與跨 Skill 優先序

整份簡報只鎖定**一個母色系家族**（嚴禁逐頁跨冷暖亂跳；僅允許表內註明之姊妹版交替）：

| Case | 報告情境 | 主題鎖定（允許姊妹版） | 配色與版面公式 |
| --- | --- | --- | --- |
| **A** | 敘事、面試、新創／概念提案 | `T02_Morandi_Editorial`（無） | 鼠尾草／燕麥色塊＋1 焦糖赤陶主卡＋濃縮咖啡墨線 |
| **B** | 系統工程、AI/SaaS、研發面試 | `T04_Engineering_Slate` ↔ `T01_Cold_Dark_Tech` | 冰霧灰＋白卡＋**唯一午夜炭黑主卡 `#0E1622`**，明暗呼吸 |
| **C** | 前沿科學願景、暗場主講 | `T05_Glassmorphic_Teal`（白圖尾段可搭 `T03`） | 深墨松青毛玻璃＋奶油香檳白 `#EFE6CC` 提亮 |
| **D** | 碩博口試、白底論文圖密集 | `T03_Swiss_Academic`（`T01` 僅封面／章節） | 純白退場＋深海藍錨點，對比讓給 Okabe-Ito 曲線 |
| **E** | 硬體晶片、GPU/HPC/CAE 發表 | `T06_Hardcore_Tech`（無） | 90% 消光炭黑 Bento＋單一 10% 電光色（絕不混用） |

### 跨 Skill 衝突消解（單一優先序）
1. **既有論文原圖色碼 > 簡報主題色**：不可重繪圖表或固定材料色碼優先；同頁及後續表格／標籤直接繼承，全檔同組同色同側鎖死。
2. **雙主角 > 單重點色**：雙機制對決（如 6F vs. 6Cl）兩者皆保留彩度（`data_palette[0]` + `[1]`），僅未修飾基準組退為中性灰虛線。
3. **白底實驗圖 ≥30% → 強制淺色主母版**：主體改用 `T03` / `T04`（`T01` 僅限封面／過場），避免黑底貼滿白補丁。
4. **框圖雙模式橋接**：獨立論文框圖用 `diagram-design`（白底粉彩塊 → SVG + Draw.io）；**嵌入簡報**優先用 PPTX 原生形狀＋`pptx_helpers.add_connector_arrow` 跟隨簡報母色系與 1–2 重點色，若必須放多類科研彩圖於深底則加同心 `white_figure_plate`。

---

## 3. 個人品味與可讀性基準

- **視覺標竿（直接對照 [`references/style_images/`](../../../references/style_images/)）**：
  - *Anthropic*（`T02`）：鼠尾草／赤陶清透色塊＋濃縮咖啡深墨細線。
  - *Pauline Stein*（`T01↔T04`）：冰霧淺底配唯一深炭黑主卡、明暗同系呼吸、38/62 非對稱與非等分 Bento。
  - *BLXR*（`T05`）：深墨松青毛玻璃＋香檳奶白 `#EFE6CC`。
- **字體與工藝簽名**：
  - 字體堆疊：`Palatino Linotype`（英標）／`Helvetica`（英內文）／`PingFang TC`（中文必寫 `<a:ea typeface="PingFang TC"/>`）／`Menlo`（規格與單位）。
  - 幾何與表格：物理圓角固定 **`0.30 cm`**（`R_outer = R_inner + P`）；**編輯風三線表**（無垂直線、主角欄淡微光）；分隔線 `≥ 1.0 pt`。
- **色彩與反罐頭紅線**：
  - **色塊填色 vs. 墨水分離**：柔和色只做色塊，文字一律用清晰墨色（不把粉彩壓髒寫小字）。
  - **嚴格禁用**：淺底彩色光暈球（光暈僅限 `T01`/`T05`/`T06` 深底）、盒中盒（俄羅斯娃娃框）、連續兩頁相同骨架（尤禁 3 卡片牆）、無語義紅綠燈三色。
  - **實底對比與圖幅**：依**實際下層底色**驗證 WCAG AA `≥ 4.5:1`（投影正文 `≥ 7:1`；特別留意 `T04` 深黑主卡須用淺字）；內嵌科學圖依最終 `--width-in` 設定字級。
  - **反過度裝箱（Anti Box-itis）與 SCQA 推進**：SCQA 衝突頁只拋衝突與核心提問（不提前劇透架構頁解方），優先採「左開放無框文字＋右單一焦點卡」；總結收尾頁優先採「精簡對照表＋大字限制錨點＋底部開放 Take-Home 豎線」，禁止將全頁三區皆裝進圓角卡片。

---

## 4. 極簡 3 步工作流與工具指令

### Step 1｜直讀素材 → 1 頁藍圖閘門
直接讀原始 PDF / CSV / 圖片 / 舊 PPTX（改版先盤點 `ppt/media/*`），產出精簡藍圖表：**母色系鎖定＋各頁結論標題＋口說錨點（≤3–5 點）＋互不連頁重複的視覺骨架＋Appendix 分流**。未定藍圖不寫 PPTX 程式碼。
> 僅當使用者要求 `T01–T06` 以外的全新品牌風格時，才可選做「3 風格 × 3 頁」快速微原型供挑選。

### Step 2｜程式生成（原生可編輯）
讀取 `config/themes.json`，組合下列模組（禁止手湊裸座標與底層 XML）：
- `scripts/layout_engine.py`：`Rect`、`content_rect`、`VStack`（流式防重疊與溢位攔截）。
- `scripts/pptx_helpers.py`：`add_surface_card`（自動綁定實底安全 `fg`/`fg_muted` 與 `0.30 cm` 圓角）、`add_text_in`（寫入 `a:ea`）、`add_rule_in`（`≥ 1.0 pt`）、`add_connector_arrow`（原生箭頭）、`add_xy_chart`（線性 X 軸散點／折線圖）、`write_speaker_notes_md`。
- `scripts/generate_templates.py`：`add_frosted_glass_card`、`add_feathered_orb`、`add_feathered_edge_mask`、`add_editorial_table`；更新 `themes.json` 後重跑它重建 `templates/`。
- 需獨立科學繪圖轉用 [`data-visualization`](../data-visualization/SKILL.md)；需獨立論文向量框圖轉用 [`diagram-design`](../diagram-design/SKILL.md)。

### Step 3｜程式閘門 ＋ 零歷史對抗視覺審查
```bash
.venv/bin/python scripts/validate_pptx.py <output.pptx>
.venv/bin/python scripts/export_pdf.py <output.pptx> --pngs <png_dir>
```
1. `validate_pptx.py` 必須 **`[PASS]`（0 errors）**，並檢視所有 warnings（細線、連頁骨架、圖片比例、實底對比）。
2. 派**全新零歷史 Subagent** 執行對抗式視覺審查：**只給使用者需求摘要＋`<png_dir>` 逐頁 PNG（不給程式碼與設計辯解）**，逐頁檢查可讀性、去噪、對比與美感；最多執行 **1 輪**針對性修正後重驗交付。
3. **強制 PNG 目視掃描孤字與斷層**：即使 `validate_pptx.py` 首輪 0 errors，Step 3 仍必看逐頁 PNG，修掉大標／條列的中文單字孤行（如尾字單獨落行）與封面／卡片過大空白斷層。
