"""
Generate 5 standalone, native-editable PowerPoint templates (one file per style)
strictly following .agents/skills/ppt-visual-design and ppt-content-storytelling:

  - Scale = Importance (dramatic font hierarchy: hero 44–84 pt -> headline 22–32 pt -> muted detail 12–14 pt)
  - Ruthless Subtraction (strip non-essential labels, theme footers, filler prose)
  - Anti-AI-slop rhythm across 5 distinct slide skeletons + 80/15/5 color laws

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


def add_rule(slide, left, top, width, color_hex: str, thickness=Pt(0.85)):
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
             line_spacing=1.20, ea_font="PingFang TC"):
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


def add_page_number(slide, t: dict, page_num: str):
    """Minimal quiet page number only — no redundant template-name footer."""
    add_text(slide, Inches(11.8), Inches(7.08), Inches(0.88), Inches(0.26),
             page_num, "Helvetica", 10.5, t["colors"]["text_muted"], False, PP_ALIGN.RIGHT)


def add_header(slide, t: dict, assertion_title: str, page_num: str):
    """Direct assertion headline with zero decorative eyebrow clutter."""
    c = t["colors"]
    set_slide_bg(slide, c["bg"])
    add_text(slide, MX, MY, CONTENT_W, Inches(0.95),
             assertion_title, "Palatino Linotype", 28, c["text_primary"], True, line_spacing=1.14)
    add_rule(slide, MX, MY + Inches(1.04), CONTENT_W, c["border"], Pt(0.75))
    add_page_number(slide, t, page_num)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 1: Cover — Huge title, minimal subtitle, ruthless omission of clutter
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_1_cover(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])

    # Tiny 5% accent mark
    add_rule(slide, MX, Inches(1.48), Inches(0.70), c["accent"], Pt(3.2))

    # Dominant title (46 pt) -> quiet subtitle (17 pt) -> minimal metadata (12.5 pt)
    add_text(slide, MX, Inches(1.85), Inches(11.2), Inches(1.95),
             "Halogenated Nanographene\nAnode Mechanisms in Na-Ion Storage",
             "Palatino Linotype", 46, c["text_primary"], True, line_spacing=1.10)

    add_text(slide, MX, Inches(3.98), Inches(9.2), Inches(0.55),
             "以 MLIP 與 GCMC 模擬解析邊緣鹵素對儲鈉路徑的影響",
             "Helvetica", 17, c["text_secondary"])

    add_rule(slide, MX, Inches(6.05), CONTENT_W, c["border"], Pt(0.8))
    add_text(slide, MX, Inches(6.22), Inches(6.0), Inches(0.45),
             "陳俊甫  ·  國立臺灣大學 應用力學研究所",
             "Helvetica", 12.5, c["text_muted"])
    add_text(slide, Inches(9.5), Inches(6.22), Inches(3.18), Inches(0.45),
             "2026 / 11 / 30",
             "Helvetica", 12.5, c["text_muted"], False, PP_ALIGN.RIGHT)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 2: Single Focal Number (86 pt) + 3 Crisp Takeaways (ZERO boxes)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_2_focal_statement(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, t,
        "邊緣氟化使高潛勢容量倍增，但伴隨 31% 垂直膨脹",
        "02",
    )

    # Left: Dramatic scale hero number (86 pt) + minimal unit (15 pt)
    add_text(slide, MX, Inches(2.25), Inches(4.6), Inches(1.45),
             "~230", "Palatino Linotype", 86, c["accent"], True, line_spacing=1.0)
    add_text(slide, MX, Inches(3.75), Inches(4.4), Inches(0.40),
             "mAh g⁻¹（6F-HBC，μ = -0.18 eV）",
             "Helvetica", 16, c["text_primary"], True)
    add_text(slide, MX, Inches(4.24), Inches(4.2), Inches(0.36),
             "對照：6Cl-HBC 約 ~110 mAh g⁻¹",
             "Helvetica", 13.5, c["text_muted"])

    # Right: 3 stripped-down points — big headline (22 pt), tiny 1-line proof (13.5 pt)
    rx = Inches(5.75)
    rw = Inches(6.93)
    points = [
        ("01", "兩者皆由邊緣吸附主導",
         "層間嵌入占比僅 14–15%（6F）與 9–10%（6Cl）。"),
        ("02", "結構響應路徑截然不同",
         "6F 沿 Lz 漸進膨脹 +31%；6Cl 於 ~75 mAh g⁻¹ 橫向重排收縮。"),
        ("03", "脫鈉後僅 6F 近似完全復原",
         "6F 殘留 +1.8%；6Cl 殘留 +13.3% XY 平面擴張。"),
    ]
    for idx, (num, head, detail) in enumerate(points):
        y = Inches(2.28) + idx * Inches(1.48)
        if idx > 0:
            add_rule(slide, rx, y - Inches(0.22), rw, c["border"], Pt(0.7))
        add_text(slide, rx, y + Inches(0.02), Inches(0.52), Inches(0.40),
                 num, "Palatino Linotype", 18, c["primary"], True)
        add_text(slide, rx + Inches(0.58), y, rw - Inches(0.58), Inches(0.42),
                 head, "Palatino Linotype", 22, c["text_primary"], True)
        add_text(slide, rx + Inches(0.58), y + Inches(0.48), rw - Inches(0.58), Inches(0.48),
                 detail, "Helvetica", 13.5, c["text_secondary"])


# ─────────────────────────────────────────────────────────────────────────────
# Slide 3: Asymmetric 38/62 Workflow (Big core claim + key RMSE + lean cards)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_3_asymmetric_workflow(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])
    add_page_number(slide, t, "03")

    # Left open space: Big core claim (34 pt) + standout validation metric (36 pt)
    add_text(slide, MX, MY + Inches(0.35), Inches(4.6), Inches(2.10),
             "補入短程排斥，\n消除高載量下的\n非物理原子重疊",
             "Palatino Linotype", 34, c["text_primary"], True, line_spacing=1.15)

    add_vbar(slide, MX, Inches(4.55), Inches(1.45), c["accent"], Pt(3.2))
    add_text(slide, MX + Inches(0.24), Inches(4.50), Inches(4.2), Inches(0.68),
             "0.115 eV/Å", "Palatino Linotype", 36, c["accent"], True)
    add_text(slide, MX + Inches(0.24), Inches(5.24), Inches(4.2), Inches(0.75),
             "驗證集 Force RMSE（R² = 0.984）\n補入 1,200 筆近距排斥組態後達標",
             "Helvetica", 13.5, c["text_secondary"], line_spacing=1.35)

    # Right: 3 clean stacked 0.30 cm cards — ONLY step title (21 pt) + 1 crisp spec line (13.5 pt)
    rx = Inches(5.75)
    rw = Inches(6.93)
    ch = Inches(1.66)
    gap = Inches(0.28)
    surf2 = c.get("surface_elevated", c.get("surface_tint", c["surface"]))

    steps = [
        ("01  DFT 訓練資料集（VASP）",
         "6,112 筆組態：涵蓋晶格縮放、滑移、近距排斥與高載量回饋", c["primary"], c["surface"]),
        ("02  機器學習勢能場（DeepMD）",
         "Se_e2_a 描述子 · rcut = 8.0 Å · 能量 RMSE 3.77 meV/atom", c["secondary"], surf2),
        ("03  混合開放系統模擬（GCMC / NPT）",
         "1,000 迴圈交替插鈉與 300 K 晶格弛豫，捕捉容量與膨脹", c["accent"], c["surface"]),
    ]
    for idx, (head, spec, bar_col, fill_hex) in enumerate(steps):
        y = Inches(0.85) + idx * (ch + gap)
        add_rounded_rect(slide, rx, y, rw, ch, fill_hex, border_hex=c["border"],
                         border_width=Pt(0.75), radius_cm=R_CARD_CM)
        add_vbar(slide, rx + Inches(0.28), y + Inches(0.42), Inches(0.80), bar_col, Pt(3.0))
        add_text(slide, rx + Inches(0.52), y + Inches(0.38), rw - Inches(0.78), Inches(0.44),
                 head, "Palatino Linotype", 21, c["text_primary"], True)
        add_text(slide, rx + Inches(0.52), y + Inches(0.90), rw - Inches(0.78), Inches(0.48),
                 spec, "Helvetica", 13.5, c["text_secondary"])


# ─────────────────────────────────────────────────────────────────────────────
# Slide 4: Data Hero (Zero meta-captions; muted gray baseline vs hero curve)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_4_data_hero(prs, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, t,
        "6F-HBC 漸進增容至 ~230 mAh g⁻¹；6Cl-HBC 於 200 迴圈即停滯",
        "04",
    )

    lx, ly, lw, lh = MX, Inches(1.88), Inches(7.45), Inches(4.82)
    if dark:
        plate_hex = c.get("white_figure_plate", "#F4F7FA")
        add_rounded_rect(slide, lx, ly, lw, lh, plate_hex, border_hex=c["border"],
                         border_width=Pt(0.9), radius_cm=R_CARD_CM)
        add_rounded_rect(slide, lx + PAD_CONCENTRIC, ly + PAD_CONCENTRIC,
                         lw - 2 * PAD_CONCENTRIC, lh - 2 * PAD_CONCENTRIC,
                         "#FFFFFF", border_hex="#D7E0EA", border_width=Pt(0.6),
                         radius_cm=R_INNER_CM)
        chart_txt, chart_sub = "#162333", "#52606D"
        hero_col, comp_col, base_col = "#0072B2", "#D55E00", "#9AA5B1"
    else:
        chart_txt, chart_sub = c["text_primary"], c["text_secondary"]
        hero_col, comp_col, base_col = dp[0], dp[1], "#9AA5B1"

    chart_data = CategoryChartData()
    chart_data.categories = ["0", "200", "400", "600", "800", "1000"]
    chart_data.add_series("6F-HBC", (0, 88, 148, 212, 224, 232))
    chart_data.add_series("6Cl-HBC", (0, 108, 114, 110, 113, 112))
    chart_data.add_series("Pure HBC", (0, 26, 30, 31, 30, 32))

    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE,
        lx + Inches(0.18), ly + Inches(0.22), lw - Inches(0.36), lh - Inches(0.44),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = "Helvetica"
    chart.legend.font.size = Pt(12)
    chart.legend.font.color.rgb = hex_to_rgb(chart_txt)

    for s_idx, (col, w, dash) in enumerate([
        (hero_col, Pt(3.25), None),
        (comp_col, Pt(2.25), None),
        (base_col, Pt(1.4), MSO_LINE_DASH_STYLE.DASH),
    ]):
        series = chart.plots[0].series[s_idx]
        series.format.line.color.rgb = hex_to_rgb(col)
        series.format.line.width = w
        if dash is not None:
            series.format.line.dash_style = dash

    for axis in (chart.category_axis, chart.value_axis):
        axis.tick_labels.font.name = "Helvetica"
        axis.tick_labels.font.size = Pt(10.5)
        axis.tick_labels.font.color.rgb = hex_to_rgb(chart_sub)

    # Right: Lean comparison table + big highlighted 1-line takeaway (no extra label clutter)
    rx = Inches(8.48)
    rw = Inches(4.20)
    rows = [
        ("", "6F-HBC", "6Cl-HBC"),
        ("峰值容量", "~230 mAh/g", "~110 mAh/g"),
        ("晶格響應", "+31% Lz", "重排收縮"),
        ("脫鈉復原", "近似復原", "殘留擴張"),
    ]
    tbl_shape = slide.shapes.add_table(len(rows), 3, rx, ly + Inches(0.20), rw, Inches(2.35))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.20)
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
            p.font.size = Pt(13)
            p.font.bold = (r_i == 0 or c_i == 0)
            p.font.color.rgb = hex_to_rgb(fg)
            set_ea_font(p, "PingFang TC")

    add_vbar(slide, rx, ly + Inches(3.12), Inches(1.30), c["accent"], Pt(3.2))
    add_text(slide, rx + Inches(0.22), ly + Inches(3.08), rw - Inches(0.22), Inches(1.40),
             "6F-HBC 以垂直撐開換取雙倍容量；\n6Cl-HBC 則較早鎖定於重排平台。",
             "Palatino Linotype", 19, c["text_primary"], True, line_spacing=1.32)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 5: 80 / 15 / 5 Color Proportion & Swatch Sheet (Reference Slide)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_5_palette_guide(prs, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, t,
        f"{t['name_zh']}｜80 / 15 / 5 色票參考",
        "05",
    )

    bar_y = Inches(1.95)
    bar_h = Inches(0.56)
    w80, w15, w05 = CONTENT_W * 0.78, CONTENT_W * 0.16, CONTENT_W * 0.06
    sw_border = c["border"]

    add_rounded_rect(slide, MX, bar_y, w80 - Inches(0.08), bar_h, c["bg"],
                     border_hex=sw_border, border_width=Pt(1.0), radius_cm=0.20)
    add_text(slide, MX + Inches(0.18), bar_y + Inches(0.14), w80 - Inches(0.4), Inches(0.30),
             f"80%  {c['bg']}", "Helvetica", 13, c["text_secondary"], True)

    add_rounded_rect(slide, MX + w80, bar_y, w15 - Inches(0.08), bar_h, c["primary"], radius_cm=0.20)
    add_text(slide, MX + w80, bar_y + Inches(0.14), w15 - Inches(0.08), Inches(0.30),
             f"15%  {c['primary']}", "Helvetica", 11.5,
             "#0D1520" if dark else "#FFFFFF", True, PP_ALIGN.CENTER)

    add_rounded_rect(slide, MX + w80 + w15, bar_y, w05, bar_h, c["accent"], radius_cm=0.20)
    add_text(slide, MX + w80 + w15, bar_y + Inches(0.14), w05, Inches(0.30),
             "5%", "Helvetica", 11.5, "#0D1520" if dark else "#FFFFFF", True, PP_ALIGN.CENTER)

    roles = [("bg", "背景"), ("surface", "卡片")]
    if "surface_elevated" in c:
        roles.append(("surface_elevated", "浮起層"))
    if "surface_tint" in c:
        roles.append(("surface_tint", "柔底塊"))
    roles += [
        ("border", "細線"), ("text_primary", "主字"), ("text_secondary", "次字"),
        ("primary", "主色"), ("secondary", "輔色"), ("accent", "強調"),
    ]
    sw_y, sw_w, sw_h, sw_gap = Inches(2.96), Inches(1.08), Inches(0.92), Inches(0.135)
    for i, (rk, rzh) in enumerate(roles):
        x = MX + i * (sw_w + sw_gap)
        add_rounded_rect(slide, x, sw_y, sw_w, sw_h, c[rk],
                         border_hex=sw_border, border_width=Pt(0.8), radius_cm=0.22)
        add_text(slide, x, sw_y + sw_h + Inches(0.08), sw_w, Inches(0.55),
                 f"{rzh}\n{c[rk]}", "Helvetica", 10, c["text_primary"], False, PP_ALIGN.CENTER)

    bot_y = Inches(5.05)
    add_rule(slide, MX, bot_y - Inches(0.20), CONTENT_W, c["border"], Pt(0.75))
    for j, dhex in enumerate(dp):
        dx = MX + j * Inches(0.94)
        add_rounded_rect(slide, dx, bot_y + Inches(0.15), Inches(0.72), Inches(0.72),
                         dhex, border_hex=sw_border, border_width=Pt(0.6), radius_cm=0.95)
        add_text(slide, dx - Inches(0.04), bot_y + Inches(0.94), Inches(0.80), Inches(0.28),
                 dhex, "Helvetica", 9.5, c["text_muted"], False, PP_ALIGN.CENTER)

    add_text(slide, Inches(6.85), bot_y + Inches(0.10), Inches(5.8), Inches(0.45),
             "Palatino Linotype  +  PingFang TC", "Palatino Linotype", 22, c["text_primary"], True)
    add_text(slide, Inches(6.85), bot_y + Inches(0.66), Inches(5.8), Inches(0.60),
             f"Helvetica + PingFang TC\n適用：{'、'.join(t['recommended_pages'])}",
             "Helvetica", 12.5, c["text_muted"], line_spacing=1.35)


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
