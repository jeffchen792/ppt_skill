# 工作現況與交接

## 追加風格樣稿｜2026-11-30

- 依使用者新提供的兩張圖片與一張截圖，新增三種候選風格，各三頁：A 深藍科技、B 青綠柔霧、C 粉彩描邊。檔案：`palettes/style_studies/三種風格_簡報樣稿.pptx`。
- 參考圖片與兩張生成背景保存在 `references/visual/style_references_20261130/`；背景是位圖，文字與主要色塊為 PowerPoint 可編輯物件。
- 內容是研究情境示意，不代表已核實的研究結果；三種方向均待使用者挑選及調整。這批樣稿尚未整合到既有 `themes.json` 或版型系統。
- 使用 Artifact Tool 輸出 9 頁並逐頁檢視渲染；封裝與版面結構檢查通過。尚未在 PowerPoint 原生程式逐頁檢查。
- 待辦：收集使用者對 A/B/C 的意見，再決定是否發展為正式主題；既有 T05 與預覽生成器不同步的問題仍待修復。

更新：2026-11-30  
目前階段：Phase 1 已確認定案；**Phase 2（多風格色彩系統與實頁預覽）候選已產出**，等待使用者檢視預覽後確認配色或微調，再進入 Phase 3（12 欄設計規格與 Design Tokens）。

## 已完成

- （Phase 1 定案）確認畫布尺寸 **`13.333 × 7.5 in`（`33.87 × 19.05 cm`）**、字體組合（標題 `Palatino Linotype` + `Noto Sans TC`；內文 `Helvetica` + `Noto Sans TC`）、圓角規範（`0.30 cm` 同頁固定物理半徑與同心圓角公式）與多風格可切換方針。
- （Phase 2 產出）建立五套候選風格色票與 WCAG 對比驗算：
  - **T01 冷冽深色科技風**（使用者點名）
  - **T02 清新文青莫蘭迪風**（使用者點名）
  - **T03 學術極簡純白風**（白底論文圖表相容主力）
  - **T04 工程結構冷灰風**（CAE / 參數比較結構主力）
  - **T05 深海毛玻璃風**（依使用者上傳參考圖新增，已通過 WCAG AA 對比驗算）
- （Phase 2 檔案）輸出 `palettes/themes.json`、`palettes/PALETTE_SYSTEM.md`、`palettes/palette_preview.html` 與 4 張實頁樣例預覽圖至 `palettes/previews/`。
- （Phase 2 PPTX）使用 `python-pptx 1.0.2` 產出原生可編輯 PPTX 色卡與樣例（`palettes/Color_Swatches.pptx`，共 10 頁 = 5 套色卡 + 5 套版面範例），並已將中文字體明確寫入 `a:ea` 為 **`PingFang TC`**。生成腳本：`scripts/gen_color_pptx.py`。工具環境：`.venv/`（`python-pptx`）。

## 未完成

- 尚未獲得使用者對 T01–T04 實頁配色樣例的回饋與拍板（可針對特定色偏、飽和度或卡片對比微調）。
- 尚未進入 Phase 3（12 欄座標系統、字級階梯與 `Design_Tokens.json`）與 Phase 4（PowerPoint 原生 Custom Layouts L01–L12）。

## 下一步

1. 請使用者檢視四套實頁預覽（對話中的圖片或開啟 `palettes/palette_preview.html`），確認是否滿意 T01 冷冽深色科技風、T02 清新莫蘭迪文青風以及 T03/T04 淺色主力的調性，或需調整哪幾個顏色。
2. 配色確認後標記為「已確認」，進入 **Phase 3（Design Tokens 與 12 欄網格規格）**。

## 待決事項

- T01–T04 四套主題配色是否符合預期，或有無特定色系想增減／微調（例如是否還要補充「企業藍」或「純單色」）？
- `defense_ppt_final.pdf` 的藍膠囊章節標籤與六角底紋，是否確認完全淘汰改用新風格的極簡標籤？
