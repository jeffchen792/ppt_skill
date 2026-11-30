# 個人簡報設計系統｜Presentation Design System (`ppt_skill`)

這是一個讓 **AI（Antigravity / Codex 等）快速理解「好看的 PPT 怎麼做、模板長怎樣、內容怎麼寫才有重點與靈魂」** 的可攜式 Agent Skill 與模板專案。

## 核心產出：模組化 AI Skills（`.agents/skills/`）

專案採用 **共用設計系統（`config/themes.json`）＋獨立模組化 Skills** 架構。開啟專案時，支援 Agent Skills 的工具會自動發現以下技能，並依任務單獨載入或組合使用：

1. **[`.agents/skills/ppt-visual-design/SKILL.md`](.agents/skills/ppt-visual-design/SKILL.md)**（簡報視覺與模板技能）
   - 定義畫布（16:9 `13.333 × 7.5 in`）、字體（`Palatino Linotype` / `Helvetica` / `PingFang TC`）、物理圓角與同心圓角公式、色覺友善圖表、深底白圖底板與 5 套模板用途。
2. **[`.agents/skills/ppt-content-storytelling/SKILL.md`](.agents/skills/ppt-content-storytelling/SKILL.md)**（簡報內容與敘事技能）
   - 定義結論型標題（Assertion Title）、單頁單論點、科學／工程量化與異常追因原則、口試與面試故事線骨架（可持續補充個人內容心法）。
3. **[`.agents/skills/diagram-design/SKILL.md`](.agents/skills/diagram-design/SKILL.md)**（流程圖與架構圖技能｜**已預留架構**）
   - 共用 `config/themes.json` 色票／字體／圓角，獨立管理流程動線、節點層級、連接線與繪圖工具規範（含 `examples/` 與 `scripts/` 預留資料夾）。
4. **[`.agents/skills/data-visualization/SKILL.md`](.agents/skills/data-visualization/SKILL.md)**（數據圖表與科學繪圖技能｜**已預留架構**）
   - 共用色覺友善色票與字體，嚴格區分「學術論文／嚴謹科學模式」與「簡報溝通模式」，獨立管理座標軸、刻度、圖例與匯出規範（含 `examples/` 與 `scripts/` 預留資料夾）。

## 專案目錄導覽

```text
Presentation_Design_System/
├── README.md                                  # 本說明檔（專案入口）
├── AGENTS.md                                  # 給 AI Agent 看的專案協作守則
├── requirements.txt                           # Python 套件清單（python-pptx）
├── .agents/skills/                            # ★ 核心：共用設計系統＋模組化 AI Skills
│   ├── ppt-visual-design/SKILL.md             #    簡報視覺規則、模板清單與生成驗證流程
│   ├── ppt-content-storytelling/SKILL.md      #    簡報內容架構、結論型標題與敘事心法
│   ├── diagram-design/                        #    [預留] 流程圖與研究方法架構圖技能
│   │   ├── SKILL.md
│   │   ├── examples/
│   │   └── scripts/
│   └── data-visualization/                    #    [預留] 數據圖表與科學繪圖技能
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
│   └── themes.json                            # 唯一設定檔：畫布、字體、圓角與 5 套色票
├── scripts/
│   └── generate_templates.py                  # 讀取 config/themes.json 一鍵產出 T01–T05 PPTX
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
```
