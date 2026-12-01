"""
Generate 6 standalone, native-editable PowerPoint templates (6 slides each)
strictly following .agents/skills/ppt-visual-design and ppt-content-storytelling:

  1. Cover (Case-tailored: tonal dark glow for T01/T05/T06; crisp architectural blocks for T02/T03/T04)
  2. Single Focal Statement (86 pt hero number + 3 unified hairline insights, zero clutter)
  3. Asymmetric Workflow (Single focal breakthrough card: warm terracotta / midnight charcoal / smoked glass)
  4. Data Hero & Editorial Hairline Table (100% chart-to-table hero color harmony, transparent native chart)
  5. Reusable Visual Assets Kit (Case-tailored copy-pasteable blocks/glass, concentric plate, feathered mask & table)
  6. Case Pairing Formula, True 60-30-10 Proportion & Block-vs-Ink Swatch Guide

Source of truth: config/themes.json (v0.3.0) -> Output: templates/T01..T06.pptx
"""

import io
import json
import math
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_pdf import export_pptx_to_pdf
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
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
C_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"

FILE_NAMES = {
    "T01_Cold_Dark_Tech": "T01_冷冽深色科技風.pptx",
    "T02_Morandi_Editorial": "T02_清新文青莫蘭迪風.pptx",
    "T03_Swiss_Academic": "T03_學術極簡純白風.pptx",
    "T04_Engineering_Slate": "T04_工程結構冷灰風.pptx",
    "T05_Glassmorphic_Teal": "T05_深海毛玻璃風.pptx",
    "T06_Hardcore_Tech": "T06_硬核科技風.pptx",
}

_ORB_CACHE: dict[tuple[str, float, int], bytes] = {}


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def blend_hex(fg_hex: str, bg_hex: str, fg_alpha: float) -> str:
    """Pre-blend fg over bg in RGB (returns 6-char uppercase HEX without #)."""
    f, b = fg_hex.lstrip("#"), bg_hex.lstrip("#")
    vals = [
        max(0, min(255, round(int(b[i:i + 2], 16) * (1.0 - fg_alpha) + int(f[i:i + 2], 16) * fg_alpha)))
        for i in (0, 2, 4)
    ]
    return "{:02X}{:02X}{:02X}".format(*vals)


def is_dark_hex(h: str) -> bool:
    h = h.lstrip("#")
    return (int(h[0:2], 16) + int(h[2:4], 16) + int(h[4:6], 16)) < 384


def calc_round_adj(width_emu: int, height_emu: int, radius_cm: float) -> float:
    min_cm = min(width_emu, height_emu) / 360000.0
    if min_cm <= 0:
        return 0.04
    return max(0.0, min(0.5, radius_cm / min_cm))


def make_feathered_orb_stream(hex_col: str, peak_alpha: float = 0.40, size: int = 220) -> io.BytesIO:
    """Generate a silky Gaussian*Hann feathered RGBA PNG orb in pure stdlib Python."""
    key = (hex_col.upper(), round(peak_alpha, 3), size)
    if key not in _ORB_CACHE:
        h = hex_col.lstrip("#")
        r0, g0, b0 = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        rows = bytearray()
        half = (size - 1) / 2.0
        for y in range(size):
            rows.append(0)
            dy = (y - half) / half
            for x in range(size):
                dx = (x - half) / half
                d2 = dx * dx + dy * dy
                if d2 >= 1.0:
                    a = 0
                else:
                    t = 1.0 - d2
                    a = int(255 * peak_alpha * (t * t) * math.exp(-2.1 * d2))
                rows.extend((r0, g0, b0, a))

        def chunk(tag: bytes, data: bytes) -> bytes:
            return (
                struct.pack(">I", len(data))
                + tag
                + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            )

        _ORB_CACHE[key] = (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 6))
            + chunk(b"IEND", b"")
        )
    return io.BytesIO(_ORB_CACHE[key])


def add_feathered_orb(slide, left, top, diameter, hex_col: str, peak_alpha: float = 0.36):
    stream = make_feathered_orb_stream(hex_col, peak_alpha=peak_alpha)
    return slide.shapes.add_picture(stream, left, top, diameter, diameter)


def apply_sp_ooxml(shape, fill_xml: str, ln_xml: str, effect_xml: str = ""):
    """Write fill, ln, and effectLst in strict ECMA-376 CT_ShapeProperties order."""
    spPr = shape._element.spPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:ln", "a:effectLst"):
        el = spPr.find(qn(tag))
        if el is not None:
            spPr.remove(el)
    if fill_xml:
        spPr.append(parse_xml(fill_xml))
    if ln_xml:
        spPr.append(parse_xml(ln_xml))
    if effect_xml:
        spPr.append(parse_xml(effect_xml))


def add_frosted_glass_card(slide, left, top, width, height, t: dict,
                           radius_cm: float = R_CARD_CM, tint_hex: str | None = None,
                           highlight: bool = False):
    """Create a native editable frosted-glass rounded card (135° alpha gradFill + rim + soft shadow)."""
    c = t["colors"]
    dark = is_dark_hex(c["bg"])
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.adjustments[0] = calc_round_adj(width, height, radius_cm)

    tint = (tint_hex or c["primary"]).lstrip("#")
    bg_clean = c["bg"].lstrip("#")
    border_clean = c["border"].lstrip("#")

    if dark:
        top_a = "24000" if highlight else "15000"
        mid_a = "14000" if highlight else "6500"
        rim_col = tint if highlight else "FFFFFF"
        rim_a = "52000" if highlight else "22000"
        fill_xml = f"""<a:gradFill xmlns:a="{A_NS}" rotWithShape="1">
          <a:gsLst>
            <a:gs pos="0"><a:srgbClr val="FFFFFF"><a:alpha val="{top_a}"/></a:srgbClr></a:gs>
            <a:gs pos="52000"><a:srgbClr val="{tint}"><a:alpha val="{mid_a}"/></a:srgbClr></a:gs>
            <a:gs pos="100000"><a:srgbClr val="{bg_clean}"><a:alpha val="36000"/></a:srgbClr></a:gs>
          </a:gsLst>
          <a:lin ang="8100000" scaled="1"/>
        </a:gradFill>"""
        ln_xml = f"""<a:ln xmlns:a="{A_NS}" w="12700">
          <a:solidFill><a:srgbClr val="{rim_col}"><a:alpha val="{rim_a}"/></a:srgbClr></a:solidFill>
        </a:ln>"""
        shdw_alpha = "38000"
    else:
        fill_xml = f"""<a:gradFill xmlns:a="{A_NS}" rotWithShape="1">
          <a:gsLst>
            <a:gs pos="0"><a:srgbClr val="FFFFFF"><a:alpha val="88000"/></a:srgbClr></a:gs>
            <a:gs pos="65000"><a:srgbClr val="FFFFFF"><a:alpha val="72000"/></a:srgbClr></a:gs>
            <a:gs pos="100000"><a:srgbClr val="{tint}"><a:alpha val="10000"/></a:srgbClr></a:gs>
          </a:gsLst>
          <a:lin ang="8100000" scaled="1"/>
        </a:gradFill>"""
        ln_xml = f"""<a:ln xmlns:a="{A_NS}" w="12700">
          <a:solidFill><a:srgbClr val="{border_clean}"><a:alpha val="78000"/></a:srgbClr></a:solidFill>
        </a:ln>"""
        shdw_alpha = "9000"

    effect_xml = f"""<a:effectLst xmlns:a="{A_NS}">
      <a:outerShdw blurRad="279400" dist="50800" dir="5400000" algn="tl" rotWithShape="0">
        <a:srgbClr val="000000"><a:alpha val="{shdw_alpha}"/></a:srgbClr>
      </a:outerShdw>
    </a:effectLst>"""
    apply_sp_ooxml(shape, fill_xml, ln_xml, effect_xml)
    return shape


def add_feathered_edge_mask(slide, left, top, width, height, bg_hex: str):
    """Generate a smooth cosine-feathered RGBA PNG mask (0% -> 100% bg) to soften harsh figure edges."""
    h = bg_hex.lstrip("#")
    r0, g0, b0 = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    w_px, h_px = 180, 32
    row_bytes = bytearray([0])
    for x in range(w_px):
        t = x / (w_px - 1)
        alpha = int(255 * 0.5 * (1.0 - math.cos(math.pi * t)))
        row_bytes.extend((r0, g0, b0, alpha))
    raw = bytes(row_bytes) * h_px

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w_px, h_px, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 6))
        + chunk(b"IEND", b"")
    )
    return slide.shapes.add_picture(io.BytesIO(png), left, top, width, height)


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
        ea = parse_xml(f'<a:ea xmlns:a="{A_NS}" typeface="{ea_font}"/>')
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
    for idx, line in enumerate(text.split("\n")):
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


def style_transparent_chart(chart, grid_hex: str, axis_line_hex: str, y_max: float = 280.0, y_step: float = 70.0):
    """Strip default opaque Excel box/frame from chartSpace & plotArea, tune axes & gridlines."""
    cs = chart._chartSpace
    old_cs_sp = cs.find(qn("c:spPr"))
    if old_cs_sp is not None:
        cs.remove(old_cs_sp)
    sp_cs = parse_xml(
        f'<c:spPr xmlns:c="{C_NS}" xmlns:a="{A_NS}">'
        f'<a:noFill/><a:ln w="0"><a:noFill/></a:ln>'
        f'</c:spPr>'
    )
    c_chart = cs.find(qn("c:chart"))
    if c_chart is not None:
        cs.insert(list(cs).index(c_chart) + 1, sp_cs)
    else:
        cs.append(sp_cs)

    plot_area = c_chart.find(qn("c:plotArea")) if c_chart is not None else None
    if plot_area is not None:
        old_pa_sp = plot_area.find(qn("c:spPr"))
        if old_pa_sp is not None:
            plot_area.remove(old_pa_sp)
        plot_area.append(parse_xml(
            f'<c:spPr xmlns:c="{C_NS}" xmlns:a="{A_NS}">'
            f'<a:noFill/><a:ln w="0"><a:noFill/></a:ln>'
            f'</c:spPr>'
        ))

    g_clean = grid_hex.lstrip("#")
    ax_clean = axis_line_hex.lstrip("#")
    try:
        val_ax = chart.value_axis
        val_ax.minimum_scale = 0.0
        val_ax.maximum_scale = y_max
        val_ax.major_unit = y_step
        val_ax.has_major_gridlines = True
        gl_el = val_ax.major_gridlines._element
        old_gl = gl_el.find(qn("c:spPr"))
        if old_gl is not None:
            gl_el.remove(old_gl)
        gl_el.append(parse_xml(
            f'<c:spPr xmlns:c="{C_NS}" xmlns:a="{A_NS}">'
            f'<a:ln w="6350"><a:solidFill><a:srgbClr val="{g_clean}"><a:alpha val="55000"/></a:srgbClr></a:solidFill></a:ln>'
            f'</c:spPr>'
        ))
        val_ax.format.line.color.rgb = hex_to_rgb(ax_clean)
        val_ax.format.line.width = Pt(0.6)
    except Exception:
        pass

    try:
        cat_ax = chart.category_axis
        cat_ax.format.line.color.rgb = hex_to_rgb(ax_clean)
        cat_ax.format.line.width = Pt(0.75)
    except Exception:
        pass


def add_editorial_table(slide, left, top, width, col_widths, rows, t: dict,
                        hero_col_idx: int = 1, row_h=Inches(0.58), font_pt: float = 12.5,
                        hero_tint_hex: str | None = None):
    """Build a borderless-vertical editorial hairline table harmonized with hero_tint_hex."""
    c = t["colors"]
    dark = is_dark_hex(c["bg"])
    hero_col = hero_tint_hex or c["primary"]
    total_h = row_h * len(rows)
    tbl_sh = slide.shapes.add_table(len(rows), len(col_widths), left, top, width, total_h)
    tbl = tbl_sh.table

    tblPr = tbl._tbl.tblPr
    for ch in list(tblPr):
        if ch.tag.endswith("tableStyleId"):
            tblPr.remove(ch)
    tblPr.attrib.clear()

    for idx, cw in enumerate(col_widths):
        tbl.columns[idx].width = cw

    hdr_line = blend_hex(hero_col, c["bg"], 0.72 if dark else 0.85)
    row_line = blend_hex("#FFFFFF" if dark else c["border"], c["bg"], 0.14 if dark else 0.75)
    hdr_bg = blend_hex("#FFFFFF" if dark else c["text_primary"], c["bg"], 0.05 if dark else 0.04)
    hero_hdr_bg = blend_hex(hero_col, c["bg"], 0.18 if dark else 0.14)
    hero_cell_bg = blend_hex(hero_col, c["bg"], 0.10 if dark else 0.07)

    for r_i, r_vals in enumerate(rows):
        tbl.rows[r_i].height = Inches(0.50) if r_i == 0 else row_h
        for c_i, val in enumerate(r_vals):
            cell = tbl.cell(r_i, c_i)
            tcPr = cell._tc.get_or_add_tcPr()
            tcPr.clear()
            tcPr.set("marL", "152400")
            tcPr.set("marR", "152400")
            tcPr.set("marT", "91440")
            tcPr.set("marB", "91440")
            tcPr.set("anchor", "ctr")

            tcPr.append(parse_xml(f'<a:lnL xmlns:a="{A_NS}"><a:noFill/></a:lnL>'))
            tcPr.append(parse_xml(f'<a:lnR xmlns:a="{A_NS}"><a:noFill/></a:lnR>'))

            if r_i == 0:
                tcPr.append(parse_xml(f'<a:lnT xmlns:a="{A_NS}" w="12700"><a:solidFill><a:srgbClr val="{hdr_line}"/></a:solidFill></a:lnT>'))
                tcPr.append(parse_xml(f'<a:lnB xmlns:a="{A_NS}" w="15875"><a:solidFill><a:srgbClr val="{hdr_line}"/></a:solidFill></a:lnB>'))
            elif r_i == len(rows) - 1:
                tcPr.append(parse_xml(f'<a:lnT xmlns:a="{A_NS}"><a:noFill/></a:lnT>'))
                tcPr.append(parse_xml(f'<a:lnB xmlns:a="{A_NS}" w="12700"><a:solidFill><a:srgbClr val="{hdr_line}"/></a:solidFill></a:lnB>'))
            else:
                tcPr.append(parse_xml(f'<a:lnT xmlns:a="{A_NS}"><a:noFill/></a:lnT>'))
                tcPr.append(parse_xml(f'<a:lnB xmlns:a="{A_NS}" w="6350"><a:solidFill><a:srgbClr val="{row_line}"/></a:solidFill></a:lnB>'))

            if c_i == hero_col_idx and r_i == 0:
                tcPr.append(parse_xml(f'<a:solidFill xmlns:a="{A_NS}"><a:srgbClr val="{hero_hdr_bg}"/></a:solidFill>'))
            elif c_i == hero_col_idx:
                tcPr.append(parse_xml(f'<a:solidFill xmlns:a="{A_NS}"><a:srgbClr val="{hero_cell_bg}"/></a:solidFill>'))
            elif r_i == 0:
                tcPr.append(parse_xml(f'<a:solidFill xmlns:a="{A_NS}"><a:srgbClr val="{hdr_bg}"/></a:solidFill>'))
            else:
                tcPr.append(parse_xml(f'<a:noFill xmlns:a="{A_NS}"/>'))

            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Helvetica"
            p.font.size = Pt(font_pt - 0.5 if r_i == 0 else font_pt)
            p.font.bold = (r_i == 0 or c_i == hero_col_idx)
            if r_i == 0 and c_i == hero_col_idx:
                p.font.color.rgb = hex_to_rgb(hero_col)
            elif r_i == 0 or c_i == hero_col_idx:
                p.font.color.rgb = hex_to_rgb(c["text_primary"])
            else:
                p.font.color.rgb = hex_to_rgb(c["text_secondary"])
            p.alignment = PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.RIGHT
            set_ea_font(p, "PingFang TC")
    return tbl_sh


def set_slide_bg(slide, bg_hex: str):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(bg_hex)


def add_page_number(slide, t: dict, page_num: str):
    add_text(slide, Inches(11.8), Inches(7.08), Inches(0.88), Inches(0.26),
             page_num, "Helvetica", 10.5, t["colors"]["text_muted"], False, PP_ALIGN.RIGHT)


def add_header(slide, t: dict, assertion_title: str, page_num: str):
    c = t["colors"]
    set_slide_bg(slide, c["bg"])
    add_text(slide, MX, MY, CONTENT_W, Inches(0.95),
             assertion_title, "Palatino Linotype", 28, c["text_primary"], True, line_spacing=1.14)
    add_rule(slide, MX, MY + Inches(1.04), CONTENT_W, c["border"], Pt(0.75))
    add_page_number(slide, t, page_num)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 1: Cover — Case-directed atmosphere (Dark glow vs. Light crisp blocks)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_1_cover(prs, key: str, t: dict):
    c = t["colors"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])

    if dark:
        # Tonal atmospheric glow (single soul — zero traffic-light orbs)
        add_feathered_orb(slide, Inches(7.2), Inches(-0.9), Inches(6.6),
                          c["primary"], peak_alpha=0.26)
        if key == "T05_Glassmorphic_Teal":
            add_feathered_orb(slide, Inches(9.0), Inches(2.2), Inches(4.8),
                              c["accent"], peak_alpha=0.14)
        bar_col = c["accent"] if key == "T05_Glassmorphic_Teal" else c["primary"]
        add_rule(slide, MX, Inches(1.48), Inches(0.72), bar_col, Pt(3.0))
        add_text(slide, MX, Inches(1.85), Inches(10.8), Inches(1.95),
                 "Halogenated Nanographene\nAnode Mechanisms in Na-Ion Storage",
                 "Palatino Linotype", 46, c["text_primary"], True, line_spacing=1.10)
        add_text(slide, MX, Inches(3.98), Inches(9.0), Inches(0.55),
                 "以 MLIP 與 GCMC 模擬解析邊緣鹵素對儲鈉路徑的影響",
                 "Helvetica", 17, c["text_secondary"])
    elif key == "T02_Morandi_Editorial":
        # Case A (Claude / Sanzo Wada): Cream bg + Airy Sage Mint right panel + Warm Terracotta badge
        add_rounded_rect(slide, Inches(8.65), Inches(0.65), Inches(4.03), Inches(5.05),
                         c["surface_tint"], border_hex=c.get("ink_hairline", c["border"]),
                         border_width=Pt(0.75), radius_cm=R_CARD_CM)
        add_rounded_rect(slide, Inches(8.98), Inches(1.05), Inches(3.37), Inches(1.75),
                         c["hero_block"], border_hex=c.get("ink_hairline", c["border"]),
                         border_width=Pt(0.75), radius_cm=0.22)
        add_text(slide, Inches(9.20), Inches(1.26), Inches(2.95), Inches(0.32),
                 "CASE A · EDITORIAL", "Helvetica", 10.5, c["hero_block_text"], True)
        add_text(slide, Inches(9.20), Inches(1.68), Inches(2.95), Inches(0.95),
                 "~230 mAh/g", "Palatino Linotype", 34, c["hero_block_text"], True)
        add_text(slide, Inches(8.98), Inches(3.15), Inches(3.37), Inches(2.20),
                 "清透鼠尾草底 × 焦糖赤陶色塊\n濃縮咖啡深黑文字\n\n適合故事敘事、動機與個人面試",
                 "Helvetica", 13.5, c["text_primary"], False, line_spacing=1.45)

        add_rounded_rect(slide, MX, Inches(1.30), Inches(2.35), Inches(0.38),
                         c["hero_block"], border_hex=c.get("ink_hairline", c["border"]),
                         border_width=Pt(0.75), radius_cm=0.18)
        add_text(slide, MX + Inches(0.14), Inches(1.36), Inches(2.08), Inches(0.26),
                 "ATOMISTIC STORAGE", "Helvetica", 10.5, c["hero_block_text"], True)
        add_text(slide, MX, Inches(1.92), Inches(7.7), Inches(2.15),
                 "Halogenated Nanographene\nAnode Mechanisms",
                 "Palatino Linotype", 44, c["text_primary"], True, line_spacing=1.10)
        add_text(slide, MX, Inches(4.22), Inches(7.5), Inches(0.65),
                 "以 MLIP 與 GCMC 模擬解析邊緣鹵素對儲鈉路徑的影響",
                 "Helvetica", 16.5, c["text_secondary"])
    elif key == "T04_Engineering_Slate":
        # Case B Light (Pauline Stein): Ice-Mist bg + Crisp Midnight Charcoal anchor card on right
        add_rounded_rect(slide, Inches(8.75), Inches(0.95), Inches(3.93), Inches(4.65),
                         c["hero_block"], radius_cm=R_CARD_CM)
        add_text(slide, Inches(9.08), Inches(1.30), Inches(3.30), Inches(0.30),
                 "SYSTEM TELEMETRY", "Menlo", 10.5, "#7EB2DD", True)
        add_text(slide, Inches(9.08), Inches(1.78), Inches(3.30), Inches(1.05),
                 "1,920", "Palatino Linotype", 56, c["hero_block_text"], True, line_spacing=1.0)
        add_text(slide, Inches(9.08), Inches(2.85), Inches(3.30), Inches(0.35),
                 "ATOMS · GCMC + NPT @ 300 K", "Menlo", 10.5, "#A8BCD2")
        add_rule(slide, Inches(9.08), Inches(3.48), Inches(3.25), "#2B4058", Pt(0.75))
        add_text(slide, Inches(9.08), Inches(3.74), Inches(3.30), Inches(1.50),
                 "冰霧灰白底 × 純白資訊卡\n× 唯一午夜炭黑重點卡\n與 T01 深色系同源雙生",
                 "Helvetica", 13.5, "#C8D7E6", False, line_spacing=1.45)

        add_rule(slide, MX, Inches(1.48), Inches(0.72), c["primary"], Pt(3.0))
        add_text(slide, MX, Inches(1.85), Inches(7.8), Inches(2.10),
                 "Halogenated Nanographene\nAnode Mechanisms",
                 "Palatino Linotype", 44, c["text_primary"], True, line_spacing=1.10)
        add_text(slide, MX, Inches(4.12), Inches(7.6), Inches(0.65),
                 "以 MLIP 與 GCMC 模擬解析邊緣鹵素對儲鈉路徑的影響",
                 "Helvetica", 16.5, c["text_secondary"])
    else:
        # Case D (T03 Swiss Academic): Pure crisp paper + Oxford Navy bar (zero dirty orbs)
        add_rule(slide, MX, Inches(1.48), Inches(0.78), c["primary"], Pt(3.5))
        add_text(slide, MX, Inches(1.85), Inches(11.0), Inches(1.95),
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
             "2026 / 12 / 01",
             "Helvetica", 12.5, c["text_muted"], False, PP_ALIGN.RIGHT)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 2: Single Focal Number (86 pt) + 3 Unified Hairline Takeaways
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_2_focal_statement(prs, key: str, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, t, "邊緣氟化使高潛勢容量倍增，但伴隨 31% 垂直膨脹", "02")

    # Signature small badge for block-driven light themes
    if key == "T02_Morandi_Editorial":
        add_rounded_rect(slide, MX, Inches(1.86), Inches(1.85), Inches(0.36),
                         c["hero_block"], border_hex=c.get("ink_hairline", c["border"]),
                         border_width=Pt(0.75), radius_cm=0.18)
        add_text(slide, MX + Inches(0.12), Inches(1.92), Inches(1.62), Inches(0.26),
                 "PEAK · 6F-HBC", "Helvetica", 10.5, c["hero_block_text"], True)
        num_col = c["accent"]
    elif key == "T04_Engineering_Slate":
        add_rounded_rect(slide, MX, Inches(1.86), Inches(1.85), Inches(0.36),
                         c["hero_block"], radius_cm=0.18)
        add_text(slide, MX + Inches(0.12), Inches(1.92), Inches(1.62), Inches(0.26),
                 "PEAK · 6F-HBC", "Menlo", 10.0, c["hero_block_text"], True)
        num_col = c["text_primary"]
    elif key == "T05_Glassmorphic_Teal":
        num_col = c["accent"]
    elif key == "T01_Cold_Dark_Tech":
        num_col = c["accent"]
    else:
        num_col = c["primary"]

    add_text(slide, MX, Inches(2.34), Inches(4.6), Inches(1.45),
             "~230", "Palatino Linotype", 86, num_col, True, line_spacing=1.0)
    add_text(slide, MX, Inches(3.84), Inches(4.4), Inches(0.40),
             "mAh g⁻¹（6F-HBC，μ = -0.18 eV）",
             "Helvetica", 16, c["text_primary"], True)
    add_text(slide, MX, Inches(4.32), Inches(4.2), Inches(0.36),
             "對照：6Cl-HBC 約 ~110 mAh g⁻¹",
             "Helvetica", 13.5, c["text_muted"])

    rx, rw = Inches(5.75), Inches(6.93)
    points = [
        ("01", "兩者皆由邊緣吸附主導", "層間嵌入占比僅 14–15%（6F）與 9–10%（6Cl）。"),
        ("02", "結構響應路徑截然不同", "6F 沿 Lz 漸進膨脹 +31%；6Cl 於 ~75 mAh g⁻¹ 橫向重排收縮。"),
        ("03", "脫鈉後僅 6F 近似完全復原", "6F 殘留 +1.8%；6Cl 殘留 +13.3% XY 平面擴張。"),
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
# Slide 3: Asymmetric Workflow — Single Breakthrough Hero Card (Zero Traffic-Light!)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_3_asymmetric_workflow(prs, key: str, t: dict):
    c = t["colors"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])

    if dark:
        # Single tonal glow behind smoked frosted glass cards
        add_feathered_orb(slide, Inches(5.4), Inches(0.2), Inches(5.6),
                          c["primary"], peak_alpha=0.28)
        if key == "T05_Glassmorphic_Teal":
            add_feathered_orb(slide, Inches(8.8), Inches(2.9), Inches(4.4),
                              c["accent"], peak_alpha=0.12)

    add_page_number(slide, t, "03")

    add_text(slide, MX, MY + Inches(0.35), Inches(4.6), Inches(2.10),
             "補入短程排斥，\n消除高載量下的\n非物理原子重疊",
             "Palatino Linotype", 34, c["text_primary"], True, line_spacing=1.15)

    metric_col = c["accent"] if key in ("T01_Cold_Dark_Tech", "T02_Morandi_Editorial", "T05_Glassmorphic_Teal") else c["primary"]
    add_vbar(slide, MX, Inches(4.55), Inches(1.45), metric_col, Pt(3.0))
    add_text(slide, MX + Inches(0.24), Inches(4.50), Inches(4.2), Inches(0.68),
             "0.115 eV/Å", "Palatino Linotype", 36, metric_col, True)
    add_text(slide, MX + Inches(0.24), Inches(5.24), Inches(4.2), Inches(0.75),
             "驗證集 Force RMSE（R² = 0.984）\n補入 1,200 筆近距排斥組態後達標",
             "Helvetica", 13.5, c["text_secondary"], line_spacing=1.35)

    rx, rw = Inches(5.75), Inches(6.93)
    ch, gap = Inches(1.66), Inches(0.28)
    steps = [
        ("01  DFT 訓練資料集（關鍵突破）",
         "6,112 筆組態：補入 1,200 筆近距排斥與高載量回饋，根除原子重疊", True),
        ("02  機器學習勢能場（DeepMD）",
         "Se_e2_a 描述子 · rcut = 8.0 Å · 能量 RMSE 3.77 meV/atom", False),
        ("03  混合開放系統模擬（GCMC / NPT）",
         "1,000 迴圈交替插鈉與 300 K 晶格弛豫，捕捉容量與膨脹", False),
    ]
    for idx, (head, spec, is_hero) in enumerate(steps):
        y = Inches(0.85) + idx * (ch + gap)
        if dark:
            add_frosted_glass_card(slide, rx, y, rw, ch, t, radius_cm=R_CARD_CM,
                                   tint_hex=c["accent"] if (is_hero and key == "T05_Glassmorphic_Teal") else c["primary"],
                                   highlight=is_hero)
            bar_col = (c["accent"] if key == "T05_Glassmorphic_Teal" else c["primary"]) if is_hero else c["border"]
            add_vbar(slide, rx + Inches(0.28), y + Inches(0.40), Inches(0.84), bar_col, Pt(3.0 if is_hero else 1.5))
            head_col = c["text_primary"]
            spec_col = c["text_secondary"]
            tx_left = rx + Inches(0.52)
            tx_w = rw - Inches(0.78)
        elif key == "T02_Morandi_Editorial":
            # Claude Editorial: Hero = Warm Terracotta block; Step 2 = Cream; Step 3 = Airy Sage Mint
            if is_hero:
                bg_card = c["hero_block"]
                head_col = c["hero_block_text"]
                spec_col = c["hero_block_text"]
                bd_col = c.get("ink_hairline", c["border"])
            elif idx == 1:
                bg_card = c["surface"]
                head_col = c["text_primary"]
                spec_col = c["text_secondary"]
                bd_col = c["border"]
            else:
                bg_card = c["surface_tint"]
                head_col = c["text_primary"]
                spec_col = c["text_secondary"]
                bd_col = c["border"]
            add_rounded_rect(slide, rx, y, rw, ch, bg_card, border_hex=bd_col,
                             border_width=Pt(0.85 if is_hero else 0.75), radius_cm=R_CARD_CM)
            tx_left = rx + Inches(0.34)
            tx_w = rw - Inches(0.68)
        elif key == "T04_Engineering_Slate":
            # Pauline Stein Light: Hero = Deep Midnight Charcoal Card; Others = Pure White Cards
            if is_hero:
                add_rounded_rect(slide, rx, y, rw, ch, c["hero_block"], radius_cm=R_CARD_CM)
                head_col = c["hero_block_text"]
                spec_col = "#B6C8DC"
            else:
                add_rounded_rect(slide, rx, y, rw, ch, c["surface"], border_hex=c["border"],
                                 border_width=Pt(0.75), radius_cm=R_CARD_CM)
                head_col = c["text_primary"]
                spec_col = c["text_secondary"]
            tx_left = rx + Inches(0.34)
            tx_w = rw - Inches(0.68)
        else:
            # T03 Swiss Academic: Hero = Oxford Navy Card; Others = Subtle Paper Card
            if is_hero:
                add_rounded_rect(slide, rx, y, rw, ch, c["hero_block"], radius_cm=R_CARD_CM)
                head_col = c["hero_block_text"]
                spec_col = "#D4E2F0"
            else:
                add_rounded_rect(slide, rx, y, rw, ch, c["surface"], border_hex=c["border"],
                                 border_width=Pt(0.75), radius_cm=R_CARD_CM)
                head_col = c["text_primary"]
                spec_col = c["text_secondary"]
            tx_left = rx + Inches(0.34)
            tx_w = rw - Inches(0.68)

        add_text(slide, tx_left, y + Inches(0.36), tx_w, Inches(0.44),
                 head, "Palatino Linotype", 20.5, head_col, True)
        add_text(slide, tx_left, y + Inches(0.88), tx_w, Inches(0.52),
                 spec, "Helvetica", 13.5, spec_col)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 4: Data Hero + Editorial Hairline Table (100% Chart-to-Table Harmony)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_4_data_hero(prs, key: str, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    base_muted = t.get("baseline_muted", "#9AA5B1")
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, t, "6F-HBC 漸進增容至 ~230 mAh g⁻¹；6Cl-HBC 於 200 迴圈即停滯", "04")

    lx, ly, lw, lh = MX, Inches(1.88), Inches(7.25), Inches(4.82)

    # For T04 Ice-Mist light bg, place native chart on a crisp pure-white card panel
    if key == "T04_Engineering_Slate":
        add_rounded_rect(slide, lx, ly, lw, lh, c["surface"], border_hex=c["border"],
                         border_width=Pt(0.75), radius_cm=R_CARD_CM)
    elif key == "T02_Morandi_Editorial":
        add_rounded_rect(slide, lx, ly, lw, lh, c["surface"], border_hex=c["border"],
                         border_width=Pt(0.75), radius_cm=R_CARD_CM)

    hero_col, comp_col, base_col = dp[0], dp[1], base_muted
    chart_txt, chart_sub = c["text_primary"], c["text_muted"]

    chart_data = CategoryChartData()
    chart_data.categories = ["0", "200", "400", "600", "800", "1000"]
    chart_data.add_series("6F-HBC", (0, 88, 148, 212, 224, 232))
    chart_data.add_series("6Cl-HBC", (0, 108, 114, 110, 113, 112))
    chart_data.add_series("Pure HBC", (0, 26, 30, 31, 30, 32))

    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE,
        lx + Inches(0.14), ly + Inches(0.20), lw - Inches(0.28), lh - Inches(0.40),
        chart_data,
    )
    chart = chart_frame.chart
    style_transparent_chart(chart, c["border"], c["border"])

    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = "Helvetica"
    chart.legend.font.size = Pt(12)
    chart.legend.font.color.rgb = hex_to_rgb(chart_txt)

    for s_idx, (col, w, dash) in enumerate([
        (hero_col, Pt(3.25), None),
        (comp_col, Pt(2.35), None),
        (base_col, Pt(1.5), MSO_LINE_DASH_STYLE.DASH),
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

    # Right: Editorial Hairline Table harmonized with exact hero_col (dp[0])
    rx, rw = Inches(8.28), Inches(4.40)
    rows = [
        ("指標", "6F-HBC", "6Cl-HBC"),
        ("峰值容量", "232.5 mAh/g", "113.7 mAh/g"),
        ("晶格響應", "+31.4% Lz", "重排收縮"),
        ("脫鈉復原", "+1.8% 復原", "+13.3% 殘留"),
    ]
    add_editorial_table(
        slide, rx, ly + Inches(0.15), rw,
        [Inches(1.26), Inches(1.57), Inches(1.57)],
        rows, t, hero_col_idx=1, row_h=Inches(0.62), font_pt=12.5,
        hero_tint_hex=hero_col,
    )

    add_vbar(slide, rx, ly + Inches(3.18), Inches(1.28), hero_col, Pt(3.2))
    add_text(slide, rx + Inches(0.22), ly + Inches(3.14), rw - Inches(0.22), Inches(1.38),
             "6F-HBC 以垂直撐開換取雙倍容量；\n6Cl-HBC 則較早鎖定於重排平台。",
             "Palatino Linotype", 18.5, c["text_primary"], True, line_spacing=1.32)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 5: Reusable Visual Assets Kit (Dark Glass vs. Light Crisp Blocks)
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_5_assets_kit(prs, key: str, t: dict):
    c = t["colors"]
    dark = is_dark_hex(c["bg"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, t, f"{t['name_zh']}｜可複製視覺素材庫（直接複製貼上使用）", "05")

    if dark:
        # Dark Atmospheric Kit: Tonal orb + Frosted Glass + Concentric White Figure Plate
        add_feathered_orb(slide, Inches(0.35), Inches(1.70), Inches(3.6),
                          c["primary"], peak_alpha=0.34)
        add_frosted_glass_card(slide, MX, Inches(2.05), Inches(3.65), Inches(2.15),
                               t, radius_cm=R_CARD_CM, tint_hex=c["primary"], highlight=True)
        add_text(slide, MX + Inches(0.24), Inches(2.28), Inches(3.15), Inches(0.40),
                 "毛玻璃主角卡片", "Palatino Linotype", 19, c["text_primary"], True)
        add_text(slide, MX + Inches(0.24), Inches(2.76), Inches(3.15), Inches(1.10),
                 "135° 半透明漸層＋單色環境柔光；僅用於深色氛圍頁與主角步驟。",
                 "Helvetica", 12.5, c["text_secondary"], line_spacing=1.32)

        # Concentric White Figure Plate specimen (for external raster white paper PNGs)
        px, py, pw, ph = MX + Inches(3.88), Inches(2.05), Inches(1.90), Inches(2.15)
        add_rounded_rect(slide, px, py, pw, ph, c["white_figure_plate"],
                         border_hex=c["border"], border_width=Pt(0.9), radius_cm=R_CARD_CM)
        add_rounded_rect(slide, px + PAD_CONCENTRIC, py + PAD_CONCENTRIC,
                         pw - 2 * PAD_CONCENTRIC, ph - 2 * PAD_CONCENTRIC,
                         "#FFFFFF", border_hex="#D0DAE5", border_width=Pt(0.6), radius_cm=R_INNER_CM)
        add_text(slide, px + Inches(0.18), py + Inches(0.32), pw - Inches(0.36), Inches(0.55),
                 "同心白底板", "Palatino Linotype", 16.5, "#14202E", True)
        add_text(slide, px + Inches(0.18), py + Inches(0.92), pw - Inches(0.36), Inches(1.00),
                 "貼入外部白底論文圖專用\nR外 = R內 + P", "Helvetica", 11.5, "#445568", line_spacing=1.35)
    else:
        # Light Architectural Kit (ZERO dirty colored orbs!): Hero Block + Secondary Tint Block
        bd = c.get("ink_hairline", c["border"]) if key == "T02_Morandi_Editorial" else None
        add_rounded_rect(slide, MX, Inches(2.05), Inches(3.65), Inches(2.15),
                         c["hero_block"], border_hex=bd, border_width=Pt(0.85), radius_cm=R_CARD_CM)
        add_text(slide, MX + Inches(0.26), Inches(2.30), Inches(3.15), Inches(0.42),
                 "主角重點色塊卡", "Palatino Linotype", 19, c["hero_block_text"], True)
        sub_hero_txt = c["hero_block_text"] if key == "T02_Morandi_Editorial" else "#C8D7E6"
        add_text(slide, MX + Inches(0.26), Inches(2.80), Inches(3.15), Inches(1.10),
                 "色塊色與文字墨水色分家：乾淨色塊搭高對比文字，整頁僅放 1 張。",
                 "Helvetica", 12.5, sub_hero_txt, line_spacing=1.35)

        add_rounded_rect(slide, MX + Inches(3.88), Inches(2.05), Inches(1.90), Inches(2.15),
                         c.get("surface_tint", c["surface"]), border_hex=c["border"],
                         border_width=Pt(0.75), radius_cm=R_CARD_CM)
        add_text(slide, MX + Inches(4.08), Inches(2.30), Inches(1.50), Inches(0.70),
                 "+31%", "Palatino Linotype", 36, c["primary"], True)
        add_text(slide, MX + Inches(4.08), Inches(3.12), Inches(1.50), Inches(0.80),
                 "次級柔底塊\n退後承載輔助指標", "Helvetica", 11.5, c["text_secondary"], line_spacing=1.35)

    # Bottom-Left: Feathered Edge Vignette Mask + Sub-Block specimen
    demo_y = Inches(4.58)
    add_rounded_rect(slide, MX, demo_y + Inches(0.08), Inches(3.65), Inches(1.34),
                     c.get("surface_elevated", c.get("surface_tint", c["surface"])),
                     border_hex=c["border"], border_width=Pt(0.9), radius_cm=R_CARD_CM)
    add_text(slide, MX + Inches(0.20), demo_y + Inches(0.34), Inches(2.05), Inches(0.82),
             "圖片毛邊漸隱遮罩\n右側無縫羽化 →", "Helvetica", 13.5, c["text_primary"], True, line_spacing=1.32)
    add_feathered_edge_mask(slide, MX + Inches(1.95), demo_y + Inches(0.04),
                            Inches(1.76), Inches(1.42), c["bg"])
    add_text(slide, MX, demo_y + Inches(1.52), Inches(3.68), Inches(0.45),
             "↑ 複製右側漸隱遮罩蓋在模擬圖邊緣消掉硬切線", "Helvetica", 10.5, c["text_muted"])

    add_rounded_rect(slide, MX + Inches(3.88), demo_y + Inches(0.08), Inches(1.90), Inches(1.34),
                     c.get("sub_block", c["surface"]), border_hex=c["border"],
                     border_width=Pt(0.75), radius_cm=R_CARD_CM)
    add_text(slide, MX + Inches(4.04), demo_y + Inches(0.36), Inches(1.58), Inches(0.80),
             "中性輔助塊\n(Sub Block)", "Helvetica", 12.5, c["text_primary"], True, PP_ALIGN.CENTER, line_spacing=1.35)
    add_text(slide, MX + Inches(3.85), demo_y + Inches(1.52), Inches(1.96), Inches(0.45),
             "背景緩衝／低干擾容器", "Helvetica", 10.5, c["text_muted"], False, PP_ALIGN.CENTER)

    # Right Column: Editorial Comparison Table + Direct Annotation Leader
    rx, rw = Inches(6.72), Inches(5.96)
    add_text(slide, rx, Inches(1.98), rw, Inches(0.36),
             "編輯風三線表（主角欄與圖表同色 · 零垂直線）",
             "Palatino Linotype", 16.0, c["text_primary"], True)

    kit_rows = [
        ("比較項目", "方案 A（主角）", "方案 B", "基準組"),
        ("核心指標", "232.5 mAh/g", "113.7 mAh/g", "31.0 mAh/g"),
        ("能量誤差", "2.84 meV", "3.77 meV", "—"),
        ("體積變化", "+31.4%", "-7.7%", "+0.4%"),
        ("綜合評估", "高容量首選", "低電位穩定", "容量不足"),
    ]
    add_editorial_table(
        slide, rx, Inches(2.42), rw,
        [Inches(1.36), Inches(1.66), Inches(1.47), Inches(1.47)],
        kit_rows, t, hero_col_idx=1, row_h=Inches(0.56), font_pt=12.0,
        hero_tint_hex=t["data_palette"][0],
    )

    cy = Inches(5.68)
    leader_col = t["data_palette"][0]
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, rx + Inches(0.10), cy + Inches(0.22), Inches(0.16), Inches(0.16))
    dot.fill.solid()
    dot.fill.fore_color.rgb = hex_to_rgb(leader_col)
    dot.line.fill.background()
    add_rule(slide, rx + Inches(0.26), cy + Inches(0.295), Inches(0.95), leader_col, Pt(1.4))
    add_rounded_rect(slide, rx + Inches(1.22), cy, Inches(4.74), Inches(0.76),
                     c["surface"], border_hex=c["border"], border_width=Pt(0.8), radius_cm=0.18)
    add_text(slide, rx + Inches(1.42), cy + Inches(0.18), Inches(4.35), Inches(0.42),
             "圖表轉折點標註組（複製圓點＋引線直指關鍵特徵）",
             "Helvetica", 12.5, c["text_primary"], True)


# ─────────────────────────────────────────────────────────────────────────────
# Slide 6: True 60-30-10 Proportion & Art-Directed Pairing Formula Reference
# ─────────────────────────────────────────────────────────────────────────────
def build_slide_6_palette_guide(prs, key: str, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    base_muted = t.get("baseline_muted", "#9AA5B1")
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, t, f"{t['name_zh']}｜選色想法、真實 60-30-10 與色塊／文字分工", "06")

    # Show Pairing Formula explicitly
    add_text(slide, MX, Inches(1.66), CONTENT_W, Inches(0.36),
             f"選色公式：{t['pairing_formula']}",
             "Helvetica", 13.5, c["primary"], True)

    # True 60-30-10 proportion bar: 60% bg, 30% neutral/tonal surface, 10% hero block/focus
    bar_y, bar_h = Inches(2.14), Inches(0.56)
    w60, w30, w10 = CONTENT_W * 0.62, CONTENT_W * 0.27, CONTENT_W * 0.11
    sw_border = c["border"]

    add_rounded_rect(slide, MX, bar_y, w60 - Inches(0.08), bar_h, c["bg"],
                     border_hex=sw_border, border_width=Pt(1.0), radius_cm=0.20)
    add_text(slide, MX + Inches(0.18), bar_y + Inches(0.14), w60 - Inches(0.4), Inches(0.30),
             f"60–75%  底色畫布  {c['bg']}", "Helvetica", 12.5, c["text_secondary"], True)

    struct_hex = c.get("surface_tint", c["surface"])
    add_rounded_rect(slide, MX + w60, bar_y, w30 - Inches(0.08), bar_h, struct_hex,
                     border_hex=sw_border, border_width=Pt(1.0), radius_cm=0.20)
    add_text(slide, MX + w60, bar_y + Inches(0.14), w30 - Inches(0.08), Inches(0.30),
             f"20–30%  結構底塊  {struct_hex}", "Helvetica", 11.5, c["text_primary"], True, PP_ALIGN.CENTER)

    add_rounded_rect(slide, MX + w60 + w30, bar_y, w10, bar_h, c["hero_block"],
                     border_hex=sw_border, border_width=Pt(0.8), radius_cm=0.20)
    add_text(slide, MX + w60 + w30, bar_y + Inches(0.14), w10, Inches(0.30),
             "≤10%", "Helvetica", 11.5, c["hero_block_text"], True, PP_ALIGN.CENTER)

    # Swatch row: clearly separated Surface/Blocks vs Ink vs Focal
    roles = [
        ("bg", "底色"),
        ("surface", "卡片"),
        ("surface_elevated" if "surface_elevated" in c else "surface_tint", "次色塊"),
        ("hero_block", "主角色塊"),
        ("border", "細線"),
        ("text_primary", "主文字"),
        ("text_secondary", "次文字"),
        ("primary", "主錨點"),
        ("accent", "高光/焦點"),
    ]
    sw_y, sw_w, sw_h, sw_gap = Inches(3.04), Inches(1.20), Inches(0.92), Inches(0.15)
    for i, (rk, rzh) in enumerate(roles):
        x = MX + i * (sw_w + sw_gap)
        add_rounded_rect(slide, x, sw_y, sw_w, sw_h, c[rk],
                         border_hex=sw_border, border_width=Pt(0.8), radius_cm=0.22)
        add_text(slide, x, sw_y + sw_h + Inches(0.08), sw_w, Inches(0.55),
                 f"{rzh}\n{c[rk]}", "Helvetica", 10, c["text_primary"], False, PP_ALIGN.CENTER)

    bot_y = Inches(5.06)
    add_rule(slide, MX, bot_y - Inches(0.18), CONTENT_W, c["border"], Pt(0.75))
    chart_swatches = [
        (dp[0], "圖表主角"),
        (dp[1], "雙主角對決"),
        (base_muted, "基準虛線"),
        (dp[2], "第3組"),
        (dp[3], "第4組"),
    ]
    for j, (dhex, dlbl) in enumerate(chart_swatches):
        dx = MX + j * Inches(1.12)
        add_rounded_rect(slide, dx, bot_y + Inches(0.10), Inches(0.76), Inches(0.76),
                         dhex, border_hex=sw_border, border_width=Pt(0.6), radius_cm=0.95)
        add_text(slide, dx - Inches(0.10), bot_y + Inches(0.92), Inches(0.96), Inches(0.46),
                 f"{dlbl}\n{dhex}", "Helvetica", 9.2, c["text_muted"], False, PP_ALIGN.CENTER)

    sibling = t.get("sibling_theme")
    sib_note = f"同色系深淺呼吸配對：{sibling}" if sibling else "單一母色系鎖定（不跨色系混搭）"
    add_text(slide, Inches(6.65), bot_y + Inches(0.08), Inches(6.0), Inches(0.42),
             "Palatino Linotype  +  PingFang TC", "Palatino Linotype", 21, c["text_primary"], True)
    add_text(slide, Inches(6.65), bot_y + Inches(0.56), Inches(6.0), Inches(0.86),
             f"{sib_note}\n適用：{'、'.join(t['recommended_pages'][:4])}",
             "Helvetica", 12.2, c["text_secondary"], line_spacing=1.40)


# ─────────────────────────────────────────────────────────────────────────────
# Dedicated T06 Builder: SpaceX Dark Focus Control × NVIDIA Bento Grid Keynote
# ─────────────────────────────────────────────────────────────────────────────
MONO = "Menlo"
SANS = "Helvetica Neue"


def _t06_hud_header(slide, t: dict, hud_tag: str, title: str, page_num: str):
    c = t["colors"]
    set_slide_bg(slide, c["bg"])
    add_text(slide, MX, MY, Inches(8.0), Inches(0.26),
             hud_tag, MONO, 10.5, c["primary"], True)
    add_text(slide, MX, MY + Inches(0.30), CONTENT_W, Inches(0.82),
             title, SANS, 27, c["text_primary"], True, line_spacing=1.12)
    add_rule(slide, MX, MY + Inches(1.18), CONTENT_W, c["border"], Pt(0.75))
    add_text(slide, Inches(11.8), Inches(7.08), Inches(0.88), Inches(0.26),
             page_num, MONO, 10.5, c["text_muted"], False, PP_ALIGN.RIGHT)


def build_t06_deck(prs, t: dict):
    c = t["colors"]
    base_muted = t.get("baseline_muted", "#525B68")

    # ── Slide 1: SpaceX Dark Mode Focus Cover ──
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s1, c["bg"])
    add_feathered_orb(s1, Inches(7.6), Inches(1.6), Inches(6.6), c["primary"], peak_alpha=0.18)

    add_rule(s1, MX, Inches(1.38), Inches(0.65), c["primary"], Pt(2.5))
    add_text(s1, MX, Inches(1.56), Inches(9.0), Inches(0.30),
             "TECHNICAL BRIEFING  //  ATOMISTIC STORAGE ARCHITECTURE",
             MONO, 11, c["primary"], True)
    add_text(s1, MX, Inches(2.02), Inches(11.0), Inches(1.90),
             "Halogenated Nanographene\nAnode Mechanisms",
             SANS, 48, c["text_primary"], True, line_spacing=1.08)
    add_text(s1, MX, Inches(4.08), Inches(9.0), Inches(0.55),
             "以機器學習勢能場與開放系統模擬解析高載量儲鈉機制",
             SANS, 17, c["text_secondary"])

    add_rule(s1, MX, Inches(5.96), CONTENT_W, c["border"], Pt(0.75))
    add_text(s1, MX, Inches(6.14), Inches(5.5), Inches(0.45),
             "JEFF CHEN  ·  NTU IAM / ACADEMIA SINICA",
             MONO, 11, c["text_muted"])
    add_text(s1, Inches(6.8), Inches(6.14), Inches(5.88), Inches(0.45),
             "N = 1,920 ATOMS   |   T = 300 K   |   μ = -0.18 eV",
             MONO, 11, c["text_secondary"], False, PP_ALIGN.RIGHT)

    # ── Slide 2: NVIDIA Asymmetric Bento Grid (5 varied-size tiles) ──
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    _t06_hud_header(
        s2, t,
        "01 // PERFORMANCE TELEMETRY  ·  BENTO GRID",
        "邊緣氟化帶來 2× 高潛勢容量，同時維持近乎完全的脫鈉復原",
        "02",
    )
    g = Inches(0.22)
    y0 = Inches(1.88)

    hw, hh = Inches(5.25), Inches(4.88)
    add_rounded_rect(s2, MX, y0, hw, hh, c["surface"], border_hex=c["primary"],
                     border_width=Pt(1.0), radius_cm=R_CARD_CM)
    add_feathered_orb(s2, MX + Inches(1.5), y0 + Inches(1.2), Inches(3.8), c["primary"], peak_alpha=0.16)
    add_text(s2, MX + Inches(0.32), y0 + Inches(0.30), hw - Inches(0.64), Inches(0.28),
             "PEAK CAPACITY  //  6F-HBC", MONO, 11, c["primary"], True)
    add_text(s2, MX + Inches(0.32), y0 + Inches(1.15), hw - Inches(0.64), Inches(1.65),
             "~230", SANS, 92, c["text_primary"], True, line_spacing=1.0)
    add_text(s2, MX + Inches(0.32), y0 + Inches(2.90), hw - Inches(0.64), Inches(0.38),
             "mAh g⁻¹   (2.1× vs. 6Cl-HBC)", MONO, 15, c["primary"], True)
    add_rule(s2, MX + Inches(0.32), y0 + Inches(3.75), hw - Inches(0.64), c["border"], Pt(0.75))
    add_text(s2, MX + Inches(0.32), y0 + Inches(3.96), hw - Inches(0.64), Inches(0.65),
             "μ = -0.18 eV · 1,000 GCMC loops\n6Cl-HBC plateau = ~110 mAh g⁻¹",
             MONO, 11.5, c["text_secondary"], line_spacing=1.35)

    rx = MX + hw + g
    rw_total = CONTENT_W - hw - g
    top_h = Inches(2.33)
    bot_h = hh - top_h - g
    w_r1 = Inches(3.55)
    w_r2 = rw_total - w_r1 - g
    w_b1 = Inches(2.90)
    w_b2 = rw_total - w_b1 - g

    bento_tiles = [
        (rx, y0, w_r1, top_h, "FORCE ACCURACY", "0.115", "eV/Å  (R² = 0.984)", c["text_primary"]),
        (rx + w_r1 + g, y0, w_r2, top_h, "MAX EXPANSION", "+31.4%", "Lz axis · 6F-HBC", c["primary"]),
        (rx, y0 + top_h + g, w_b1, bot_h, "DFT DATASET", "6,112", "frames trained", c["text_primary"]),
        (rx + w_b1 + g, y0 + top_h + g, w_b2, bot_h, "AFTER NA REMOVAL", "+1.8%", "6F-HBC residual  (vs. +13.3% 6Cl)", c["text_primary"]),
    ]
    for tx, ty, tw, th, lbl, val, sub, val_col in bento_tiles:
        add_rounded_rect(s2, tx, ty, tw, th, c["surface"], border_hex=c["border"],
                         border_width=Pt(0.9), radius_cm=R_CARD_CM)
        add_text(s2, tx + Inches(0.26), ty + Inches(0.24), tw - Inches(0.52), Inches(0.26),
                 lbl, MONO, 10.5, c["text_muted"], True)
        add_text(s2, tx + Inches(0.26), ty + Inches(0.68), tw - Inches(0.52), Inches(0.90),
                 val, SANS, 44, val_col, True, line_spacing=1.0)
        add_text(s2, tx + Inches(0.26), ty + th - Inches(0.52), tw - Inches(0.52), Inches(0.32),
                 sub, MONO, 11.5, c["text_secondary"])

    # ── Slide 3: SpaceX HUD Pipeline Architecture ──
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(s3, c["bg"])
    add_feathered_orb(s3, Inches(8.6), Inches(1.4), Inches(5.2), c["primary"], peak_alpha=0.14)
    add_text(s3, Inches(11.8), Inches(7.08), Inches(0.88), Inches(0.26),
             "03", MONO, 10.5, c["text_muted"], False, PP_ALIGN.RIGHT)

    add_text(s3, MX, MY + Inches(0.20), Inches(4.5), Inches(0.28),
             "02 // ARCHITECTURE PIPELINE", MONO, 11, c["primary"], True)
    add_text(s3, MX, MY + Inches(0.60), Inches(4.6), Inches(2.05),
             "補入短程排斥，\n確保高載量模擬\n零非物理重疊",
             SANS, 34, c["text_primary"], True, line_spacing=1.16)
    add_rule(s3, MX, Inches(4.30), Inches(4.2), c["border"], Pt(0.75))
    add_text(s3, MX, Inches(4.52), Inches(4.4), Inches(0.68),
             "1,200+", SANS, 42, c["primary"], True)
    add_text(s3, MX, Inches(5.26), Inches(4.4), Inches(0.85),
             "SHORT-RANGE REPULSION FRAMES ADDED\n消除 Na–Na 近距崩潰，達成千原子穩定 GCMC",
             MONO, 11, c["text_secondary"], line_spacing=1.45)

    rx3, rw3, ch3, gap3 = Inches(5.75), Inches(6.93), Inches(1.72), Inches(0.26)
    stages = [
        ("STAGE_01  //  VASP DFT", "第一原理能量與受力訓練集",
         "6,112 configurations · lattice scaling 0.9–1.1 · close-contact scan", True),
        ("STAGE_02  //  DEEPMD-KIT", "Se_e2_a 機器學習勢能場",
         "rcut = 8.0 Å · 3M steps · Energy RMSE = 3.77 meV/atom", False),
        ("STAGE_03  //  LAMMPS HYBRID", "開放系統 GCMC + NPT 弛豫",
         "1,000 cycles @ 300 K · tracks capacity, energy & Lz strain", False),
    ]
    for idx, (tag, head, spec, is_hi) in enumerate(stages):
        y = Inches(0.82) + idx * (ch3 + gap3)
        add_rounded_rect(s3, rx3, y, rw3, ch3,
                         c["surface_elevated"] if is_hi else c["surface"],
                         border_hex=c["primary"] if is_hi else c["border"],
                         border_width=Pt(1.0 if is_hi else 0.8), radius_cm=R_CARD_CM)
        add_text(s3, rx3 + Inches(0.30), y + Inches(0.24), rw3 - Inches(0.60), Inches(0.26),
                 tag, MONO, 10.5, c["primary"] if is_hi else c["text_muted"], True)
        add_text(s3, rx3 + Inches(0.30), y + Inches(0.56), rw3 - Inches(0.60), Inches(0.42),
                 head, SANS, 20, c["text_primary"], True)
        add_text(s3, rx3 + Inches(0.30), y + Inches(1.12), rw3 - Inches(0.60), Inches(0.34),
                 spec, MONO, 11.5, c["text_secondary"])

    # ── Slide 4: Direct-Narrative Dark Chart (Seamless transparent plot + single hero lit) ──
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    _t06_hud_header(
        s4, t,
        "03 // CAPACITY EVOLUTION  ·  μ = -0.18 eV",
        "6F-HBC 持續爬升至 ~230 mAh g⁻¹；6Cl-HBC 於 200 迴圈即鎖定",
        "04",
    )
    lx, ly, lw, lh = MX, Inches(1.88), Inches(7.30), Inches(4.85)
    chart_data = CategoryChartData()
    chart_data.categories = ["0", "200", "400", "600", "800", "1000"]
    chart_data.add_series("6F-HBC", (0, 88, 148, 212, 224, 232))
    chart_data.add_series("6Cl-HBC", (0, 108, 114, 110, 113, 112))
    chart_data.add_series("Pure HBC", (0, 26, 30, 31, 30, 32))

    cf = s4.shapes.add_chart(XL_CHART_TYPE.LINE, lx, ly, lw, lh, chart_data)
    ch = cf.chart
    style_transparent_chart(ch, c["border"], c["border"])
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.TOP
    ch.legend.include_in_layout = False
    ch.legend.font.name = MONO
    ch.legend.font.size = Pt(11)
    ch.legend.font.color.rgb = hex_to_rgb(c["text_primary"])

    for s_idx, (col, w, dash) in enumerate([
        (c["primary"], Pt(3.5), None),
        ("#94A3B8", Pt(2.1), None),
        (base_muted, Pt(1.4), MSO_LINE_DASH_STYLE.DASH),
    ]):
        ser = ch.plots[0].series[s_idx]
        ser.format.line.color.rgb = hex_to_rgb(col)
        ser.format.line.width = w
        if dash is not None:
            ser.format.line.dash_style = dash

    for axis in (ch.category_axis, ch.value_axis):
        axis.tick_labels.font.name = MONO
        axis.tick_labels.font.size = Pt(10)
        axis.tick_labels.font.color.rgb = hex_to_rgb(c["text_muted"])

    rx4, rw4 = Inches(8.35), Inches(4.33)
    add_editorial_table(
        s4, rx4, ly + Inches(0.25), rw4,
        [Inches(1.23), Inches(1.55), Inches(1.55)],
        [
            ("METRIC", "6F-HBC", "6Cl-HBC"),
            ("Peak Cap.", "232 mAh/g", "114 mAh/g"),
            ("Lz Strain", "+31.4%", "Contract"),
            ("Recovery", "+1.8%", "+13.3% XY"),
        ],
        t, hero_col_idx=1, row_h=Inches(0.58), font_pt=12.5,
        hero_tint_hex=c["primary"],
    )
    add_vbar(s4, rx4, ly + Inches(3.25), Inches(1.20), c["primary"], Pt(3.0))
    add_text(s4, rx4 + Inches(0.22), ly + Inches(3.22), rw4 - Inches(0.22), Inches(1.28),
             "次要曲線退回冷銀灰，\n只點亮唯一主角數據。",
             SANS, 19, c["text_primary"], True, line_spacing=1.32)

    # ── Slide 5: Reusable Hardcore Tech Assets Kit ──
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    _t06_hud_header(
        s5, t,
        "04 // REUSABLE HARDCORE TECH ASSETS KIT",
        "可複製元件：Bento 卡片 · 15% 微光暈 · HUD 標註 · 暗底規格表",
        "05",
    )
    ay = Inches(1.92)
    add_feathered_orb(s5, MX + Inches(0.2), ay + Inches(0.1), Inches(2.8), c["primary"], peak_alpha=0.18)
    add_rounded_rect(s5, MX, ay, Inches(3.75), Inches(2.25), c["surface"],
                     border_hex=c["primary"], border_width=Pt(1.0), radius_cm=R_CARD_CM)
    add_text(s5, MX + Inches(0.24), ay + Inches(0.22), Inches(3.2), Inches(0.26),
             "BENTO HERO TILE  //  1PX RIM", MONO, 10, c["primary"], True)
    add_text(s5, MX + Inches(0.24), ay + Inches(0.64), Inches(3.2), Inches(0.82),
             "10×", SANS, 48, c["text_primary"], True)
    add_text(s5, MX + Inches(0.24), ay + Inches(1.62), Inches(3.2), Inches(0.32),
             "Throughput speedup vs. baseline", MONO, 11, c["text_secondary"])

    add_frosted_glass_card(s5, MX + Inches(4.05), ay, Inches(3.75), Inches(2.25), t, radius_cm=R_CARD_CM)
    add_text(s5, MX + Inches(4.29), ay + Inches(0.24), Inches(3.2), Inches(0.28),
             "FROSTED GLASS MODULE", MONO, 10, c["primary"], True)
    add_text(s5, MX + Inches(4.29), ay + Inches(0.68), Inches(3.2), Inches(1.20),
             "135° 半透明漸層＋1px 微亮邊\n適合疊在 3D 模型或微光暈之上",
             SANS, 14, c["text_secondary"], line_spacing=1.40)

    hx = MX + Inches(8.10)
    add_rule(s5, hx, ay + Inches(0.15), Inches(3.93), c["primary"], Pt(1.5))
    add_text(s5, hx, ay + Inches(0.32), Inches(3.93), Inches(0.28),
             "HUD CALLOUT  //  SPACEX STYLE", MONO, 10.5, c["primary"], True)
    add_text(s5, hx, ay + Inches(0.70), Inches(3.93), Inches(0.85),
             "ALT  408 KM  ·  VEL  7.66 KM/S\n無外框、純 Hairline ＋ 等寬字體",
             MONO, 12.5, c["text_primary"], line_spacing=1.45)
    add_rule(s5, hx, ay + Inches(1.70), Inches(3.93), c["border"], Pt(0.75))

    by = Inches(4.55)
    add_editorial_table(
        s5, MX, by, Inches(7.1),
        [Inches(2.4), Inches(2.5), Inches(2.2)],
        [
            ("SPECIFICATION", "GEN-2 (HERO)", "GEN-1"),
            ("Latency", "1.4 ms", "14.2 ms"),
            ("Memory BW", "3.2 TB/s", "1.6 TB/s"),
        ],
        t, hero_col_idx=1, row_h=Inches(0.56), font_pt=12.5,
        hero_tint_hex=c["primary"],
    )
    add_feathered_orb(s5, Inches(8.6), by - Inches(0.15), Inches(2.3), c["primary"], peak_alpha=0.22)
    add_text(s5, Inches(8.15), by + Inches(1.85), Inches(4.5), Inches(0.32),
             "SUBTLE DEPTH GLOW (15–20% ALPHA · 勿過亮)", MONO, 10, c["text_muted"], False, PP_ALIGN.CENTER)

    # ── Slide 6: 70/20/10 Hardcore Palette & 3 Single-Accent Swaps ──
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    _t06_hud_header(
        s6, t,
        "05 // 70 · 20 · 10 COLOR SYSTEM & SINGLE-ACCENT SWAPS",
        "硬核科技風｜70 / 20 / 10 比例與單一強調色替換",
        "06",
    )
    bar_y, bar_h = Inches(1.98), Inches(0.58)
    w70, w20, w10 = CONTENT_W * 0.68, CONTENT_W * 0.21, CONTENT_W * 0.11
    add_rounded_rect(s6, MX, bar_y, w70 - Inches(0.08), bar_h, c["bg"],
                     border_hex=c["border"], border_width=Pt(1.0), radius_cm=0.20)
    add_text(s6, MX + Inches(0.20), bar_y + Inches(0.14), w70 - Inches(0.4), Inches(0.30),
             "70%  #0B0D10  (Deep Charcoal Base)", MONO, 12, c["text_secondary"], True)

    add_rounded_rect(s6, MX + w70, bar_y, w20 - Inches(0.08), bar_h, c["surface"],
                     border_hex=c["border"], border_width=Pt(1.0), radius_cm=0.20)
    add_text(s6, MX + w70, bar_y + Inches(0.14), w20 - Inches(0.08), Inches(0.30),
             "20%  #14171C", MONO, 11.5, c["text_primary"], True, PP_ALIGN.CENTER)

    add_rounded_rect(s6, MX + w70 + w20, bar_y, w10, bar_h, c["primary"], radius_cm=0.20)
    add_text(s6, MX + w70 + w20, bar_y + Inches(0.14), w10, Inches(0.30),
             "10%", MONO, 11.5, "#0B0D10", True, PP_ALIGN.CENTER)

    sy = Inches(3.05)
    add_text(s6, MX, sy, CONTENT_W, Inches(0.28),
             "SINGLE-ACCENT OPTIONS（整份簡報只挑其中一個高明度亮色，絕不混用成電競風）",
             MONO, 11, c["text_muted"], True)
    swaps = [
        ("#00D2FF", "TECH CYAN  //  科技藍（本範本預設）", "適用：AI / 模擬 / 系統架構 / 計算材料"),
        ("#76B900", "COMPUTE GREEN  //  運算綠", "適用：GPU / 效能倍數 / 硬體晶片發表"),
        ("#FF5500", "AEROSPACE ORANGE  //  航太推進橘", "適用：熱流 / 機構工程 / 航太與物理突破"),
    ]
    sw_w = Inches(3.82)
    for idx, (hx_col, name, use) in enumerate(swaps):
        x = MX + idx * (sw_w + Inches(0.28))
        y = sy + Inches(0.42)
        add_rounded_rect(s6, x, y, sw_w, Inches(1.48), c["surface"],
                         border_hex=hx_col if idx == 0 else c["border"], border_width=Pt(1.0), radius_cm=R_CARD_CM)
        add_rounded_rect(s6, x + Inches(0.24), y + Inches(0.24), Inches(0.55), Inches(0.55), hx_col, radius_cm=0.18)
        add_text(s6, x + Inches(0.95), y + Inches(0.24), sw_w - Inches(1.15), Inches(0.28),
                 hx_col, MONO, 15, hx_col, True)
        add_text(s6, x + Inches(0.95), y + Inches(0.56), sw_w - Inches(1.15), Inches(0.28),
                 name, SANS, 11.5, c["text_primary"], True)
        add_text(s6, x + Inches(0.24), y + Inches(1.02), sw_w - Inches(0.48), Inches(0.32),
                 use, SANS, 12, c["text_secondary"])

    add_rule(s6, MX, Inches(5.32), CONTENT_W, c["border"], Pt(0.75))
    add_text(s6, MX, Inches(5.54), Inches(5.8), Inches(0.45),
             "Helvetica Neue  +  PingFang TC", SANS, 22, c["text_primary"], True)
    add_text(s6, MX, Inches(6.08), Inches(5.8), Inches(0.45),
             "Menlo / JetBrains Mono  —  0123456789  mAh g⁻¹  eV/Å", MONO, 13.5, c["primary"])
    add_text(s6, Inches(6.85), Inches(5.58), Inches(5.8), Inches(0.90),
             "SpaceX：純黑＋極細線＋HUD 等寬標註\nNVIDIA：#0B0D10＋Bento Grid＋單一 10% 強調色",
             SANS, 13.5, c["text_secondary"], line_spacing=1.45)


def main():
    export_pdf = "--no-pdf" not in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    themes = data["themes"]

    for key, fname in FILE_NAMES.items():
        t = themes[key]
        prs = Presentation()
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H

        if key == "T06_Hardcore_Tech":
            build_t06_deck(prs, t)
        else:
            build_slide_1_cover(prs, key, t)
            build_slide_2_focal_statement(prs, key, t)
            build_slide_3_asymmetric_workflow(prs, key, t)
            build_slide_4_data_hero(prs, key, t)
            build_slide_5_assets_kit(prs, key, t)
            build_slide_6_palette_guide(prs, key, t)

        out_path = OUT_DIR / fname
        prs.save(str(out_path))
        print(f"Saved {out_path.name} ({len(prs.slides)} slides)")
        if export_pdf:
            try:
                pdf_path = export_pptx_to_pdf(out_path)
                print(f"Exported {pdf_path.name} ({pdf_path.stat().st_size / 1024:.1f} KB)")
            except Exception as exc:
                print(f"[WARN] PDF export skipped for {out_path.name}: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
