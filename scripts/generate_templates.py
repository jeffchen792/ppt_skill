"""
Generate 5 standalone, ready-to-use PowerPoint templates (one file per style)
from config/themes.json into templates/.

Each PPTX contains 5 native editable slides:
  1. Cover (封面)
  2. Overview / Agenda (目錄架構)
  3. Methodology / Dual-Column Structure (流程或雙欄)
  4. Data Chart & Key Findings (原生可編輯數據圖表 + 結論)
  5. Color Swatch Reference (該風格專屬色卡)
"""

import json
from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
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
MX = Cm(1.52)
MY = Cm(1.02)
R_CARD_CM = 0.30
R_BADGE_CM = 0.18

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


def blend_with_bg(fg_hex: str, bg_hex: str, fg_ratio: float = 0.15) -> RGBColor:
    fg = hex_to_rgb(fg_hex)
    bg = hex_to_rgb(bg_hex)
    return RGBColor(
        int(bg[0] * (1 - fg_ratio) + fg[0] * fg_ratio),
        int(bg[1] * (1 - fg_ratio) + fg[1] * fg_ratio),
        int(bg[2] * (1 - fg_ratio) + fg[2] * fg_ratio),
    )


def calc_round_adj(width_emu: int, height_emu: int, radius_cm: float) -> float:
    """Compute PowerPoint roundRect adjustment so physical corner radius equals radius_cm."""
    min_cm = min(width_emu, height_emu) / 360000.0
    if min_cm <= 0:
        return 0.04
    return max(0.0, min(0.5, radius_cm / min_cm))


def add_rounded_rect(slide, left, top, width, height, fill_hex, border_hex=None,
                     border_width=Pt(1.2), radius_cm=R_CARD_CM, fill_rgb=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb if fill_rgb is not None else hex_to_rgb(fill_hex)
    if border_hex:
        shape.line.color.rgb = hex_to_rgb(border_hex)
        shape.line.width = border_width
    else:
        shape.line.fill.background()
    shape.adjustments[0] = calc_round_adj(width, height, radius_cm)
    return shape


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


def add_text_box(slide, left, top, width, height, text, font_name="Helvetica",
                 font_size=14, color_hex="#000000", bold=False, alignment=PP_ALIGN.LEFT,
                 ea_font="PingFang TC"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = font_name
        p.font.size = Pt(font_size)
        p.font.color.rgb = hex_to_rgb(color_hex)
        p.font.bold = bold
        p.alignment = alignment
        set_ea_font(p, ea_font)
    return txBox


def set_slide_bg(slide, bg_hex: str):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = hex_to_rgb(bg_hex)


def add_badge(slide, x, y, text, primary_hex, bg_hex, width=Inches(1.8)):
    pill_rgb = blend_with_bg(primary_hex, bg_hex, 0.16)
    add_rounded_rect(slide, x, y, width, Inches(0.34), primary_hex,
                     border_hex=primary_hex, border_width=Pt(0.9),
                     radius_cm=R_BADGE_CM, fill_rgb=pill_rgb)
    add_text_box(slide, x, y + Inches(0.05), width, Inches(0.28),
                 text, "Helvetica", 11, primary_hex, True, PP_ALIGN.CENTER)


def add_chrome(slide, t: dict, section: str, title: str, subtitle: str, page_num: str):
    c = t["colors"]
    set_slide_bg(slide, c["bg"])
    add_badge(slide, MX, MY, section, c["primary"], c["bg"], width=Inches(max(1.4, len(section) * 0.11 + 0.4)))
    add_text_box(slide, MX, MY + Inches(0.46), Inches(11.8), Inches(0.55),
                 title, "Palatino Linotype", 26, c["text_primary"], True)
    add_text_box(slide, MX, MY + Inches(1.02), Inches(11.8), Inches(0.35),
                 subtitle, "Helvetica", 15, c["text_secondary"])
    rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, MX, MY + Inches(1.45), Inches(12.13), Pt(1.2))
    rule.fill.solid()
    rule.fill.fore_color.rgb = hex_to_rgb(c["border"])
    rule.line.fill.background()

    add_text_box(slide, MX, Inches(7.08), Inches(6.5), Inches(0.3),
                 f"{t['name_zh']} | 13.333 × 7.5 in | R = 0.30 cm",
                 "Helvetica", 10, c["text_muted"])
    add_text_box(slide, Inches(11.7), Inches(7.08), Inches(1.03), Inches(0.3),
                 page_num, "Helvetica", 11, c["text_muted"], True, PP_ALIGN.RIGHT)


def build_cover_slide(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, c["bg"])

    # Accent vertical bar on left
    bar = add_rounded_rect(slide, MX, Inches(1.35), Inches(0.10), Inches(4.6),
                           c["primary"], radius_cm=0.10)
    bar.line.fill.background()

    add_badge(slide, MX + Inches(0.35), Inches(1.35), t["name_en"].upper(), c["primary"], c["bg"], width=Inches(2.6))
    add_text_box(slide, MX + Inches(0.35), Inches(1.90), Inches(11.2), Inches(1.4),
                 "簡報主標題｜Presentation Title\n可替換為研究題目或工程專題名稱",
                 "Palatino Linotype", 34, c["text_primary"], True)
    add_text_box(slide, MX + Inches(0.35), Inches(3.55), Inches(10.5), Inches(0.8),
                 "副標題或核心一句話摘要（Subtitle / Key Takeaway）",
                 "Helvetica", 18, c["text_secondary"])

    # Bottom info card
    info_y = Inches(4.85)
    add_rounded_rect(slide, MX + Inches(0.35), info_y, Inches(11.4), Inches(1.15),
                     c["surface"], border_hex=c["border"], radius_cm=R_CARD_CM)
    add_text_box(slide, MX + Inches(0.65), info_y + Inches(0.22), Inches(4.0), Inches(0.7),
                 "報告人 / Presenter\n單位或部門 | Institution / Team",
                 "Helvetica", 14, c["text_primary"])
    add_text_box(slide, MX + Inches(5.2), info_y + Inches(0.22), Inches(3.5), Inches(0.7),
                 "場合 / Occasion\n2026 / 11 / 30",
                 "Helvetica", 14, c["text_secondary"])
    add_text_box(slide, MX + Inches(9.0), info_y + Inches(0.22), Inches(2.5), Inches(0.7),
                 f"風格主題\n{t['name_zh']}",
                 "Helvetica", 14, c["accent"], True, PP_ALIGN.RIGHT)


def build_agenda_slide(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, t, "AGENDA",
               "Presentation Structure & Key Questions",
               "以四段式結構展開：問題背景 → 方法流程 → 數據驗證 → 結論建議",
               "02 / 05")

    items = [
        ("01", "Introduction & Motivation", "問題定義、文獻或工程痛點與研究目標", c["primary"]),
        ("02", "Methodology & Workflow", "實驗／模擬設計、模型參數與自動化流程", c["secondary"]),
        ("03", "Results & Quantitative Analysis", "關鍵數據圖表、對比表格與物理機制解析", c["accent"]),
        ("04", "Conclusion & Future Work", "核心結論（Take-Home Message）與後續應用", c["primary"]),
    ]
    cw = Inches(5.85)
    ch = Inches(2.15)
    gx = Inches(0.43)
    gy = Inches(0.32)
    y0 = Inches(2.15)

    for idx, (num, ttl, desc, col) in enumerate(items):
        col_i = idx % 2
        row_i = idx // 2
        x = MX + col_i * (cw + gx)
        y = y0 + row_i * (ch + gy)
        add_rounded_rect(slide, x, y, cw, ch, c["surface"], border_hex=c["border"], radius_cm=R_CARD_CM)
        add_rounded_rect(slide, x + Inches(0.25), y + Inches(0.25), Inches(0.65), Inches(0.45),
                         col, border_hex=col, radius_cm=R_BADGE_CM,
                         fill_rgb=blend_with_bg(col, c["surface"], 0.16))
        add_text_box(slide, x + Inches(0.25), y + Inches(0.30), Inches(0.65), Inches(0.35),
                     num, "Helvetica", 14, col, True, PP_ALIGN.CENTER)
        add_text_box(slide, x + Inches(0.25), y + Inches(0.86), cw - Inches(0.5), Inches(0.45),
                     ttl, "Palatino Linotype", 20, c["text_primary"], True)
        add_text_box(slide, x + Inches(0.25), y + Inches(1.38), cw - Inches(0.5), Inches(0.55),
                     desc, "Helvetica", 14, c["text_secondary"])


def build_structure_slide(prs, t: dict):
    c = t["colors"]
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, t, "METHODOLOGY",
               "Workflow & Comparative Structure Template",
               "可編輯三階段流程卡片＋底部核心結論橫條（可直接替換為你的步驟或對比內容）",
               "03 / 05")

    steps = [
        ("01 | INPUT & SETUP", "參數設定與邊界條件", "定義控制變因、幾何／材料條件與驗證基準", c["primary"]),
        ("02 | CORE MODEL", "核心模型與計算流程", "串接模擬／實驗步驟並記錄收斂與誤差指標", c["secondary"]),
        ("03 | EVALUATION", "自動化分析與判讀", "透過 Python 整理大量輸出並萃取出物理意義", c["accent"]),
    ]
    cw = Inches(3.82)
    ch = Inches(2.55)
    gap = Inches(0.33)
    y_top = Inches(2.15)
    surf2 = c.get("surface_elevated", c.get("surface_tint", c["surface"]))

    for idx, (tag, head, desc, col) in enumerate(steps):
        x = MX + idx * (cw + gap)
        card_bg = surf2 if (idx == 1 and "surface_elevated" in c) else c["surface"]
        add_rounded_rect(slide, x, y_top, cw, ch, card_bg, border_hex=c["border"], radius_cm=R_CARD_CM)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.24), y_top + Inches(0.24), Inches(0.55), Pt(4))
        bar.fill.solid()
        bar.fill.fore_color.rgb = hex_to_rgb(col)
        bar.line.fill.background()

        add_text_box(slide, x + Inches(0.24), y_top + Inches(0.44), cw - Inches(0.48), Inches(0.32),
                     tag, "Helvetica", 12, col, True)
        add_text_box(slide, x + Inches(0.24), y_top + Inches(0.84), cw - Inches(0.48), Inches(0.45),
                     head, "Palatino Linotype", 20, c["text_primary"], True)
        add_text_box(slide, x + Inches(0.24), y_top + Inches(1.42), cw - Inches(0.48), Inches(0.95),
                     desc, "Helvetica", 14, c["text_secondary"])

    # Bottom takeaway panel
    by = Inches(5.00)
    add_rounded_rect(slide, MX, by, Inches(12.13), Inches(1.72),
                     surf2, border_hex=c["accent"], border_width=Pt(1.4), radius_cm=R_CARD_CM)
    add_text_box(slide, MX + Inches(0.30), by + Inches(0.22), Inches(11.5), Inches(0.32),
                 "KEY INSIGHT / TAKE-HOME MESSAGE", "Helvetica", 12, c["accent"], True)
    add_text_box(slide, MX + Inches(0.30), by + Inches(0.62), Inches(11.5), Inches(0.85),
                 "在此放一句「這頁最想讓聽眾記住的結論」：例如說明該流程如何在精度與計算成本之間取得平衡。",
                 "Helvetica", 16, c["text_primary"], True)


def build_data_slide(prs, t: dict):
    c = t["colors"]
    dp = t["data_palette"]
    is_dark = sum(int(c["bg"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) < 384
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, t, "RESULTS",
               "Editable Data Chart & Quantitative Comparison",
               "內建 PowerPoint 原生可編輯折線圖；深色主題自動套用同心圓角淺色底板",
               "04 / 05")

    # Left chart container (concentric plate if dark theme)
    lx, ly, lw, lh = MX, Inches(2.15), Inches(6.65), Inches(4.65)
    if is_dark:
        plate_hex = c.get("white_figure_plate", "#F4F7FA")
        add_rounded_rect(slide, lx, ly, lw, lh, plate_hex, border_hex=c["border"], radius_cm=R_CARD_CM)
        pad = Cm(0.15)
        add_rounded_rect(slide, lx + pad, ly + pad, lw - 2 * pad, lh - 2 * pad,
                         "#FFFFFF", border_hex="#D7E0EA", radius_cm=R_CARD_CM - 0.15)
        chart_txt_hex = "#162333"
        chart_sub_hex = "#4A5C70"
    else:
        add_rounded_rect(slide, lx, ly, lw, lh, c["surface"], border_hex=c["border"], radius_cm=R_CARD_CM)
        chart_txt_hex = c["text_primary"]
        chart_sub_hex = c["text_secondary"]

    chart_data = CategoryChartData()
    chart_data.categories = ["0", "200", "400", "600", "800", "1000"]
    chart_data.add_series("Case A (e.g. 6F-HBC)", (0, 88, 145, 205, 222, 230))
    chart_data.add_series("Case B (e.g. 6Cl-HBC)", (0, 108, 114, 110, 112, 111))

    chart_frame = slide.shapes.add_chart(
        XL_CHART_TYPE.LINE,
        lx + Inches(0.25), ly + Inches(0.45), lw - Inches(0.5), lh - Inches(1.05),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.TOP
    chart.legend.include_in_layout = False
    chart.legend.font.name = "Helvetica"
    chart.legend.font.size = Pt(11)
    chart.legend.font.color.rgb = hex_to_rgb(chart_txt_hex)

    # Apply theme colorblind-safe data colors to series
    plot = chart.plots[0]
    series_colors = [dp[0], dp[1]] if not is_dark else ["#1D4A75", "#D55E00"]
    for s_idx, series in enumerate(plot.series):
        series.format.line.color.rgb = hex_to_rgb(series_colors[s_idx])
        series.format.line.width = Pt(2.75)

    for axis in (chart.category_axis, chart.value_axis):
        axis.tick_labels.font.name = "Helvetica"
        axis.tick_labels.font.size = Pt(10)
        axis.tick_labels.font.color.rgb = hex_to_rgb(chart_sub_hex)

    add_text_box(slide, lx + Inches(0.28), ly + Inches(0.14), lw - Inches(0.56), Inches(0.32),
                 "Capacity Evolution (雙擊圖表即可編輯 Excel 數值)",
                 "Palatino Linotype", 15, chart_txt_hex, True)
    add_text_box(slide, lx + Inches(0.28), ly + lh - Inches(0.45), lw - Inches(0.56), Inches(0.35),
                 "圖說：深色主題下以同心圓角淺色底板包覆白底圖表（R_外 = 0.30 cm，P = 0.15 cm）。",
                 "Helvetica", 11, chart_sub_hex)

    # Right summary & table card
    rx = MX + lw + Inches(0.33)
    rw = Inches(12.13) - lw - Inches(0.33)
    add_rounded_rect(slide, rx, ly, rw, lh, c["surface"], border_hex=c["border"], radius_cm=R_CARD_CM)
    add_text_box(slide, rx + Inches(0.25), ly + Inches(0.22), rw - Inches(0.5), Inches(0.4),
                 "Quantitative Summary", "Palatino Linotype", 20, c["text_primary"], True)

    rows_data = [
        ("指標", "Case A", "Case B"),
        ("峰值容量", "~230 mAh/g", "~110 mAh/g"),
        ("結構響應", "Lz 漸進膨脹", "堆積重排收縮"),
        ("主要位點", "邊緣 + 層間", "邊緣吸附為主"),
    ]
    tbl_shape = slide.shapes.add_table(len(rows_data), 3,
                                       rx + Inches(0.24), ly + Inches(0.75),
                                       rw - Inches(0.48), Inches(2.2))
    tbl = tbl_shape.table
    for r_i, row_vals in enumerate(rows_data):
        for c_i, val in enumerate(row_vals):
            cell = tbl.cell(r_i, c_i)
            cell.fill.solid()
            if r_i == 0:
                cell.fill.fore_color.rgb = hex_to_rgb(c["primary"])
                txt_hex = "#FFFFFF" if not is_dark else "#0D1520"
            else:
                alt_hex = c.get("surface_elevated", c.get("surface_tint", c["surface"]))
                cell.fill.fore_color.rgb = hex_to_rgb(alt_hex if r_i % 2 == 1 else c["surface"])
                txt_hex = c["text_primary"]
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Helvetica"
            p.font.size = Pt(12)
            p.font.bold = (r_i == 0 or c_i == 0)
            p.font.color.rgb = hex_to_rgb(txt_hex)
            set_ea_font(p, "PingFang TC")

    # Bottom right highlight
    surf2 = c.get("surface_elevated", c.get("surface_tint", c["surface"]))
    add_rounded_rect(slide, rx + Inches(0.24), ly + Inches(3.25), rw - Inches(0.48), Inches(1.15),
                     surf2, border_hex=c["accent"], radius_cm=R_BADGE_CM)
    add_text_box(slide, rx + Inches(0.40), ly + Inches(3.38), rw - Inches(0.8), Inches(0.26),
                 "CONCLUSION", "Helvetica", 11, c["accent"], True)
    add_text_box(slide, rx + Inches(0.40), ly + Inches(3.68), rw - Inches(0.8), Inches(0.60),
                 "在此總結關鍵數據差異與工程／物理意義。", "Helvetica", 14, c["text_primary"])


def build_swatch_slide(prs, t: dict, theme_key: str):
    c = t["colors"]
    dp = t["data_palette"]
    is_dark = sum(int(c["bg"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) < 384
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, t, "COLOR SWATCHES",
               f"{t['name_zh']} | {t['name_en']} 色卡",
               "本範本使用的語意色票與色覺友善數據色（可直接用滴管吸色或複製 HEX）",
               "05 / 05")

    roles = [("bg", "背景"), ("surface", "卡片")]
    if "surface_elevated" in c:
        roles.append(("surface_elevated", "浮起層"))
    if "surface_tint" in c:
        roles.append(("surface_tint", "底塊"))
    roles += [
        ("border", "框線"), ("text_primary", "主文字"), ("text_secondary", "次文字"),
        ("text_muted", "輔助字"), ("primary", "主色"), ("secondary", "輔色"), ("accent", "強調色"),
    ]
    if "white_figure_plate" in c:
        roles.append(("white_figure_plate", "白圖底板"))

    sw_w, sw_h, gap = Cm(2.4), Cm(2.2), Cm(0.35)
    y0 = Inches(2.25)
    swatch_border = "#FFFFFF" if is_dark else "#D0D0D0"

    for i, (rkey, rzh) in enumerate(roles):
        x = MX + i * (sw_w + gap)
        add_rounded_rect(slide, x, y0, sw_w, sw_h, c[rkey], border_hex=swatch_border, radius_cm=0.25)
        add_text_box(slide, x, y0 + sw_h + Cm(0.12), sw_w, Cm(1.4),
                     f"{rzh}\n{rkey}\n{c[rkey]}", "Helvetica", 9, c["text_primary"])

    dy = Inches(4.9)
    add_text_box(slide, MX, dy - Inches(0.38), Inches(6), Inches(0.32),
                 "數據色序列 Data Palette（避開紅綠衝突）",
                 "Helvetica", 13, c["primary"], True)
    for j, dhex in enumerate(dp):
        x = MX + j * (Cm(2.1) + gap)
        add_rounded_rect(slide, x, dy, Cm(2.1), Cm(2.1), dhex, border_hex=swatch_border, radius_cm=1.05)
        add_text_box(slide, x, dy + Cm(2.2), Cm(2.1), Cm(0.5),
                     dhex, "Helvetica", 10, c["text_primary"], alignment=PP_ALIGN.CENTER)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    themes = data["themes"]

    for key, fname in FILE_NAMES.items():
        t = themes[key]
        prs = Presentation()
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H

        build_cover_slide(prs, t)
        build_agenda_slide(prs, t)
        build_structure_slide(prs, t)
        build_data_slide(prs, t)
        build_swatch_slide(prs, t, key)

        out_path = OUT_DIR / fname
        prs.save(str(out_path))
        print(f"Saved {out_path.name} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
