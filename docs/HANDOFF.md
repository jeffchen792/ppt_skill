# 工作現況、決策紀錄與交接（Handoff）

更新日期：2026-12-01  
目前階段：**Phase 2 風格挑選階段**（已完成 6 套獨立可編輯範本 `T01–T06.pptx` 與 v0.3.0 美術指導選色系統重構，等待使用者從 `templates/` 挑選最終欲保留的風格）。

---

## 一、目前已完成

- 完成三份原始素材分析與溝通原則整理（詳見下表）。
- 拍板畫布（`13.333 × 7.5 in`）、字體（`Palatino Linotype` + `Helvetica` + `PingFang TC`）、圓角規範（`0.30 cm` 同頁固定半徑＋同心公式）與多風格方針。
- 精簡專案目錄：移除空資料夾與過時 HTML/SVG 中間預覽，將所有可挑簡報集中在 `templates/`，設定檔集中在 `config/themes.json`，生成腳本統一為 `scripts/generate_templates.py`。
- 建立 Hub-and-Spoke 模組化 Agent Skills（自動相容 Antigravity 與 Codex，統一引用 `config/themes.json` 共用設計系統）：
  - `.agents/skills/ppt-deck-builder/SKILL.md`（**總導演入口 Hub**）：以 4 關強制流水線（故事藍圖 → 內容×視覺配對與防連頁撞版檢查 → 專項圖元與生成 → 雙重 QA）及「內容節點 ↔ 視覺骨架 ↔ 主題」搭配矩陣，串接以下 4 個獨立專業 Skill。
  - `.agents/skills/ppt-visual-design/SKILL.md`：以「品味與去 AI 味原則優先」，並完整整合硬核色彩系統（OKLCH 感知均勻校準、60-30-10 與 80-15-5 面積律、Tinted Neutrals 與 Hue Shifting、Radix 12 階語意對位、和田三造／Nippon Colors／Tailwind v4 標竿分工）。
  - `.agents/skills/ppt-content-storytelling/SKILL.md`：已精煉重寫為口頭報告 7 條設計鐵律（No Slideuments、地圖／SCQA 敘事與 Wayfinding、Assertion-Evidence 標題、講者錨點減法、3 秒法則、空間鄰近圖表標註、跨頁同色同位＋漸進揭露、正文與 Appendix 分流）及去 AI 官腔對照。
  - `.agents/skills/diagram-design/`：已升級為頂刊科研框圖技能——收錄使用者指定標竿（`examples/ref_pipeline_4step_materials.jpg`、`ref_architecture_zoomin_dashed.jpg`）、`config/themes.json` 新增 `diagram_palettes.journal_pastel_blocks`（粉彩填底＋同色深邊框＋純黑字，6 種固定語意角色），並實作零依賴 `scripts/diagram_builder.py`（`phase_box` / `dashed_container` / `node` / `trapezoid` / `op_circle` / `ortho_arrow` / `zoom_callout` / `legend_box`），同步輸出 `.svg` 與 Draw.io 可編修 `.drawio`；範例 `demo_pipeline_4step` 與 `demo_zoomin_architecture` 已以 Chrome 實渲染目視檢查。
  - `.agents/skills/data-visualization/`：已整合 *Nature Methods* 推薦之 **Okabe-Ito**（區分淺底安全序、白底避開 `#F0E442` 黃、深底高亮度序）、**Paul Tol Muted**、以及連續熱圖／Contour 之 **Viridis / Cividis / Fabio Crameri（`Batlow`、`Vik`）** 感知均勻標準（禁用 `Rainbow` / `Jet`），並同步寫入 `config/themes.json`（v0.2.0）。
- 完成 Skill 架構漏洞補強：於 `ppt-visual-design` 加入反向門鎖（禁止繞過 `ppt-deck-builder` 直接做整份簡報）、新增 Gate 4 自動化檢查腳本 `scripts/validate_pptx.py`（已驗證 `T01–T06` 全數 `[PASS]` 且負向測試可攔截違規）、規範直接 `import` `scripts/generate_templates.py` 已驗證 OOXML 函式，並於 `ppt-deck-builder` 補齊「舊檔改版（Refactor Existing PPTX）」之 `ppt/media/*` 圖片抽離保護流程。
- **完成 v0.3.0 美術指導選色邏輯與 6 套範本全面翻新**：
  - 根除先前「三色紅綠燈、加黑變泥巴色、淺底髒光球、圖表與表格撞色、逐頁亂換主題」五大痛點；對齊 `references/style_images/` 標竿審美，將色票改為 **5 大情境配對公式**（Case A `T02` 鼠尾草×焦糖赤陶、Case B `T01 ↔ T04` 冰霧鋼鐵藍×午夜炭黑深淺雙生、Case C `T05` 深松青×奶油香檳微光、Case D `T03` 瑞士紙白退讓×圖表雙主角、Case E `T06` 消光炭黑×單一 10% 電光色）。
  - 全部 6 套範本重產完成，經多層底色 WCAG AA 實測全數 `≥ 4.5:1`、`validate_pptx.py` 全數 `[PASS]`（`errors=0, warnings=0`），並以 QuickLook 實渲染檢視封面、步驟頁、數據圖表頁與色票頁。
- **完成三層幾何防重疊與留白控管系統**：
  - 於 `config/themes.json` 新增 `layout_grid` 安全區／欄間距／卡片內距／留白率規格，並寫入 `ppt-visual-design` 與 `ppt-deck-builder`。
  - 新增 `scripts/layout_engine.py`（`Rect.split_h / split_v / inset`、`VStack` 自動流式堆疊、中英文雙寬度折行高度估算與 `LayoutOverflowError` 存檔前攔截）。
  - 升級 `scripts/validate_pptx.py` 加入兄弟文字框／表格／圖表重疊碰撞檢查、中英文撐爆文字框與父卡片檢查、以及全頁真實聯集留白率計算（首跑即實抓並修復 `T01–T05` 第 5 頁標題折行溢位，重產後 `T01–T06` 全數 `[PASS]`，最小留白率 `30.6%–41.2%`）。
- **新增 PPTX 同步轉存 PDF 機制（`scripts/export_pdf.py`）**：透過 macOS 原生 Keynote AppleScript（跨平台自動回退 LibreOffice `soffice`）在生成 `.pptx` 時同步匯出同名 `.pdf`（已整合至 `scripts/generate_templates.py`、`ppt-deck-builder` 與 `ppt-visual-design`），方便直接開啟預覽。
- 透過 `.venv/`（`python-pptx 1.0.2`）提供 6 份獨立 **6 頁**原生可編輯模板 PPTX 與同名 PDF（`templates/T01–T06.pptx` / `.pdf`）：涵蓋原生 OOXML 毛玻璃卡片、深底單色羽化柔光球、淺底乾淨建築色塊、透明原生可編輯圖表（與右側三線表主角欄 100% 同色）、同心白底板與第 5 頁「可複製視覺素材庫」。

---

## 二、決策紀錄

| 日期 | 狀態 | 事項 | 決定／依據 |
| --- | --- | --- | --- |
| 2026-11-30 | 已確認 | 畫布與圓角規則 | 標準 16:9（`13.333 × 7.5 in`）、同頁固定圓角 `0.30 cm`、同心公式 $R_{\text{外}} = R_{\text{內}} + P$。 |
| 2026-11-30 | 已確認 | 字體組合 | 英文標題 `Palatino Linotype`、英文內文 `Helvetica`、中文標題與內文 `PingFang TC`（已寫入 PPTX `a:ea`）。 |
| 2026-11-30 | 已確認 | 多模板交付方式 | 改為「一風格一份獨立 PPTX」放於 `templates/`，方便直接開啟挑選與套用。 |
| 2026-11-30 | 候選 | T01–T05 色票與樣稿 | 存於 `config/themes.json` 與 `templates/`，待使用者檢視後決定保留哪幾套及是否微調顏色。 |

---

## 三、原始素材盤點與 Phase 1 重點摘要（唯讀保留於 `references/source/`）

| 檔案 | 檢視範圍 | SHA-256（前 12 碼） | 核心觀察（供 Phase 3–7 參考） |
| --- | --- | --- | --- |
| `Scientific_Presentations_101_繁體中文對照.pdf` | 全 29 頁 | `0826de9652ee` | 溝通原則：結論型標題、正文 ≥ 18 pt、避開紅綠衝突、短段落、跨頁一致。 |
| `defense_ppt_final.pdf` | 全 63 頁 | `6b3d77d77cc0` | 優點：p.15 流程圖、p.16 資料表、p.39 比較表；痛點：白底圖貼在六角網格有補丁感、右下頁碼被圖表遮擋。 |
| `ppt_skill_template.pptx` | 全 8 頁 | `70b233d4c74f` | 畫布過大（20×11.25 in）、全 8 頁皆用 `slideLayout1` 硬編碼自由圖形，且深底直貼 8 張白底圖反差過大。 |
| `原始構想.txt` | 全文 | — | 提供 7 階段建置脈絡、12 種版型（L01–L12）與自動化願景（屬背景建議）。 |

---

## 四、下一步待辦

1. 使用者打開 `templates/` 內 6 份 PPTX 挑選最終要保留的主題與顏色微調項目。
2. 確認保留清單後，進入 **Phase 3–4**：把最終風格做成 PowerPoint 原生 Custom Layout 母片（`.potx`，涵蓋 L01–L12 版型）與完整 `Design_Tokens.json`。
3. 遠端 GitHub 儲存庫（`https://github.com/jeffchen792/ppt_skill`）已完成首次推送並設定 `origin/main` 追蹤，後續變更可直接 `git push`。
