"""
Generate a native editable PPTX with:
- 4 theme color swatch pages (T01–T04), each showing all color roles + data palette
- 4 slide mockup pages recreating the Phase 2 previews as editable PowerPoint shapes

Output: palettes/Color_Swatches.pptx
"""

import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

ROOT = Path(__file__).resolve().parents[1]
THEMES_PATH = ROOT / "palettes" / "themes.json"
OUT_PATH = ROOT / "palettes" / "Color_Swatches.pptx"

# Standard 16:9
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
MX = Cm(1.52)  # ~0.6 in margin
MY = Cm(1.02)  # ~0.4 in margin
R_CARD = Cm(0.30)


def hex_to_rgb(h: str) -> RGBColor:
    h = h.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def add_rounded_rect(slide, left, top, width, height, fill_hex, border_hex=None,
                     border_width=Pt(1), corner_size=None):
    """Add a rounded rectangle shape."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = hex_to_rgb(fill_hex)
    if border_hex:
        shape.line.color.rgb = hex_to_rgb(border_hex)
        shape.line.width = border_width
    else:
        shape.line.fill.background()
    # Adjust corner rounding (0-1 range, 0.05 ≈ subtle)
    if corner_size is not None:
        shape.adjustments[0] = corner_size
    else:
        shape.adjustments[0] = 0.04
    return shape


def _set_ea_font(paragraph, ea_font: str = "PingFang TC"):
    """Set East Asian font (a:ea) alongside Latin font so CJK text uses PingFang TC."""
    rPr = paragraph.font._element
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = parse_xml(f'<a:ea xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{ea_font}"/>')
        rPr.append(ea)
    else:
        ea.set("typeface", ea_font)


def add_text_box(slide, left, top, width, height, text, font_name="Helvetica",
                 font_size=14, color_hex="#000000", bold=False, alignment=PP_ALIGN.LEFT,
                 anchor=MSO_ANCHOR.TOP, ea_font="PingFang TC"):
    """Add a simple text box with explicit Latin and East Asian (CJK) font."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = font_name
    p.font.size = Pt(font_size)
    p.font.color.rgb = hex_to_rgb(color_hex)
    p.font.bold = bold
    p.alignment = alignment
    _set_ea_font(p, ea_font)
    return txBox


def add_swatch_page(prs, theme_key, theme_data):
    """Create a color swatch page for one theme."""
    c = theme_data["colors"]
    dp = theme_data["data_palette"]
    name_zh = theme_data["name_zh"]
    name_en = theme_data["name_en"]

    # Determine if dark theme
    bg_hex = c["bg"]
    is_dark = sum(int(bg_hex.lstrip("#")[i:i+2], 16) for i in (0, 2, 4)) < 384

    slide_layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(slide_layout)

    # Background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(bg_hex)

    text_color = c["text_primary"]
    sub_color = c.get("text_secondary", text_color)
    muted_color = c.get("text_muted", sub_color)

    # ── Title area ──
    add_text_box(slide, MX, MY, Inches(10), Inches(0.6),
                 f"{name_zh}  {name_en}",
                 font_name="Palatino Linotype", font_size=28,
                 color_hex=text_color, bold=True)

    add_text_box(slide, MX, MY + Inches(0.65), Inches(10), Inches(0.35),
                 f"Theme: {theme_key}  |  13.333 × 7.5 in  |  R = 0.30 cm  |  Title: Palatino Linotype + PingFang TC  |  Body: Helvetica + PingFang TC",
                 font_name="Helvetica", font_size=11,
                 color_hex=muted_color)

    # ── Horizontal rule ──
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, MX, MY + Inches(1.1), Inches(12), Pt(1.5)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = hex_to_rgb(c.get("border", "#CCCCCC"))
    line.line.fill.background()

    # ── Color role swatches (main row) ──
    color_roles = [
        ("bg", "背景"),
        ("surface", "卡片"),
    ]
    # Add conditional surface variants
    if "surface_elevated" in c:
        color_roles.append(("surface_elevated", "浮起層"))
    if "surface_tint" in c:
        color_roles.append(("surface_tint", "底塊"))
    color_roles += [
        ("border", "框線"),
        ("text_primary", "主文字"),
        ("text_secondary", "次文字"),
        ("text_muted", "輔助字"),
        ("primary", "主色"),
        ("secondary", "輔色"),
        ("accent", "強調色"),
    ]
    if "white_figure_plate" in c:
        color_roles.append(("white_figure_plate", "白圖底板"))

    swatch_w = Cm(2.4)
    swatch_h = Cm(2.4)
    label_h = Cm(1.6)
    gap = Cm(0.35)
    start_y = MY + Inches(1.4)
    start_x = MX

    # Section label
    add_text_box(slide, MX, start_y - Inches(0.35), Inches(4), Inches(0.3),
                 "色彩角色 Color Roles",
                 font_name="Helvetica", font_size=14,
                 color_hex=c["primary"], bold=True)

    for i, (role_key, role_zh) in enumerate(color_roles):
        if role_key not in c:
            continue
        col = i % 12
        row = i // 12
        x = start_x + col * (swatch_w + gap)
        y = start_y + row * (swatch_h + label_h + gap)

        hex_val = c[role_key]

        # Swatch rect
        swatch_border = "#FFFFFF" if is_dark else "#D0D0D0"
        sw = add_rounded_rect(slide, x, y, swatch_w, swatch_h,
                              hex_val, border_hex=swatch_border, corner_size=0.12)

        # Label below swatch
        label_color = text_color
        add_text_box(slide, x, y + swatch_h + Cm(0.1), swatch_w, label_h,
                     f"{role_zh}\n{role_key}\n{hex_val}",
                     font_name="Helvetica", font_size=9,
                     color_hex=label_color)

    # ── Data palette row ──
    data_y = start_y + Cm(6.5)
    add_text_box(slide, MX, data_y - Inches(0.35), Inches(4), Inches(0.3),
                 "數據色序列 Data Palette（色覺友善）",
                 font_name="Helvetica", font_size=14,
                 color_hex=c["primary"], bold=True)

    dot_w = Cm(2.0)
    dot_h = Cm(2.0)
    for j, dp_hex in enumerate(dp):
        x = MX + j * (dot_w + gap)
        sw = add_rounded_rect(slide, x, data_y, dot_w, dot_h,
                              dp_hex, border_hex="#FFFFFF" if is_dark else "#D0D0D0",
                              corner_size=0.5)  # Circle-ish
        add_text_box(slide, x, data_y + dot_h + Cm(0.1), dot_w, Cm(0.8),
                     dp_hex, font_name="Helvetica", font_size=9,
                     color_hex=text_color)

    # ── Usage note at bottom ──
    add_text_box(slide, MX, Inches(6.9), Inches(12), Inches(0.4),
                 f"適用頁面：{'、'.join(theme_data['recommended_pages'])}",
                 font_name="Helvetica", font_size=11,
                 color_hex=muted_color)


def add_slide_mockup(prs, theme_key, theme_data):
    """Create a slide mockup page demonstrating the theme with real research content."""
    c = theme_data["colors"]
    dp = theme_data["data_palette"]
    name_zh = theme_data["name_zh"]

    slide_layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(slide_layout)

    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(c["bg"])

    text_color = c["text_primary"]
    sub_color = c.get("text_secondary", text_color)
    muted_color = c.get("text_muted", sub_color)
    border_hex = c.get("border", "#CCCCCC")

    if theme_key == "T01_Cold_Dark_Tech":
        _build_t01_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex)
    elif theme_key == "T02_Morandi_Editorial":
        _build_t02_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex)
    elif theme_key == "T03_Swiss_Academic":
        _build_t03_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex)
    elif theme_key == "T04_Engineering_Slate":
        _build_t04_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex)
    elif theme_key == "T05_Glassmorphic_Teal":
        _build_t05_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex)

    # Footer
    add_text_box(slide, MX, Inches(7.1), Inches(5), Inches(0.3),
                 f"{name_zh} | 13.333 × 7.5 in | R = 0.30 cm",
                 font_name="Helvetica", font_size=10,
                 color_hex=muted_color)


def _add_badge(slide, x, y, text, primary_hex, body_color, w=Inches(1.2)):
    """Add a section badge pill."""
    badge = add_rounded_rect(slide, x, y, w, Inches(0.32), primary_hex + "22",
                             border_hex=primary_hex, corner_size=0.5)
    badge.fill.solid()
    badge.fill.fore_color.rgb = hex_to_rgb(primary_hex)
    # Set 15% opacity by making it lighter
    r, g, b = badge.fill.fore_color.rgb
    badge.fill.fore_color.rgb = RGBColor(
        min(255, r + int((255 - r) * 0.85)),
        min(255, g + int((255 - g) * 0.85)),
        min(255, b + int((255 - b) * 0.85)),
    )
    add_text_box(slide, x, y + Inches(0.04), w, Inches(0.28), text,
                 font_name="Helvetica", font_size=11, color_hex=primary_hex,
                 bold=True, alignment=PP_ALIGN.CENTER)


def _add_chrome(slide, c, section, title, subtitle, page_num):
    """Add standard slide chrome: badge, title, subtitle, rule, page number."""
    _add_badge(slide, MX, MY, section, c["primary"], c["text_primary"],
               w=Inches(1.3))

    add_text_box(slide, MX, MY + Inches(0.5), Inches(11.5), Inches(0.6),
                 title, font_name="Palatino Linotype", font_size=28,
                 color_hex=c["text_primary"], bold=True)

    add_text_box(slide, MX, MY + Inches(1.1), Inches(11.5), Inches(0.35),
                 subtitle, font_name="Helvetica", font_size=16,
                 color_hex=c.get("text_secondary", c["text_primary"]))

    # Rule line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, MX, MY + Inches(1.55), Inches(12), Pt(1.2)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = hex_to_rgb(c.get("border", "#CCCCCC"))
    line.line.fill.background()

    # Page number
    add_text_box(slide, Inches(12), Inches(7.1), Inches(1), Inches(0.3),
                 page_num, font_name="Helvetica", font_size=11,
                 color_hex=c.get("text_muted", c["text_primary"]),
                 bold=True, alignment=PP_ALIGN.RIGHT)


def _build_t01_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex):
    """T01 Cold Dark Tech – Methodology flow + validation summary."""
    _add_chrome(slide, c, "METHODOLOGY",
                "Multiscale Workflow: DFT to Open-System GCMC",
                "以機器學習勢能場串接第一原理精度與奈米石墨烯儲鈉尺度模擬", "03 / 12")

    # 3 workflow cards
    steps = [
        ("01 | DFT (VASP)", "6,112 筆訓練組態", "產生參考能量與原子受力", c["primary"]),
        ("02 | Deep Potential", "Se_e2_a | rcut = 8.0 Å", "學習 DFT 勢能面與短程排斥", c["secondary"]),
        ("03 | Hybrid GCMC / MD", "固定 μ, V, T 進行 1,000 迴圈", "同時捕捉鈉吸附與晶格膨脹", c["accent"]),
    ]
    card_w = Inches(3.7)
    card_h = Inches(1.7)
    gap = Inches(0.25)
    y_top = Inches(2.2)

    for idx, (head, line1, line2, bar_col) in enumerate(steps):
        x = MX + idx * (card_w + gap)
        card = add_rounded_rect(slide, x, y_top, card_w, card_h,
                                c["surface"], border_hex=border_hex)
        # Color bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                     x + Inches(0.2), y_top + Inches(0.2),
                                     Inches(0.5), Pt(4))
        bar.fill.solid()
        bar.fill.fore_color.rgb = hex_to_rgb(bar_col)
        bar.line.fill.background()

        add_text_box(slide, x + Inches(0.2), y_top + Inches(0.4), Inches(3.3), Inches(0.4),
                     head, "Palatino Linotype", 18, text_color, True)
        add_text_box(slide, x + Inches(0.2), y_top + Inches(0.85), Inches(3.3), Inches(0.3),
                     line1, "Helvetica", 14, bar_col, True)
        add_text_box(slide, x + Inches(0.2), y_top + Inches(1.2), Inches(3.3), Inches(0.3),
                     line2, "Helvetica", 14, sub_color)

    # Bottom left – Validation summary
    val_y = Inches(4.3)
    val_card = add_rounded_rect(slide, MX, val_y, Inches(5.8), Inches(2.8),
                                c.get("surface_elevated", c["surface"]),
                                border_hex=border_hex)
    add_text_box(slide, MX + Inches(0.3), val_y + Inches(0.2), Inches(5.2), Inches(0.4),
                 "Validation Summary", "Palatino Linotype", 20, text_color, True)
    add_text_box(slide, MX + Inches(0.3), val_y + Inches(0.75), Inches(2.5), Inches(0.5),
                 "2.84 meV/atom", "Helvetica", 28, c["primary"], True)
    add_text_box(slide, MX + Inches(0.3), val_y + Inches(1.25), Inches(2.5), Inches(0.3),
                 "Training Energy RMSE", "Helvetica", 13, sub_color)
    add_text_box(slide, MX + Inches(3.0), val_y + Inches(0.75), Inches(2.5), Inches(0.5),
                 "0.115 eV/Å", "Helvetica", 28, c["accent"], True)
    add_text_box(slide, MX + Inches(3.0), val_y + Inches(1.25), Inches(2.5), Inches(0.3),
                 "Validation Force RMSE", "Helvetica", 13, sub_color)
    add_text_box(slide, MX + Inches(0.3), val_y + Inches(1.9), Inches(5.2), Inches(0.4),
                 "關鍵價值：維持 DFT 近精度，計算尺度擴展至 1,920 原子系統。",
                 "Helvetica", 13, c["secondary"], True)

    # Bottom right – Concentric white-figure plate demo
    plate_x = MX + Inches(6.2)
    plate = add_rounded_rect(slide, plate_x, val_y, Inches(5.8), Inches(2.8),
                             c.get("white_figure_plate", "#F4F7FA"),
                             border_hex=border_hex)
    inner = add_rounded_rect(slide, plate_x + Inches(0.1), val_y + Inches(0.1),
                             Inches(5.6), Inches(2.6), "#FFFFFF",
                             border_hex="#D7E0EA", corner_size=0.03)
    add_text_box(slide, plate_x + Inches(0.25), val_y + Inches(0.2), Inches(5.2), Inches(0.3),
                 "Concentric White-Figure Plate (R_outer = R_inner + P)",
                 "Helvetica", 12, "#162333", True)
    add_text_box(slide, plate_x + Inches(0.25), val_y + Inches(0.5), Inches(5.2), Inches(0.25),
                 "白底科學圖表放入深色版時，使用淺色同心圓角底板避免補丁感",
                 "Helvetica", 11, "#4A5C70")


def _build_t02_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex):
    """T02 Morandi Editorial – Motivation + comparison cards."""
    _add_chrome(slide, c, "MOTIVATION",
                "Halogen Edge Chemistry Governs Na Storage Paths",
                "以同骨架奈米石墨烯比較 F 與 Cl 邊緣修飾對儲鈉機制之差異", "04 / 12")

    # Left narrative card
    left_w = Inches(5.0)
    left_h = Inches(4.8)
    left_y = Inches(2.2)
    left_card = add_rounded_rect(slide, MX, left_y, left_w, left_h,
                                 c["surface"], border_hex=border_hex)

    _add_badge(slide, MX + Inches(0.3), left_y + Inches(0.3),
               "核心研究問題", c["primary"], text_color, w=Inches(1.3))
    add_text_box(slide, MX + Inches(0.3), left_y + Inches(0.8), Inches(4.4), Inches(0.4),
                 "Why Edge Halogenation?", "Palatino Linotype", 22, text_color, True)

    bullets = [
        "• 鈉離子難以熱力學穩定嵌入純石墨層間",
        "• 固定碳骨架、僅替換邊緣鹵素以隔離變因",
        "• 釐清「邊緣吸附 vs. 層間嵌入」貢獻比例",
    ]
    for bi, bt in enumerate(bullets):
        add_text_box(slide, MX + Inches(0.3), left_y + Inches(1.5 + bi * 0.4),
                     Inches(4.4), Inches(0.35), bt, "Helvetica", 15, sub_color)

    # Take-home message box
    msg_y = left_y + Inches(3.0)
    msg_box = add_rounded_rect(slide, MX + Inches(0.25), msg_y,
                               Inches(4.5), Inches(1.5),
                               c.get("surface_tint", c["surface"]))
    add_text_box(slide, MX + Inches(0.45), msg_y + Inches(0.15), Inches(4.0), Inches(0.25),
                 "TAKE-HOME MESSAGE", "Helvetica", 12, c["accent"], True)
    add_text_box(slide, MX + Inches(0.45), msg_y + Inches(0.5), Inches(4.0), Inches(0.3),
                 "高容量不等於純層間嵌入：", "Helvetica", 15, text_color, True)
    add_text_box(slide, MX + Inches(0.45), msg_y + Inches(0.85), Inches(4.0), Inches(0.5),
                 "6F-HBC 隨 Lz 漸進膨脹；6Cl-HBC 則發生堆積重排並以邊緣吸附為主。",
                 "Helvetica", 14, sub_color)

    # Right comparison cards
    items = [
        ("Pure HBC", "基準無鹵素碳骨架", "建立平面芳香環與基準層間距對照組", c["secondary"]),
        ("6F-HBC", "氟化邊緣 | μ=-0.18 達 ~230 mAh/g", "高化學勢下容納更多 Na，伴隨 31% Lz 垂直膨脹", c["primary"]),
        ("6Cl-HBC", "氯化邊緣 | 約 75 mAh/g 結構重排", "低化學勢優先儲鈉，高載量時層間收縮趨於平台", c["accent"]),
    ]
    rx = MX + Inches(5.3)
    rw = Inches(6.7)
    rh = Inches(1.4)
    for i, (ttl, sub_t, desc, col) in enumerate(items):
        y = left_y + i * (rh + Inches(0.2))
        card = add_rounded_rect(slide, rx, y, rw, rh,
                                c["surface"], border_hex=border_hex)
        # Left color accent bar
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, rx, y, Inches(0.08), rh)
        bar.fill.solid()
        bar.fill.fore_color.rgb = hex_to_rgb(col)
        bar.line.fill.background()

        add_text_box(slide, rx + Inches(0.3), y + Inches(0.15), Inches(6.0), Inches(0.35),
                     ttl, "Palatino Linotype", 20, text_color, True)
        add_text_box(slide, rx + Inches(0.3), y + Inches(0.55), Inches(6.0), Inches(0.3),
                     sub_t, "Helvetica", 14, col, True)
        add_text_box(slide, rx + Inches(0.3), y + Inches(0.9), Inches(6.0), Inches(0.3),
                     desc, "Helvetica", 14, sub_color)


def _build_t03_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex):
    """T03 Swiss Academic – Results with chart area + comparison table."""
    _add_chrome(slide, c, "RESULTS",
                "6F-HBC and 6Cl-HBC Follow Divergent High-Loading Paths",
                "白底科學圖表直接融入版面，消除補丁感並保留清晰座標軸與數據比較", "08 / 12")

    # Left – chart placeholder card
    chart_x = MX
    chart_y = Inches(2.2)
    chart_w = Inches(6.2)
    chart_h = Inches(4.8)
    chart_card = add_rounded_rect(slide, chart_x, chart_y, chart_w, chart_h,
                                  c["surface"], border_hex=border_hex)
    add_text_box(slide, chart_x + Inches(0.25), chart_y + Inches(0.2),
                 Inches(5.5), Inches(0.35),
                 "Capacity vs. GCMC Loop (μ = -0.18 eV)",
                 "Palatino Linotype", 18, text_color, True)

    # Inner white rect (simulates chart area)
    inner_chart = add_rounded_rect(slide, chart_x + Inches(0.25), chart_y + Inches(0.65),
                                   Inches(5.7), Inches(3.5), "#FFFFFF",
                                   border_hex=border_hex, corner_size=0.03)

    # Placeholder text in chart area
    add_text_box(slide, chart_x + Inches(1.5), chart_y + Inches(1.6),
                 Inches(3.0), Inches(0.5),
                 "[ 在此貼入 Matplotlib / VASP 圖表 ]",
                 "Helvetica", 16, "#94A3B8", alignment=PP_ALIGN.CENTER)

    add_text_box(slide, chart_x + Inches(0.25), chart_y + Inches(4.3),
                 Inches(5.7), Inches(0.35),
                 "圖說：於 μ = -0.18 eV 下，6F-HBC 呈現階梯漸增，6Cl-HBC 則快速進入平台。",
                 "Helvetica", 13, sub_color)

    # Right – comparison table
    table_x = MX + Inches(6.5)
    table_y = Inches(2.2)
    table_w = Inches(5.5)
    table_card = add_rounded_rect(slide, table_x, table_y, table_w, Inches(4.8),
                                  c["surface"], border_hex=border_hex)
    add_text_box(slide, table_x + Inches(0.25), table_y + Inches(0.2),
                 Inches(5.0), Inches(0.35),
                 "Quantitative Comparison", "Palatino Linotype", 18, text_color, True)

    rows = [
        ("指標", "6F-HBC", "6Cl-HBC", True),
        ("高潛勢容量", "~230 mAh/g", "~110 mAh/g", False),
        ("主體響應", "Lz 漸進膨脹", "堆積重排收縮", False),
        ("層間嵌入占比", "~14–15%", "~9–10%", False),
        ("結構可逆性", "移除後近似復原", "XY 擴張殘留", False),
    ]
    for ri, (col1, col2, col3, is_head) in enumerate(rows):
        ry = table_y + Inches(0.7) + ri * Inches(0.5)
        if is_head:
            row_bg = c["primary"]
            row_text = "#FFFFFF"
        else:
            row_bg = c.get("surface_tint", c["surface"]) if ri % 2 == 0 else "#FFFFFF"
            row_text = text_color
        row_rect = add_rounded_rect(slide, table_x + Inches(0.2), ry,
                                    Inches(5.1), Inches(0.42), row_bg,
                                    corner_size=0.15)
        add_text_box(slide, table_x + Inches(0.35), ry + Inches(0.05),
                     Inches(1.4), Inches(0.32), col1, "Helvetica", 13, row_text, is_head)
        add_text_box(slide, table_x + Inches(1.85), ry + Inches(0.05),
                     Inches(1.5), Inches(0.32), col2, "Helvetica", 13, row_text)
        add_text_box(slide, table_x + Inches(3.45), ry + Inches(0.05),
                     Inches(1.5), Inches(0.32), col3, "Helvetica", 13, row_text)

    # Key conclusion box
    conc_y = table_y + Inches(3.3)
    conc_box = add_rounded_rect(slide, table_x + Inches(0.2), conc_y,
                                Inches(5.1), Inches(1.1),
                                c.get("surface_tint", c["surface"]),
                                border_hex=c["accent"])
    add_text_box(slide, table_x + Inches(0.4), conc_y + Inches(0.12),
                 Inches(4.6), Inches(0.25),
                 "KEY CONCLUSION", "Helvetica", 12, c["accent"], True)
    add_text_box(slide, table_x + Inches(0.4), conc_y + Inches(0.5),
                 Inches(4.6), Inches(0.4),
                 "邊緣吸附主導兩者儲鈉行為，但膨脹路徑截然不同。",
                 "Helvetica", 15, text_color, True)


def _build_t04_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex):
    """T04 Engineering Slate – dual-column capability cards."""
    _add_chrome(slide, c, "ENGINEERING FIT",
                "Translating Atomistic Modeling into CAE & Fan R&D",
                "以物理假設檢核與大量數據自動化能力，直接支援機構與熱流工程判讀", "06 / 08")

    cols_data = [
        ("可帶入的工程核心經驗", c["primary"], [
            ("物理模型與邊界條件判讀", "明確區分模型適用域與外推風險"),
            ("異常數據追因與驗證", "從結構重排與能量曲線異常反推真實物理機制"),
            ("Python 批次處理與 HPC/CLI", "自動化整併數千筆模擬資料並建立標準化繪圖流程"),
        ]),
        ("到職後對齊高效風機研發項目", c["secondary"], [
            ("熱流場與 CAE 數值模擬", "快速銜接指定流固耦合軟體與邊界驗證流程"),
            ("機構設計限制與測試對齊", "將量測數據與公差／結構疲勞限制納入迭代決策"),
            ("跨團隊溝通與設計系統思維", "以結構化簡報精準呈現模型假設、限制與測試結論"),
        ]),
    ]
    col_w = Inches(5.8)
    col_h = Inches(4.8)
    col_gap = Inches(0.3)

    for ci, (heading, accent_col, bullets) in enumerate(cols_data):
        cx = MX + ci * (col_w + col_gap)
        cy = Inches(2.2)
        col_card = add_rounded_rect(slide, cx, cy, col_w, col_h,
                                    c["surface"], border_hex=border_hex)
        # Header bar
        head_bar = add_rounded_rect(slide, cx + Inches(0.2), cy + Inches(0.2),
                                    Inches(5.4), Inches(0.45),
                                    c.get("surface_tint", c["surface"]),
                                    corner_size=0.12)
        add_text_box(slide, cx + Inches(0.35), cy + Inches(0.25),
                     Inches(5.0), Inches(0.35),
                     heading, "Palatino Linotype", 18, accent_col, True)

        for bi, (b_ttl, b_desc) in enumerate(bullets):
            by = cy + Inches(0.9) + bi * Inches(1.2)
            b_card = add_rounded_rect(slide, cx + Inches(0.2), by,
                                      Inches(5.4), Inches(1.0),
                                      c["bg"], border_hex=border_hex,
                                      corner_size=0.06)
            # Bullet dot
            dot = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                         cx + Inches(0.4), by + Inches(0.3),
                                         Inches(0.1), Inches(0.1))
            dot.fill.solid()
            dot.fill.fore_color.rgb = hex_to_rgb(accent_col)
            dot.line.fill.background()

            add_text_box(slide, cx + Inches(0.6), by + Inches(0.15),
                         Inches(4.8), Inches(0.35),
                         b_ttl, "Helvetica", 16, text_color, True)
            add_text_box(slide, cx + Inches(0.6), by + Inches(0.55),
                         Inches(4.8), Inches(0.3),
                         b_desc, "Helvetica", 14, sub_color)


def _build_t05_mockup(slide, c, dp, text_color, sub_color, muted_color, border_hex):
    """T05 Glassmorphic Dark Teal – asymmetric editorial hero + stacked numbered glass cards."""
    _add_badge(slide, MX, MY, "HOW IT WORKS | 05", c["primary"], text_color, w=Inches(1.8))

    # Left column: strong editorial title + bottom takeaway (matching reference layout)
    add_text_box(slide, MX, MY + Inches(0.7), Inches(4.8), Inches(2.0),
                 "From Atomic Data\nto Measurable\nStorage Insights",
                 "Palatino Linotype", 34, text_color, True)

    add_text_box(slide, MX, Inches(5.4), Inches(4.6), Inches(1.1),
                 "以深海霧面卡片與高對比字級建立層次，適合品牌封面、研究價值主張與技術步驟說明。",
                 "Helvetica", 15, sub_color)

    # Right column: 3 stacked glassmorphic numbered cards
    cards = [
        ("01 | DATA", "建構 DFT 訓練資料集", "涵蓋 6,112 筆週期性與短程排斥原子組態，確保勢能場穩定外推。", c["primary"]),
        ("02 | MODEL", "訓練 DeepMD 機器學習勢能場", "以 Se_e2_a 描述子在 8.0 Å 截斷半徑內重現第一原理能量與原子力。", c["secondary"]),
        ("03 | PROTOCOL", "執行 Hybrid GCMC / NPT 模擬", "於 1,000 迴圈中同步追蹤鈉離子吸附位點與奈米石墨烯晶格響應。", c["accent"]),
    ]
    rx = MX + Inches(5.3)
    rw = Inches(6.7)
    rh = Inches(1.75)
    for idx, (tag, heading, desc, tag_col) in enumerate(cards):
        y = MY + Inches(0.6) + idx * (rh + Inches(0.22))
        card_fill = c.get("surface_elevated", c["surface"]) if idx == 1 else c["surface"]
        add_rounded_rect(slide, rx, y, rw, rh, card_fill, border_hex=border_hex, corner_size=0.06)

        # Top-right subtle icon/step badge
        add_rounded_rect(slide, rx + rw - Inches(0.62), y + Inches(0.2),
                         Inches(0.42), Inches(0.42), c["bg"], border_hex=border_hex, corner_size=0.2)
        add_text_box(slide, rx + rw - Inches(0.62), y + Inches(0.25),
                     Inches(0.42), Inches(0.32),
                     f"0{idx + 1}", "Helvetica", 12, tag_col, True, PP_ALIGN.CENTER)

        add_text_box(slide, rx + Inches(0.28), y + Inches(0.2), Inches(5.4), Inches(0.28),
                     tag, "Helvetica", 11, tag_col, True)
        add_text_box(slide, rx + Inches(0.28), y + Inches(0.52), Inches(5.8), Inches(0.4),
                     heading, "Palatino Linotype", 20, text_color, True)
        add_text_box(slide, rx + Inches(0.28), y + Inches(0.98), Inches(6.1), Inches(0.6),
                     desc, "Helvetica", 14, sub_color)

    add_text_box(slide, Inches(12), Inches(7.1), Inches(1), Inches(0.3),
                 "05 / 08", font_name="Helvetica", font_size=11,
                 color_hex=muted_color, bold=True, alignment=PP_ALIGN.RIGHT)


def main():
    data = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    themes = data["themes"]

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    for key in ["T01_Cold_Dark_Tech", "T02_Morandi_Editorial",
                "T03_Swiss_Academic", "T04_Engineering_Slate",
                "T05_Glassmorphic_Teal"]:
        t = themes[key]
        # Page 1: Color swatches
        add_swatch_page(prs, key, t)
        # Page 2: Slide mockup
        add_slide_mockup(prs, key, t)

    prs.save(str(OUT_PATH))
    print(f"Saved: {OUT_PATH}")
    print(f"Total slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
