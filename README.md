# 個人簡報設計系統｜Presentation Design System (`ppt_skill`)

這是一個讓 **AI（Antigravity / Codex 等）快速理解「好看的 PPT 怎麼做、模板長怎樣、內容怎麼寫才有重點與靈魂」** 的可攜式 Agent Skill 與模板專案。

## 核心產出：Hub-and-Spoke 模組化 AI Skills（`.agents/skills/`）

專案採用 **共用設計系統（`config/themes.json`）＋ 總導演編排（Hub）＋ 獨立專業 Skills（Spokes）**。PPT 和框圖的共用設計判斷集中在[共用視覺規範](docs/VISUAL_FOUNDATIONS.md)。

- ★ **[`.agents/skills/ppt-deck-builder/SKILL.md`](.agents/skills/ppt-deck-builder/SKILL.md)**（**總導演入口**）
  - 做整份簡報時從這裡啟動：以 4 關流水線與「內容 × 視覺搭配矩陣」強制串接敘事、視覺、圖表與流程圖，防止連頁撞版型與內容視覺脫節。
1. **[`.agents/skills/ppt-content-storytelling/SKILL.md`](.agents/skills/ppt-content-storytelling/SKILL.md)**（口頭報告內容與敘事技能）
   - 定義地圖／SCQA 敘事、結論型標題、講者錨點減法、3 秒法則、漸進揭露與正文／附錄分流。
2. **[`.agents/skills/ppt-visual-design/SKILL.md`](.agents/skills/ppt-visual-design/SKILL.md)**（簡報視覺品味、色彩系統與質感工藝技能）
   - 定義去 AI 味原則、OKLCH／Radix 12 階／60-30-10 色彩原理、SpaceX × NVIDIA 硬核美學、原生毛玻璃／毛邊／三線表格工藝與 T01–T06 模板。
3. **[`.agents/skills/diagram-design/SKILL.md`](.agents/skills/diagram-design/SKILL.md)**（流程圖與架構圖技能｜可獨立呼叫）
   - 提供兩張視覺標竿、[設計規範](.agents/skills/diagram-design/references/design-standard.md)與[操作說明](.agents/skills/diagram-design/references/builder.md)。零依賴 Python 引擎可重建分艙管線與局部放大架構，同步輸出 SVG 和可編修的 Draw.io。
4. **[`.agents/skills/data-visualization/SKILL.md`](.agents/skills/data-visualization/SKILL.md)**（科學繪圖與數據配色技能｜可獨立呼叫）
   - 區分「論文嚴謹模式」與「簡報溝通模式」，內建 Okabe-Ito、Paul Tol、Viridis/Crameri 連續色圖、直接標註與跨頁色碼鎖定規則。

## 專案目錄導覽

```text
Presentation_Design_System/
├── README.md                                  # 本說明檔（專案入口）
├── AGENTS.md                                  # 給 AI Agent 看的專案協作守則
├── requirements.txt                           # Python 套件清單（python-pptx）
├── .agents/skills/                            # ★ 核心：Hub-and-Spoke 模組化 AI Skills
│   ├── ppt-deck-builder/SKILL.md              #    [總控入口] 4 關流水線與內容×視覺搭配矩陣
│   ├── ppt-content-storytelling/SKILL.md      #    口頭報告敘事、結論標題與講者錨點減法
│   ├── ppt-visual-design/SKILL.md             #    去 AI 味視覺、OKLCH 色彩、毛玻璃/毛邊/表格工藝
│   ├── diagram-design/                        #    流程圖與研究方法架構圖技能（可獨立使用）
│   │   ├── SKILL.md
│   │   ├── examples/                          #    頂刊參考標竿 ref_*.jpg ＋ 範例圖 demo_*.svg / .drawio
│   │   └── scripts/diagram_builder.py         #    向量框圖引擎（分艙/虛線放大/正交箭頭/運算符/圖例）
│   └── data-visualization/                    #    科學繪圖與 Okabe-Ito/Crameri 配色技能（可獨立使用）
│       ├── SKILL.md
│       ├── examples/
│       └── scripts/
├── templates/                                 # ★ 供挑選與套用的獨立風格簡報 PPTX
│   ├── T01_冷冽深色科技風.pptx
│   ├── T02_清新文青莫蘭迪風.pptx
│   ├── T03_學術極簡純白風.pptx
│   ├── T04_工程結構冷灰風.pptx
│   ├── T05_深海毛玻璃風.pptx
│   ├── T06_硬核科技風.pptx
│   └── 三種風格_簡報樣稿.pptx
├── config/
│   └── themes.json                            # 唯一設定檔（v0.3.0）：6 套情境色票、色塊/文字分工與深淺配對
├── scripts/
│   ├── layout_engine.py                       # 幾何排版引擎（Rect 切分、VStack 流式防重疊、留白率與中英字高估算）
│   ├── export_pdf.py                          # PPTX 同步轉存 PDF 工具（macOS Keynote / LibreOffice 自動偵測）
│   ├── generate_templates.py                  # 讀取 config/themes.json 一鍵產出 T01–T06 PPTX 與同名 PDF
│   └── validate_pptx.py                       # Gate 4 自動化 QA（邊界/重疊碰撞/文字撐爆卡片/留白率/CJK a:ea/AI 腔）
├── docs/
│   ├── DESIGN_SPEC.md                         # 設計規格手冊與階段路線
│   └── HANDOFF.md                             # 目前進度、已拍板決策與交接紀錄
└── references/                                # 唯讀參考素材區（原始 PDF/PPTX 與風格圖）
```

## 快速操作

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/generate_templates.py
.venv/bin/python scripts/validate_pptx.py templates/T0*.pptx
```
