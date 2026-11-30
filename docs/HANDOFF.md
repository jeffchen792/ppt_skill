# 工作現況、決策紀錄與交接（Handoff）

更新日期：2026-11-30  
目前階段：**Phase 2 風格挑選階段**（已完成專案結構精簡與 5 套獨立可編輯範本產出，等待使用者從 `templates/` 挑選欲保留的風格與微調色票）。

---

## 一、目前已完成

- 完成三份原始素材分析與溝通原則整理（詳見下表）。
- 拍板畫布（`13.333 × 7.5 in`）、字體（`Palatino Linotype` + `Helvetica` + `PingFang TC`）、圓角規範（`0.30 cm` 同頁固定半徑＋同心公式）與多風格方針。
- 精簡專案目錄：移除空資料夾與過時 HTML/SVG 中間預覽，將所有可挑簡報集中在 `templates/`，設定檔集中在 `config/themes.json`，生成腳本統一為 `scripts/generate_templates.py`。
- 建立兩份標準 Agent Skills（自動相容 Antigravity 與 Codex）：
  - `.agents/skills/ppt-visual-design/SKILL.md`：視覺規則、字體、圓角／同心公式、5 套模板總覽與生成 QA 流程。
  - `.agents/skills/ppt-content-storytelling/SKILL.md`：內容與敘事心法初版骨架（聽眾定位、結論型標題、故事線、科學量化原則），預留個人補充區供持續擴充。
- 透過 `.venv/`（`python-pptx 1.0.2`）產出 5 份獨立 5 頁原生可編輯 PPTX（含封面、目錄、流程、原生可編輯折線圖＋表格、專屬色卡），並保留 `templates/三種風格_簡報樣稿.pptx`。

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
3. 提醒：目前專案尚未推送至遠端 GitHub（`origin`: `https://github.com/jeffchen792/ppt_skill.git`），需由使用者於本機終端機以 `gh auth login` 或 PAT 完成推送。
