"""Generate Phase 2 SVG/HTML slide mockups from palettes/themes.json."""

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEMES_PATH = ROOT / "palettes" / "themes.json"
PREVIEWS_DIR = ROOT / "palettes" / "previews"
HTML_OUT = ROOT / "palettes" / "palette_preview.html"

# Standard 16:9 canvas: 33.87 x 19.05 cm mapped to 1280 x 720 px
W, H = 1280, 720
CM_TO_PX = W / 33.87
R_CARD = round(0.30 * CM_TO_PX, 2)   # 11.34 px (0.30 cm)
R_BADGE = round(0.18 * CM_TO_PX, 2)  # 6.80 px  (0.18 cm)
MX = 58  # ~0.6 in margin
MY = 38  # ~0.4 in margin

TITLE_FONT = "'Palatino Linotype', 'Palatino', 'Noto Sans TC', serif"
BODY_FONT = "'Helvetica', 'Helvetica Neue', 'Noto Sans TC', 'Arial', sans-serif"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def svg_header(bg: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">\n'
        f'  <rect width="{W}" height="{H}" fill="{bg}"/>\n'
    )


def svg_chrome(t: dict, section: str, title: str, subtitle: str, page_num: str) -> str:
    c = t["colors"]
    badge_w = max(124, len(section) * 10 + 36)
    return f"""  <rect x="{MX}" y="{MY}" width="{badge_w}" height="28" rx="{R_BADGE}" fill="{c['primary']}" fill-opacity="0.14" stroke="{c['primary']}" stroke-opacity="0.45" stroke-width="1.2"/>
  <text x="{MX + badge_w / 2}" y="{MY + 19}" text-anchor="middle" fill="{c['primary']}" font-family="{BODY_FONT}" font-size="13" font-weight="700" letter-spacing="0.8">{esc(section)}</text>
  <text x="{MX}" y="{MY + 70}" fill="{c['text_primary']}" font-family="{TITLE_FONT}" font-size="31" font-weight="700">{esc(title)}</text>
  <text x="{MX}" y="{MY + 102}" fill="{c['text_secondary']}" font-family="{BODY_FONT}" font-size="18">{esc(subtitle)}</text>
  <line x1="{MX}" y1="{MY + 120}" x2="{W - MX}" y2="{MY + 120}" stroke="{c['border']}" stroke-width="1.2"/>
  <text x="{MX}" y="{H - 22}" fill="{c['text_muted']}" font-family="{BODY_FONT}" font-size="12">{esc(t['name_zh'])} | 13.333 × 7.5 in | R = 0.30 cm</text>
  <text x="{W - MX}" y="{H - 22}" text-anchor="end" fill="{c['text_muted']}" font-family="{BODY_FONT}" font-size="13" font-weight="700">{esc(page_num)}</text>
"""


def build_t01_svg(t: dict) -> str:
    c = t["colors"]
    dp = t["data_palette"]
    parts = [
        svg_header(c["bg"]),
        svg_chrome(
            t,
            "METHODOLOGY",
            "Multiscale Workflow: DFT to Open-System GCMC",
            "以機器學習勢能場串接第一原理精度與奈米石墨烯儲鈉尺度模擬",
            "03 / 12",
        ),
    ]
    # 3 workflow cards on top row
    steps = [
        ("01 | DFT (VASP)", "6,112 筆訓練組態", "產生參考能量與原子受力", c["primary"]),
        ("02 | Deep Potential", "Se_e2_a | rcut = 8.0 Å", "學習 DFT 勢能面與短程排斥", c["secondary"]),
        ("03 | Hybrid GCMC / MD", "固定 μ, V, T 進行 1,000 迴圈", "同時捕捉鈉吸附與晶格膨脹", c["accent"]),
    ]
    card_w = 362
    gap = 29
    y_top = 186
    card_h = 184
    for idx, (head, line1, line2, bar_col) in enumerate(steps):
        x = MX + idx * (card_w + gap)
        parts.append(
            f'  <rect x="{x}" y="{y_top}" width="{card_w}" height="{card_h}" rx="{R_CARD}" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.5"/>\n'
            f'  <rect x="{x + 22}" y="{y_top + 22}" width="44" height="4" rx="2" fill="{bar_col}"/>\n'
            f'  <text x="{x + 22}" y="{y_top + 56}" fill="{c["text_primary"]}" font-family="{TITLE_FONT}" font-size="22" font-weight="700">{esc(head)}</text>\n'
            f'  <text x="{x + 22}" y="{y_top + 100}" fill="{bar_col}" font-family="{BODY_FONT}" font-size="17" font-weight="700">{esc(line1)}</text>\n'
            f'  <text x="{x + 22}" y="{y_top + 134}" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="16">{esc(line2)}</text>\n'
        )
        if idx < 2:
            ax = x + card_w + 5
            ay = y_top + card_h // 2
            parts.append(
                f'  <line x1="{ax}" y1="{ay}" x2="{ax + 18}" y2="{ay}" stroke="{c["text_muted"]}" stroke-width="2"/>\n'
                f'  <polygon points="{ax + 19},{ay} {ax + 12},{ay - 5} {ax + 12},{ay + 5}" fill="{c["text_muted"]}"/>\n'
            )

    # Bottom left: Key metric cards; Bottom right: Concentric white-figure plate demo
    y_bot = 398
    bot_h = 264
    parts.append(
        f'  <rect x="{MX}" y="{y_bot}" width="554" height="{bot_h}" rx="{R_CARD}" fill="{c["surface_elevated"]}" stroke="{c["border"]}" stroke-width="1.5"/>\n'
        f'  <text x="{MX + 24}" y="{y_bot + 40}" fill="{c["text_primary"]}" font-family="{TITLE_FONT}" font-size="22" font-weight="700">Validation Summary (Parity &amp; Runtime)</text>\n'
        f'  <text x="{MX + 24}" y="{y_bot + 102}" fill="{c["primary"]}" font-family="{BODY_FONT}" font-size="30" font-weight="700">2.84 meV/atom</text>\n'
        f'  <text x="{MX + 24}" y="{y_bot + 132}" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="15">Training Energy RMSE (R² = 1.00)</text>\n'
        f'  <text x="{MX + 292}" y="{y_bot + 102}" fill="{c["accent"]}" font-family="{BODY_FONT}" font-size="30" font-weight="700">0.115 eV/Å</text>\n'
        f'  <text x="{MX + 292}" y="{y_bot + 132}" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="15">Validation Force RMSE (R² = 0.984)</text>\n'
        f'  <text x="{MX + 24}" y="{y_bot + 206}" fill="{c["secondary"]}" font-family="{BODY_FONT}" font-size="15" font-weight="700">關鍵價值：在維持 DFT 近精度的同時，將計算尺度擴展至 1,920 原子系統。</text>\n'
    )

    # Concentric plate for white-bg figure: outer R=11.34 (0.30cm), pad=7, inner R=4.34
    px = MX + 580
    pw = 584
    pad = 7
    r_inner = round(R_CARD - pad, 2)
    parts.append(
        f'  <rect x="{px}" y="{y_bot}" width="{pw}" height="{bot_h}" rx="{R_CARD}" fill="{c["white_figure_plate"]}" stroke="{c["border"]}" stroke-width="1.5"/>\n'
        f'  <rect x="{px + pad}" y="{y_bot + pad}" width="{pw - 2*pad}" height="{bot_h - 2*pad}" rx="{r_inner}" fill="#FFFFFF" stroke="#D7E0EA" stroke-width="1"/>\n'
        f'  <text x="{px + 26}" y="{y_bot + 38}" fill="#162333" font-family="{BODY_FONT}" font-size="15" font-weight="700">Concentric White-Figure Plate (R_outer = R_inner + P)</text>\n'
        f'  <text x="{px + 26}" y="{y_bot + 60}" fill="#4A5C70" font-family="{BODY_FONT}" font-size="13">白底科學圖表放入深色版時，使用淺色同心圓角底板避免補丁感</text>\n'
        # Simple clean mock line chart inside plate
        f'  <line x1="{px + 54}" y1="{y_bot + 220}" x2="{px + pw - 36}" y2="{y_bot + 220}" stroke="#94A3B8" stroke-width="1.5"/>\n'
        f'  <line x1="{px + 54}" y1="{y_bot + 86}" x2="{px + 54}" y2="{y_bot + 220}" stroke="#94A3B8" stroke-width="1.5"/>\n'
        f'  <polyline fill="none" stroke="{dp[0]}" stroke-width="3" points="{px+62},{y_bot+212} {px+140},{y_bot+182} {px+230},{y_bot+154} {px+330},{y_bot+118} {px+430},{y_bot+102} {px+530},{y_bot+96}"/>\n'
        f'  <polyline fill="none" stroke="{dp[1]}" stroke-width="3" stroke-dasharray="6,4" points="{px+62},{y_bot+214} {px+140},{y_bot+172} {px+230},{y_bot+170} {px+330},{y_bot+168} {px+430},{y_bot+172} {px+530},{y_bot+166}"/>\n'
        f'  <text x="{px + 410}" y="{y_bot + 90}" fill="{dp[0]}" font-family="{BODY_FONT}" font-size="13" font-weight="700">6F-HBC (~230 mAh/g)</text>\n'
        f'  <text x="{px + 410}" y="{y_bot + 156}" fill="{dp[1]}" font-family="{BODY_FONT}" font-size="13" font-weight="700">6Cl-HBC (~110 mAh/g)</text>\n'
    )
    parts.append("</svg>\n")
    return "".join(parts)


def build_t02_svg(t: dict) -> str:
    c = t["colors"]
    parts = [
        svg_header(c["bg"]),
        svg_chrome(
            t,
            "MOTIVATION",
            "Halogen Edge Chemistry Governs Na Storage Paths",
            "以同骨架奈米石墨烯比較 F 與 Cl 邊緣修飾對儲鈉機制之差異",
            "04 / 12",
        ),
    ]
    # Left narrative card + right 3 comparison cards
    parts.append(
        f'  <rect x="{MX}" y="186" width="468" height="476" rx="{R_CARD}" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.4"/>\n'
        f'  <rect x="{MX + 26}" y="214" width="128" height="30" rx="{R_BADGE}" fill="{c["surface_tint"]}"/>\n'
        f'  <text x="{MX + 90}" y="234" text-anchor="middle" fill="{c["primary"]}" font-family="{BODY_FONT}" font-size="14" font-weight="700">核心研究問題</text>\n'
        f'  <text x="{MX + 26}" y="286" fill="{c["text_primary"]}" font-family="{TITLE_FONT}" font-size="25" font-weight="700">Why Edge Halogenation?</text>\n'
        f'  <text x="{MX + 26}" y="336" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="17">• 鈉離子難以熱力學穩定嵌入純石墨層間</text>\n'
        f'  <text x="{MX + 26}" y="376" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="17">• 固定碳骨架、僅替換邊緣鹵素以隔離變因</text>\n'
        f'  <text x="{MX + 26}" y="416" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="17">• 釐清「邊緣吸附 vs. 層間嵌入」貢獻比例</text>\n'
        f'  <rect x="{MX + 26}" y="478" width="416" height="154" rx="{round(R_CARD - 2, 2)}" fill="{c["surface_tint"]}"/>\n'
        f'  <text x="{MX + 46}" y="516" fill="{c["accent"]}" font-family="{BODY_FONT}" font-size="15" font-weight="700">TAKE-HOME MESSAGE</text>\n'
        f'  <text x="{MX + 46}" y="552" fill="{c["text_primary"]}" font-family="{BODY_FONT}" font-size="17" font-weight="700">高容量不等於純層間嵌入：</text>\n'
        f'  <text x="{MX + 46}" y="582" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="16">6F-HBC 隨 Lz 漸進膨脹；6Cl-HBC 則發生</text>\n'
        f'  <text x="{MX + 46}" y="608" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="16">堆積重排並以邊緣吸附為主。</text>\n'
    )

    items = [
        ("Pure HBC", "基準無鹵素碳骨架", "建立平面芳香環與基準層間距對照組", c["secondary"]),
        ("6F-HBC", "氟化邊緣 | μ = -0.18 達 ~230 mAh/g", "高化學勢下容納更多 Na，伴隨 31% Lz 垂直膨脹", c["primary"]),
        ("6Cl-HBC", "氯化邊緣 | 約 75 mAh/g 結構重排", "低化學勢優先儲鈉，高載量時層間收縮趨於平台", c["accent"]),
    ]
    rx = MX + 498
    rw = 666
    rh = 144
    for i, (ttl, sub, desc, col) in enumerate(items):
        y = 186 + i * (rh + 22)
        parts.append(
            f'  <rect x="{rx}" y="{y}" width="{rw}" height="{rh}" rx="{R_CARD}" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.4"/>\n'
            f'  <rect x="{rx}" y="{y}" width="8" height="{rh}" rx="4" fill="{col}"/>\n'
            f'  <text x="{rx + 30}" y="{y + 44}" fill="{c["text_primary"]}" font-family="{TITLE_FONT}" font-size="24" font-weight="700">{esc(ttl)}</text>\n'
            f'  <text x="{rx + 30}" y="{y + 78}" fill="{col}" font-family="{BODY_FONT}" font-size="16" font-weight="700">{esc(sub)}</text>\n'
            f'  <text x="{rx + 30}" y="{y + 112}" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="16">{esc(desc)}</text>\n'
        )
    parts.append("</svg>\n")
    return "".join(parts)


def build_t03_svg(t: dict) -> str:
    c = t["colors"]
    dp = t["data_palette"]
    parts = [
        svg_header(c["bg"]),
        svg_chrome(
            t,
            "RESULTS",
            "6F-HBC and 6Cl-HBC Follow Divergent High-Loading Paths",
            "白底科學圖表直接融入版面，消除補丁感並保留清晰座標軸與數據比較",
            "08 / 12",
        ),
    ]
    # Left plot area + Right table/insight card
    parts.append(
        f'  <rect x="{MX}" y="186" width="600" height="476" rx="{R_CARD}" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.2"/>\n'
        f'  <text x="{MX + 24}" y="222" fill="{c["text_primary"]}" font-family="{TITLE_FONT}" font-size="21" font-weight="700">Capacity vs. GCMC Loop (μ = -0.18 eV)</text>\n'
        f'  <rect x="{MX + 24}" y="242" width="552" height="340" rx="{round(R_CARD - 3, 2)}" fill="#FFFFFF" stroke="{c["border"]}" stroke-width="1"/>\n'
        f'  <line x1="{MX + 74}" y1="544" x2="{MX + 550}" y2="544" stroke="{c["text_secondary"]}" stroke-width="1.5"/>\n'
        f'  <line x1="{MX + 74}" y1="274" x2="{MX + 74}" y2="544" stroke="{c["text_secondary"]}" stroke-width="1.5"/>\n'
        f'  <polyline fill="none" stroke="{dp[0]}" stroke-width="3.5" points="{MX+74},544 {MX+140},470 {MX+220},425 {MX+310},370 {MX+400},320 {MX+540},302"/>\n'
        f'  <polyline fill="none" stroke="{dp[1]}" stroke-width="3.5" points="{MX+74},544 {MX+125},430 {MX+195},422 {MX+310},426 {MX+430},424 {MX+540},420"/>\n'
        f'  <text x="{MX + 370}" y="294" fill="{dp[0]}" font-family="{BODY_FONT}" font-size="14" font-weight="700">6F-HBC (~230 mAh/g)</text>\n'
        f'  <text x="{MX + 370}" y="406" fill="{dp[1]}" font-family="{BODY_FONT}" font-size="14" font-weight="700">6Cl-HBC (~110 mAh/g)</text>\n'
        f'  <text x="{MX + 312}" y="572" text-anchor="middle" fill="{c["text_muted"]}" font-family="{BODY_FONT}" font-size="13">GCMC Loop (0 – 1,000)</text>\n'
        f'  <text x="{MX + 24}" y="622" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="15">圖說：於 μ = -0.18 eV 下，6F-HBC 呈現階梯漸增，6Cl-HBC 則快速進入平台。</text>\n'
    )

    rx = MX + 628
    rw = 536
    parts.append(
        f'  <rect x="{rx}" y="186" width="{rw}" height="476" rx="{R_CARD}" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.2"/>\n'
        f'  <text x="{rx + 26}" y="226" fill="{c["text_primary"]}" font-family="{TITLE_FONT}" font-size="22" font-weight="700">Quantitative Comparison</text>\n'
    )
    rows = [
        ("指標", "6F-HBC", "6Cl-HBC", True),
        ("高潛勢容量", "~230 mAh/g", "~110 mAh/g", False),
        ("主體響應", "Lz 漸進膨脹", "堆積重排收縮", False),
        ("層間嵌入占比", "~14–15%", "~9–10%", False),
        ("結構可逆性", "移除後近似復原", "XY 擴張殘留", False),
    ]
    for r_idx, (col1, col2, col3, is_head) in enumerate(rows):
        ry = 252 + r_idx * 56
        bg_row = c["primary"] if is_head else (c["surface_tint"] if r_idx % 2 == 1 else "#FFFFFF")
        txt_col = "#FFFFFF" if is_head else c["text_primary"]
        parts.append(
            f'  <rect x="{rx + 22}" y="{ry}" width="{rw - 44}" height="48" rx="{R_BADGE}" fill="{bg_row}"/>\n'
            f'  <text x="{rx + 38}" y="{ry + 30}" fill="{txt_col}" font-family="{BODY_FONT}" font-size="15" font-weight="700">{esc(col1)}</text>\n'
            f'  <text x="{rx + 206}" y="{ry + 30}" fill="{txt_col}" font-family="{BODY_FONT}" font-size="15">{esc(col2)}</text>\n'
            f'  <text x="{rx + 366}" y="{ry + 30}" fill="{txt_col}" font-family="{BODY_FONT}" font-size="15">{esc(col3)}</text>\n'
        )
    parts.append(
        f'  <rect x="{rx + 22}" y="546" width="{rw - 44}" height="92" rx="{R_BADGE}" fill="{c["surface_tint"]}" stroke="{c["accent"]}" stroke-width="1.5"/>\n'
        f'  <text x="{rx + 40}" y="582" fill="{c["accent"]}" font-family="{BODY_FONT}" font-size="14" font-weight="700">KEY CONCLUSION</text>\n'
        f'  <text x="{rx + 40}" y="614" fill="{c["text_primary"]}" font-family="{BODY_FONT}" font-size="16">邊緣吸附主導兩者儲鈉行為，但膨脹路徑截然不同。</text>\n'
    )
    parts.append("</svg>\n")
    return "".join(parts)


def build_t04_svg(t: dict) -> str:
    c = t["colors"]
    parts = [
        svg_header(c["bg"]),
        svg_chrome(
            t,
            "ENGINEERING FIT",
            "Translating Atomistic Modeling into CAE & Fan R&D",
            "以物理假設檢核與大量數據自動化能力，直接支援機構與熱流工程判讀",
            "06 / 08",
        ),
    ]
    cols = [
        (
            "可帶入的工程核心經驗",
            c["primary"],
            [
                ("物理模型與邊界條件判讀", "明確區分模型適用域與外推風險（短程排斥補強實證）"),
                ("異常數據追因與驗證", "從結構重排與能量曲線異常反推真實物理機制"),
                ("Python 批次處理與 HPC/CLI", "自動化整併數千筆模擬資料並建立標準化繪圖流程"),
            ],
        ),
        (
            "到職後對齊高效風機研發項目",
            c["secondary"],
            [
                ("熱流場與 CAE 數值模擬", "快速銜接指定流固耦合軟體與邊界驗證流程"),
                ("機構設計限制與測試對齊", "將量測數據與公差／結構疲勞限制納入迭代決策"),
                ("跨團隊溝通與設計系統思維", "以結構化簡報精準呈現模型假設、限制與測試結論"),
            ],
        ),
    ]
    cw = 568
    for idx, (head, accent_col, bullets) in enumerate(cols):
        cx = MX + idx * (cw + 28)
        parts.append(
            f'  <rect x="{cx}" y="186" width="{cw}" height="476" rx="{R_CARD}" fill="{c["surface"]}" stroke="{c["border"]}" stroke-width="1.5"/>\n'
            f'  <rect x="{cx + 22}" y="208" width="{cw - 44}" height="48" rx="{R_BADGE}" fill="{c["surface_tint"]}"/>\n'
            f'  <text x="{cx + 40}" y="239" fill="{accent_col}" font-family="{TITLE_FONT}" font-size="21" font-weight="700">{esc(head)}</text>\n'
        )
        for b_idx, (b_ttl, b_desc) in enumerate(bullets):
            by = 286 + b_idx * 120
            parts.append(
                f'  <rect x="{cx + 22}" y="{by}" width="{cw - 44}" height="100" rx="{R_BADGE}" fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="1"/>\n'
                f'  <circle cx="{cx + 42}" cy="{by + 32}" r="5" fill="{accent_col}"/>\n'
                f'  <text x="{cx + 58}" y="{by + 38}" fill="{c["text_primary"]}" font-family="{BODY_FONT}" font-size="18" font-weight="700">{esc(b_ttl)}</text>\n'
                f'  <text x="{cx + 58}" y="{by + 72}" fill="{c["text_secondary"]}" font-family="{BODY_FONT}" font-size="15">{esc(b_desc)}</text>\n'
            )
    parts.append("</svg>\n")
    return "".join(parts)


def build_html(themes: dict, svgs: dict) -> str:
    cards_html = []
    for key, t in themes.items():
        c = t["colors"]
        swatches = "".join(
            f'<div class="swatch"><span style="background:{val}"></span><code>{role}<br>{val}</code></div>'
            for role, val in [
                ("bg", c["bg"]),
                ("surface", c["surface"]),
                ("text", c["text_primary"]),
                ("primary", c["primary"]),
                ("secondary", c["secondary"]),
                ("accent", c["accent"]),
            ]
        )
        data_sw = "".join(
            f'<span class="dot" style="background:{d}" title="{d}"></span>' for d in t["data_palette"]
        )
        cards_html.append(
            f"""<section class="theme-block" id="{key}">
  <div class="theme-head">
    <div>
      <h2>{esc(t['name_zh'])} <small>{esc(t['name_en'])}</small></h2>
      <p class="meta">適用頁面：{esc('、'.join(t['recommended_pages']))}</p>
    </div>
    <div class="data-dots">數據色序列：{data_sw}</div>
  </div>
  <div class="swatches">{swatches}</div>
  <div class="slide-frame">{svgs[key]}</div>
</section>"""
        )

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<title>Phase 2｜多風格色彩系統與實頁樣例預覽</title>
<style>
  body {{ font-family: 'Helvetica', 'Noto Sans TC', sans-serif; margin: 0; padding: 32px; background: #EAECEF; color: #1F2933; }}
  header {{ max-width: 1280px; margin: 0 auto 28px; background: #fff; padding: 24px 28px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }}
  header h1 {{ font-family: 'Palatino Linotype', 'Noto Sans TC', serif; margin: 0 0 8px; font-size: 28px; }}
  header p {{ margin: 4px 0; color: #52606D; font-size: 15px; }}
  nav {{ margin-top: 14px; display: flex; gap: 10px; flex-wrap: wrap; }}
  nav a {{ text-decoration: none; padding: 6px 14px; border-radius: 999px; background: #F1F4F6; color: #1F2933; font-size: 14px; font-weight: 600; }}
  .theme-block {{ max-width: 1280px; margin: 0 auto 36px; background: #fff; padding: 24px 28px; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }}
  .theme-head {{ display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; }}
  .theme-head h2 {{ font-family: 'Palatino Linotype', 'Noto Sans TC', serif; margin: 0; font-size: 22px; }}
  .theme-head small {{ color: #616E7C; font-weight: 400; font-size: 15px; }}
  .meta {{ margin: 4px 0 0; font-size: 14px; color: #52606D; }}
  .swatches {{ display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 18px; }}
  .swatch {{ display: flex; align-items: center; gap: 8px; background: #F8FAFC; padding: 6px 10px; border-radius: 8px; border: 1px solid #E2E8F0; }}
  .swatch span {{ width: 24px; height: 24px; border-radius: 6px; border: 1px solid rgba(0,0,0,0.12); display: inline-block; }}
  .swatch code {{ font-size: 12px; line-height: 1.25; }}
  .data-dots {{ display: flex; align-items: center; gap: 6px; font-size: 13px; color: #52606D; }}
  .dot {{ width: 16px; height: 16px; border-radius: 50%; display: inline-block; border: 1px solid rgba(0,0,0,0.12); }}
  .slide-frame svg {{ width: 100%; height: auto; border-radius: 10px; box-shadow: 0 6px 20px rgba(0,0,0,0.12); display: block; }}
</style>
</head>
<body>
<header>
  <h1>Phase 2｜多風格色彩系統與實頁預覽（候選）</h1>
  <p>規格：16:9（13.333 × 7.5 in / 33.87 × 19.05 cm）｜標題：Palatino Linotype + Noto Sans TC｜內文：Helvetica + Noto Sans TC｜卡片圓角：0.30 cm（同心公式 R_外 = R_內 + P）</p>
  <nav>
    <a href="#T01_Cold_Dark_Tech">T01 冷冽深色科技風</a>
    <a href="#T02_Morandi_Editorial">T02 清新文青莫蘭迪風</a>
    <a href="#T03_Swiss_Academic">T03 學術極簡純白風</a>
    <a href="#T04_Engineering_Slate">T04 工程結構冷灰風</a>
  </nav>
</header>
{"".join(cards_html)}
</body>
</html>
"""


def main() -> None:
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    themes = data["themes"]
    builders = {
        "T01_Cold_Dark_Tech": (build_t01_svg, "T01_cold_dark_tech.svg"),
        "T02_Morandi_Editorial": (build_t02_svg, "T02_morandi_editorial.svg"),
        "T03_Swiss_Academic": (build_t03_svg, "T03_swiss_academic.svg"),
        "T04_Engineering_Slate": (build_t04_svg, "T04_engineering_slate.svg"),
    }
    svgs = {}
    for key, (fn, fname) in builders.items():
        svg_str = fn(themes[key])
        svgs[key] = svg_str
        (PREVIEWS_DIR / fname).write_text(svg_str, encoding="utf-8")
    HTML_OUT.write_text(build_html(themes, svgs), encoding="utf-8")
    print("Generated SVGs and HTML preview successfully.")


if __name__ == "__main__":
    main()
