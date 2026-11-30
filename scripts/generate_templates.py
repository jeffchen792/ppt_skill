"""
Generate 5 standalone, native-editable PowerPoint templates (one file per style)
strictly following .agents/skills/ppt-visual-design and ppt-content-storytelling:

  1. Cover (Editorial whitespace, asymmetric typography, zero clunky boxes)
  2. Big Focal Statement (Single visual focal point + hairline list, zero boxes)
  3. Asymmetric 38/62 Workflow (Open left narrative + stacked 0.30 cm cards on right)
  4. Data Hero & Minimalist Table (Assertion title, native editable chart with
     muted gray baseline vs. highlighted hero series, concentric plate on dark themes)
  5. 80/15/5 Color Proportion & Typography Specimen

Source of truth: config/themes.json -> Output: templates/T01..T05.pptx
"""

import json
from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Cm, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
THEMES_PATH = ROOT / "config" / "themes.json"
OUT_DIR = ROOT / "templates"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MX = Inches(0.65)
MY = Inches(0.45)
CONTENT_W = Inches(12.033)
R_CARD_CM = 0.30
R_INNER_CM = 0.15
PAD_CONCENTRIC = Cm(0.15)

FILE_NAMES = {
    "T01_Cold_Dark_Tech": "T01_冷冽深色科技風.pptx",
    "T02_Morandi_Editorial": "T02_清新文青莫蘭迪風.pptx",
    "T03_Swiss_Academic": "T03_學術極簡純白風.pptx",
    "T04_Engineering_Slate": "T04_工程結構冷灰風.pptx",
    "T05_Glassmorphic_Teal": "T05_深海毛玻璃風.pptx",
}


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def is_dark_hex(h: str) -> bool:
    h = h.lstrip("#")
    return (int(h[0:2], 16) + int(h[2:4], 16) + int(h[4:6], 16)) < 384


def calc_round_adj(width_emu: int, height_emu: int, radius_cm: float) -> float:
    """Compute PowerPoint roundRect adj so physical corner radius equals radius_cm."""
    min_cm = min(width_emu, height_emu) / 360000.0
    if min_cm <= 0:
        return 0.04
    return max(0.0, min(0.5, radius_cm / min_cm))


def add_rounded_rect(slide, left, top, width, height, fill_hex, border_hex=None,
                     border_width=Pt(0.75), radius_cm=R_CARD_CM):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = hex_to_rgb(fill_hex)
    if border_hex:
        shape.line.color.rgb = hex_to_rgb(border_hex)
        shape.line.width = border_width
    else:
        shape.line.fill.background()
    shape.adjustments[0] = calc_round_adj(width, height, radius_cm)
    return shape


def add_rule(slide, left, top, width, color_hex: str, thickness=Pt(0.9)):
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, thickness)
    rule.fill.solid()
    rule.fill.fore_color.rgb = hex_to_rgb(color_hex)
    rule.line.fill.background()
    return rule


def add_vbar(slide, left, top, height, color_hex: str, width=Pt(3.0)):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    bar.fill.solid()
    bar.fill.fore_color.rgb = hex_to_rgb(color_hex)
    bar.line.fill.background()
    return bar


def set_ea_font(paragraph, ea_font: str = "PingFang TC"):
    rPr = paragraph.font._element
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = parse_xml(
            f'<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{ea_font}"/>'
        )
        rPr.append(ea)
    else:
        ea.set("typeface", ea_font)


def add_text(slide, left, top, width, height, text, font_name="Helvetica",
             font_size=18, color_hex="#000000", bold=False, alignment=PP_ALIGN.LEFT,
             line_spacing=1.22, ea_font="PingFang TC"):
    tx = slide.shapes.add_textbox(left, top, width, height)
    tf = tx.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = font_name
        p.font.size = Pt(font_size)
        p.font.color.rgb = hex_to_rgb(color_hex)
        p.font.bold = bold
        p.alignment = alignment
        p.line_spacing = line_spacing
        set_ea_font(p, ea_font)
    return tx


def set_slide_bg(slide, bg_hex: str):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(bg_hex)


def add_footer(slide, t: dict, page_num: str):
    c = t["colors"]
    add_text(slide, MX, Inches(7.05), Inches(6.5), Inches(0.28),
             f"{t['name_zh']}  ·  {t['name_en']}",
             "Helvetica", 10.5, c["text_muted"])
    add_text(slide, Inches(11.6), Inches(7.05), Inches(1.08), Inches(0.28),
             page_num, "Helvetica", 11, c["text_muted"], True, PP_ALIGN.RIGHT)


def add_editorial_header(slide, t: dict, eyebrow: str, assertion_title: str, page_num: str):
    """Minimalist editorial header: plain uppercase eyebrow (no pill box) + assertion title."""
    c = t["colors"]
    set_slide_bg(slide, c["bg"])
    add_text(slide, MX, MY, Inches(6.0), Inches(0.28),
             eyebrow, "Helvetica", 11, c["primary"], True)
    add_text(slide, MX, MY + Inches(0.32), CONTENT_W, Inches(0.88),
             assertion_title, "Palatino Linotype", 26, c["text_primary"], True, line_spacing=1.15)
    add_rule(slide, MX, MY + Inches(1.26), CONTENT_W, c["border"], Pt(0.8))
    add_footer(slide, t, page_num)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 1: Editorial High-Whitespace Cover (50%+ open space, no heavy box)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_1_cover(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])

    # Subtle top-left accent mark (5% accent rule)
    add_rule(slide, MX, Inches(1.20), Inches(0.75), c["accent"], Pt(3.0))
    add_text(slide, MX, Inches(1.42), Inches(8.0), Inches(0.32),
             f"PRESENTATION  /  {t['name_en'].upper()}",
             "Helvetica", 11.5, c["primary"], True)

    # Large serif title with strong typographic contrast
    add_text(slide, MX, Inches(1.92), Inches(10.6), Inches(1.75),
             "Halogenated Nanographene\nAnode Mechanisms in Na-Ion Storage",
             "Palatino Linotype", 40, c["text_primary"], True, line_spacing=1.12)

    add_text(slide, MX, Inches(3.88), Inches(9.5), Inches(0.70),
             "以機器學習勢能場與巨正則蒙地卡羅模擬，解析邊緣鹵素修飾如何主導儲鈉路徑",
             "Helvetica", 18, c["text_secondary"], line_spacing=1.3)

    # Clean bottom hairline metadata (no bulky container box)
    add_rule(slide, MX, Inches(5.85), CONTENT_W, c["border"], Pt(0.9))
    add_text(slide, MX, Inches(6.04), Inches(5.6), Inches(0.78),
             "報告人  陳俊甫（Jeff Chen）\n國立臺灣大學 應用力學研究所  ·  中央研究院",
             "Helvetica", 13.5, c["text_secondary"], line_spacing=1.35)
    add_text(slide, Inches(8.6), Inches(6.04), Inches(4.08), Inches(0.78),
             f"2026 / 11 / 30\n風格主題：{t['name_zh']}",
             "Helvetica", 13.5, c["text_muted"], False, PP_ALIGN.RIGHT, line_spacing=1.35)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 2: Single Focal Point / Big Statement (ZERO boxes — pure hierarchy)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_2_focal_statement(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_editorial_header(
        slide, t,
        "01  KEY FINDING",
        "邊緣氟化使高潛勢儲鈉容量達 6Cl-HBC 的兩倍以上，但代價是顯著層間膨脹",
        "02 / 05",
    )

    # Left (38%): Single heroic numeric focal point — ZERO boxes
    add_text(slide, MX, Inches(2.25), Inches(4.5), Inches(0.32),
             "PEAK CAPACITY AT μ = -0.18 eV", "Helvetica", 11.5, c["text_muted"], True)
    add_text(slide, MX, Inches(2.62), Inches(4.5), Inches(1.25),
             "~230", "Palatino Linotype", 72, c["accent"], True, line_spacing=1.0)
    add_text(slide, MX, Inches(3.92), Inches(4.4), Inches(0.40),
             "mAh g⁻¹（6F-HBC）vs. ~110 mAh g⁻¹（6Cl-HBC）",
             "Helvetica", 16, c["text_primary"], True)
    add_text(slide, MX, Inches(4.52), Inches(4.2), Inches(1.20),
             "單一焦點頁示範：保留大片留白，不畫任何方框，讓聽眾 3 秒內先抓到全場最重要數字。",
             "Helvetica", 14.5, c["text_secondary"], line_spacing=1.35)

    # Right (56%): 3 hairline-separated editorial insights — ZERO boxes
    rx = Inches(5.65)
    rw = Inches(7.03)
    points = [
        ("01", "容量增加不等於純層間嵌入",
         "兩種材料皆以邊緣吸附為主導；6F-HBC 層間嵌入占比約 14–15%，6Cl-HBC 僅 9–10%。"),
        ("02", "主體結構響應走向截然不同",
         "6F-HBC 隨鈉載量沿 Lz 漸進膨脹至 +31%；6Cl-HBC 於 ~75 mAh g⁻¹ 觸發橫向重排並收縮。"),
        ("03", "脫鈉後的可逆性決定長期循環潛力",
         "移除鈉離子後 6F-HBC 幾乎復原（+1.8%），6Cl-HBC 則殘留 +13.3% XY 平面擴張。"),
    ]
    for idx, (num, head, body) in enumerate(points):
        y = Inches(2.22) + idx * Inches(1.52)
        if idx > 0:
            add_rule(slide, rx, y - Inches(0.20), rw, c["border"], Pt(0.75))
        add_text(slide, rx, y, Inches(0.55), Inches(0.42),
                 num, "Palatino Linotype", 20, c["primary"], True)
        add_text(slide, rx + Inches(0.62), y, rw - Inches(0.62), Inches(0.42),
                 head, "Palatino Linotype", 20, c["text_primary"], True)
        add_text(slide, rx + Inches(0.62), y + Inches(0.46), rw - Inches(0.62), Inches(0.75),
                 body, "Helvetica", 15, c["text_secondary"], line_spacing=1.32)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 3: Asymmetric 38/62 Narrative + Stacked Cards (No 3-col wall, no box-in-box)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_3_asymmetric_workflow(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])
    add_footer(slide, t, "03 / 05")

    # Left open editorial zone (38%, ZERO box)
    add_text(slide, MX, MY + Inches(0.25), Inches(4.5), Inches(0.30),
             "02  METHODOLOGY & FAILURE FIX", "Helvetica", 11.5, c["primary"], True)
    add_text(slide, MX, MY + Inches(0.68), Inches(4.55), Inches(1.85),
             "補入短程排斥組態，\n讓 MLIP 在高載量下\n保持 DFT 等級精度",
             "Palatino Linotype", 30, c["text_primary"], True, line_spacing=1.18)

    # Causal real-researcher narrative at bottom-left with thin vertical accent line
    add_vbar(slide, MX, Inches(4.78), Inches(1.58), c["accent"], Pt(3.0))
    add_text(slide, MX + Inches(0.22), Inches(4.75), Inches(4.30), Inches(0.30),
             "WHY WE ITERATED THE MODEL", "Helvetica", 11, c["accent"], True)
    add_text(slide, MX + Inches(0.22), Inches(5.08), Inches(4.30), Inches(1.30),
             "初始勢能場於高鈉載量時出現 Na–Na 非物理重疊。\n加入 1,200 筆近距離排斥組態後消除異常，驗證集 Force RMSE 達 0.115 eV/Å（R² = 0.984）。",
             "Helvetica", 14.5, c["text_secondary"], line_spacing=1.35)

    # Right stacked 0.30 cm cards (60%, clean elevation, ZERO nested pill boxes)
    rx = Inches(5.65)
    rw = Inches(7.03)
    ch = Inches(1.78)
    gap = Inches(0.26)
    surf2 = c.get("surface_elevated", c.get("surface_tint", c["surface"]))

    steps = [
        ("01  DFT REFERENCE  ·  VASP", "建構 6,112 筆涵蓋膨脹與短程排斥的訓練集",
         "涵蓋晶格縮放（0.9–1.1）、層間滑移旋轉、隨機近距插鈉與高載量 GCMC 回饋標註。", c["primary"], c["surface"]),
        ("02  MACHINE-LEARNED POTENTIAL  ·  DeepMD", "以 Se_e2_a 描述子學習 DFT 勢能與原子力",
         "截斷半徑 8.0 Å、訓練 300 萬步；能量誤差 3.77 meV/atom，兼顧精度與千原子尺度。", c["secondary"], surf2),
        ("03  OPEN-SYSTEM SAMPLING  ·  Hybrid GCMC / NPT", "1,000 迴圈交替插鈉與晶格弛豫",
         "固定化學勢 μ 與 300 K，直接觀測儲鈉容量、結合能演化與主體晶格各向異性形變。", c["accent"], c["surface"]),
    ]
    for idx, (tag, head, desc, bar_col, fill_hex) in enumerate(steps):
        y = MY + Inches(0.25) + idx * (ch + gap)
        add_rounded_rect(slide, rx, y, rw, ch, fill_hex, border_hex=c["border"],
                         border_width=Pt(0.8), radius_cm=R_CARD_CM)
        add_vbar(slide, rx + Inches(0.26), y + Inches(0.28), Inches(0.26), bar_col, Pt(3.0))
        add_text(slide, rx + Inches(0.42), y + Inches(0.26), rw - Inches(0.7), Inches(0.28),
                 tag, "Helvetica", 11, bar_col, True)
        add_text(slide, rx + Inches(0.26), y + Inches(0.62), rw - Inches(0.52), Inches(0.42),
                 head, "Palatino Linotype", 19, c["text_primary"], True)
        add_text(slide, rx + Inches(0.26), y + Inches(1.08), rw - Inches(0.52), Inches(0.58),
                 desc, "Helvetica", 14, c["text_secondary"], line_spacing=1.28)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 4: Data Hero (Muted Baseline vs Highlighted Hero + Concentric Plate)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_4_data_hero(prs, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_editorial_header(
        slide, t,
        "03  QUANTITATIVE RESULTS",
        "6F-HBC 隨迴圈漸進增容至 ~230 mAh g⁻¹；6Cl-HBC 於 200 步即趨於平台",
        "04 / 05",
    )

    lx, ly, lw, lh = MX, Inches(1.98), Inches(7.35), Inches(4.78)
    if dark:
        # Concentric white-figure plate: R_outer = 0.30 cm, P = 0.15 cm, R_inner = 0.15 cm
        plate_hex = c.get("white_figure_plate", "#F4F7FA")
        add_rounded_rect(slide, lx, ly, lw, lh, plate_hex, border_hex=c["border"],
                         border_width=Pt(0.9), radius_cm=R_CARD_CM)
        add_rounded_rect(slide, lx + PAD_CONCENTRIC, ly + PAD_CONCENTRIC,
                         lw - 2 * PAD_CONCENTRIC, lh - 2 * PAD_CONCENTRIC,
                         "#FFFFFF", border_hex="#D7E0EA", border_width=Pt(0.6),
                         radius_cm=R_INNER_CM)
        chart_txt = "#162333"
        chart_sub = "#4A5C70"
        hero_col = "#1D4A75"
        comp_col = "#C2612A"
        base_col = "#9AA5B1"
    else:
        # Light themes: seamless borderless plot directly on slide canvas (no extra card box!)
        chart_txt = c["text_primary"]
        chart_sub = c["text_secondary"]
        hero_col = dp[0]
        comp_col = dp[1]
        base_col = "#A0ABB5"

    chart_data = CategoryChartData()
    chart_data.categories = ["0", "200", "400", "600", "800", "1000"]
    chart_data.add_series("6F-HBC（主角，μ = -0.18 eV）", (0, 88, 148, 212, 224, 232))
    chart_data.add_series("6Cl-HBC（對照，μ = -0.18 eV）", (0, 108, 114, 110, 113, 112))
    chart_data.add_series("Baseline（無鹵素參考線）", (0, 26, 30, 31, 30, 32))

    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE,
        lx + Inches(0.18), ly + Inches(0.36), lw - Inches(0.36), lh - Inches(0.84),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = "Helvetica"
    chart.legend.font.size = Pt(11.5)
    chart.legend.font.color.rgb = hex_to_rgb(chart_txt)

    # Apply "Hero colored, baseline muted gray" principle
    series_styles = [
        (hero_col, Pt(3.25), None),
        (comp_col, Pt(2.25), None),
        (base_col, Pt(1.5), MSO_LINE_DASH_STYLE.DASH),
    ]
    for s_idx, series in enumerate(chart.plots[0].series):
        col, width, dash = series_styles[s_idx]
        series.format.line.color.rgb = hex_to_rgb(col)
        series.format.line.width = width
        if dash is not None:
            series.format.line.dash_style = dash

    for axis in (chart.category_axis, chart.value_axis):
        axis.tick_labels.font.name = "Helvetica"
        axis.tick_labels.font.size = Pt(10.5)
        axis.tick_labels.font.color.rgb = hex_to_rgb(chart_sub)

    add_text(slide, lx + Inches(0.22), ly + Inches(0.12), lw - Inches(0.44), Inches(0.28),
             "Capacity vs. GCMC Loop（雙擊圖表可編輯數值；基準線降為中性灰）",
             "Helvetica", 12, chart_sub, True)
    caption = (
        "圖說：深底以同心圓角底板包覆白底圖（R_外 = 0.30 cm，P = 0.15 cm）。"
        if dark else
        "圖說：淺底直接無縫融入圖表，消除傳統論文截圖的方塊補丁感。"
    )
    add_text(slide, lx + Inches(0.22), ly + lh - Inches(0.38), lw - Inches(0.44), Inches(0.30),
             caption, "Helvetica", 11, chart_sub)

    # Right (35%): Clean minimalist comparison table + left-bar takeaway (NO outer card box)
    rx = Inches(8.42)
    rw = Inches(4.26)
    add_text(slide, rx, ly + Inches(0.06), rw, Inches(0.34),
             "Quantitative Summary", "Palatino Linotype", 20, c["text_primary"], True)

    rows = [
        ("指標", "6F-HBC", "6Cl-HBC"),
        ("峰值容量", "~230 mAh/g", "~110 mAh/g"),
        ("體積膨脹", "+31% (Lz)", "橫向重排收縮"),
        ("層間占比", "~14–15%", "~9–10%"),
        ("脫鈉復原", "近似復原", "殘留擴張"),
    ]
    tbl_shape = slide.shapes.add_table(len(rows), 3, rx, ly + Inches(0.56), rw, Inches(2.65))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.26)
    tbl.columns[1].width = Inches(1.50)
    tbl.columns[2].width = Inches(1.50)
    alt_bg = c.get("surface_elevated", c.get("surface_tint", c["surface"]))

    for r_i, r_vals in enumerate(rows):
        for c_i, val in enumerate(r_vals):
            cell = tbl.cell(r_i, c_i)
            cell.fill.solid()
            if r_i == 0:
                cell.fill.fore_color.rgb = hex_to_rgb(c["primary"])
                fg = "#0D1520" if dark else "#FFFFFF"
            else:
                cell.fill.fore_color.rgb = hex_to_rgb(alt_bg if r_i % 2 == 1 else c["bg"])
                fg = c["text_primary"]
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Helvetica"
            p.font.size = Pt(12.5)
            p.font.bold = (r_i == 0 or c_i == 0)
            p.font.color.rgb = hex_to_rgb(fg)
            set_ea_font(p, "PingFang TC")

    # Crisp 5%-accent takeaway bar (no bulky border box)
    add_vbar(slide, rx, ly + Inches(3.52), Inches(1.12), c["accent"], Pt(3.2))
    add_text(slide, rx + Inches(0.20), ly + Inches(3.48), rw - Inches(0.20), Inches(0.28),
             "TAKE-HOME MESSAGE", "Helvetica", 11, c["accent"], True)
    add_text(slide, rx + Inches(0.20), ly + Inches(3.78), rw - Inches(0.20), Inches(0.90),
             "兩種鹵化邊緣雖同為邊緣吸附主導，但 6F-HBC 靠垂直撐開換取高容量，6Cl-HBC 則較早進入重排平台。",
             "Helvetica", 13.5, c["text_primary"], line_spacing=1.32)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 5: 80 / 15 / 5 Color Proportion & Typography Specimen
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_5_palette_guide(prs, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_editorial_header(
        slide, t,
        "04  STYLE SYSTEM & COLOR LAWS",
        f"{t['name_zh']}｜80 / 15 / 5 面積比例與色票指南",
        "05 / 05",
    )

    # Top: Visual 80 / 15 / 5 proportion bar
    y_bar = Inches(2.02)
    add_text(slide, MX, y_bar, CONTENT_W, Inches(0.28),
             "RECOMMENDED AREA PROPORTION（80% 安靜留白底色  ·  15% 同色溫結構層次  ·  5% 冷暖強調主角）",
             "Helvetica", 11.5, c["text_muted"], True)

    bar_y = y_bar + Inches(0.34)
    bar_h = Inches(0.56)
    w80 = CONTENT_W * 0.78
    w15 = CONTENT_W * 0.16
    w05 = CONTENT_W * 0.06
    sw_border = c["border"]
    add_rounded_rect(slide, MX, bar_y, w80 - Inches(0.08), bar_h, c["bg"],
                     border_hex=sw_border, border_width=Pt(1.0), radius_cm=0.20)
    add_text(slide, MX + Inches(0.18), bar_y + Inches(0.14), w80 - Inches(0.4), Inches(0.30),
             f"80%  Background  {c['bg']}", "Helvetica", 12.5, c["text_secondary"], True)

    add_rounded_rect(slide, MX + w80, bar_y, w15 - Inches(0.08), bar_h, c["primary"],
                     radius_cm=0.20)
    add_text(slide, MX + w80, bar_y + Inches(0.14), w15 - Inches(0.08), Inches(0.30),
             f"15%  {c['primary']}", "Helvetica", 11.5,
             "#0D1520" if dark else "#FFFFFF", True, PP_ALIGN.CENTER)

    add_rounded_rect(slide, MX + w80 + w15, bar_y, w05, bar_h, c["accent"], radius_cm=0.20)
    add_text(slide, MX + w80 + w15, bar_y + Inches(0.14), w05, Inches(0.30),
             "5%", "Helvetica", 11.5, "#0D1520" if dark else "#FFFFFF", True, PP_ALIGN.CENTER)

    # Middle: Semantic color swatches
    roles = [("bg", "背景"), ("surface", "卡片")]
    if "surface_elevated" in c:
        roles.append(("surface_elevated", "浮起層"))
    if "surface_tint" in c:
        roles.append(("surface_tint", "柔底塊"))
    roles += [
        ("border", "細線"), ("text_primary", "主文字"), ("text_secondary", "次文字"),
        ("primary", "主色"), ("secondary", "輔色"), ("accent", "5%強調"),
    ]
    sw_y = Inches(3.26)
    sw_w = Inches(1.08)
    sw_h = Inches(0.95)
    sw_gap = Inches(0.135)
    for i, (rk, rzh) in enumerate(roles):
        x = MX + i * (sw_w + sw_gap)
        add_rounded_rect(slide, x, sw_y, sw_w, sw_h, c[rk],
                         border_hex=sw_border, border_width=Pt(0.8), radius_cm=0.22)
        add_text(slide, x, sw_y + sw_h + Inches(0.08), sw_w, Inches(0.60),
                 f"{rzh}\n{c[rk]}", "Helvetica", 10, c["text_primary"], False, PP_ALIGN.CENTER)

    # Bottom left: Colorblind-safe data palette; Bottom right: Typography & scene note
    bot_y = Inches(5.15)
    add_rule(slide, MX, bot_y - Inches(0.18), CONTENT_W, c["border"], Pt(0.8))

    add_text(slide, MX, bot_y, Inches(5.6), Inches(0.28),
             "DATA PALETTE（避開紅綠衝突；基準組請降為中性灰）",
             "Helvetica", 11, c["primary"], True)
    for j, dhex in enumerate(dp):
        dx = MX + j * Inches(0.94)
        add_rounded_rect(slide, dx, bot_y + Inches(0.38), Inches(0.76), Inches(0.76),
                         dhex, border_hex=sw_border, border_width=Pt(0.6), radius_cm=0.95)
        add_text(slide, dx - Inches(0.04), bot_y + Inches(1.20), Inches(0.84), Inches(0.28),
                 dhex, "Helvetica", 9.5, c["text_secondary"], False, PP_ALIGN.CENTER)

    tx_x = Inches(6.85)
    add_text(slide, tx_x, bot_y, Inches(5.8), Inches(0.28),
             "TYPOGRAPHY & RECOMMENDED SCENES", "Helvetica", 11, c["primary"], True)
    add_text(slide, tx_x, bot_y + Inches(0.34), Inches(5.8), Inches(0.45),
             "Palatino Linotype  +  PingFang TC 標題", "Palatino Linotype", 20, c["text_primary"], True)
    add_text(slide, tx_x, bot_y + Inches(0.84), Inches(5.8), Inches(0.34),
             "Helvetica + PingFang TC 內文（正文建議 ≥ 18 pt，勿加多餘框線）",
             "Helvetica", 13.5, c["text_secondary"])
    add_text(slide, tx_x, bot_y + Inches(1.24), Inches(5.8), Inches(0.36),
             f"最適合頁面：{'、'.join(t['recommended_pages'])}",
             "Helvetica", 12.5, c["text_muted"])


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    themes = data["themes"]

    for key, fname in FILE_NAMES.items():
        t = themes[key]
        prs = Presentation()
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H

        build_slide_1_cover(prs, t)
        build_slide_2_focal_statement(prs, t)
        build_slide_3_asymmetric_workflow(prs, t)
        build_slide_4_data_hero(prs, t)
        build_slide_5_palette_guide(prs, t)

        out_path = OUT_DIR / fname
        prs.save(str(out_path))
        print(f"Saved {out_path.name} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
