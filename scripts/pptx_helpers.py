"""Thin Rect-native PPTX helpers bridging layout_engine.py and generate_templates.py."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pptx.chart.data import XyChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from generate_templates import (
    A_NS, C_NS, add_frosted_glass_card, add_rounded_rect, add_rule, add_text, hex_to_rgb,
)
from layout_engine import Rect, VStack

MIN_RULE_PT = 1.0
_AX_ORDER = (
    "axId", "scaling", "delete", "axPos", "majorGridlines", "minorGridlines", "title",
    "numFmt", "majorTickMark", "minorTickMark", "tickLblPos", "spPr", "txPr", "crossAx",
    "crosses", "crossesAt", "auto", "lblAlgn", "lblOffset", "crossBetween", "majorUnit",
    "minorUnit", "dispUnits", "extLst",
)


def _contrast_ratio(h1: str, h2: str) -> float:
    def _lum(h: str) -> float:
        s = h.lstrip("#")
        lin = [(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
               for v in (int(s[i:i + 2], 16) / 255.0 for i in (0, 2, 4))]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    l1, l2 = _lum(h1), _lum(h2)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def _ensure_ea(rpr, ea_font: str = "PingFang TC") -> None:
    ea = rpr.find(qn("a:ea"))
    if ea is not None:
        ea.set("typeface", ea_font)
        return
    new_ea = parse_xml(f'<a:ea xmlns:a="{A_NS}" typeface="{ea_font}"/>')
    latin = rpr.find(qn("a:latin"))
    rpr.insert(list(rpr).index(latin) + 1, new_ea) if latin is not None else rpr.append(new_ea)


def _nice_axis_bounds(
    vals: list[float], spec: tuple[float, ...] | None, headroom: float = 0.08,
) -> tuple[float, float, float]:
    if spec is not None:
        lo, hi = float(spec[0]), float(spec[1])
        if len(spec) >= 3 and spec[2]:
            return lo, hi, float(spec[2])
        span = max(1e-9, hi - lo)
    else:
        vmin, vmax = min(vals), max(vals)
        lo = 0.0 if vmin >= 0 else vmin
        hi = vmax + (headroom * max(1e-9, vmax - lo) if vmax > lo else 1.0)
        span = hi - lo
    raw_step = span / 5.0
    mag = 10.0 ** math.floor(math.log10(raw_step))
    n = raw_step / mag
    step = (1.0 if n <= 1.2 else 2.0 if n <= 2.5 else 5.0 if n <= 5.5 else 10.0) * mag
    if spec is None:
        lo, hi = math.floor(lo / step) * step, math.ceil(hi / step) * step
        hi = hi if hi > lo else lo + step
    return lo, hi, step


def _reorder_ax(ax_el) -> None:
    rank = {name: i for i, name in enumerate(_AX_ORDER)}
    ordered = sorted(list(ax_el), key=lambda el: rank.get(el.tag.split("}")[-1], 99))
    for ch in list(ax_el):
        ax_el.remove(ch)
    for ch in ordered:
        ax_el.append(ch)


@dataclass(frozen=True)
class SurfaceCtx:
    """Surface-bound layout and WCAG-safe ink context returned by add_surface_card."""
    rect: Rect
    inner: Rect
    fg: str
    fg_muted: str
    accent: str
    fill_hex: str

    def vstack(self, gap: float = 0.14) -> VStack:
        return VStack(self.inner, gap=gap)


def add_surface_card(
    slide, rect: Rect, t: dict[str, Any], variant: str = "surface",
    radius_cm: float = 0.30, pad_x: float = 0.26, pad_y: float = 0.22,
    border_hex: str | None = None, highlight: bool = False,
) -> SurfaceCtx:
    """Draw a rounded card ('surface'|'tint'|'hero'|'glass') and return WCAG-safe SurfaceCtx."""
    c = t["colors"]
    if variant == "hero":
        fill, fg = c["hero_block"], c["hero_block_text"]
        fg_muted = c.get("hero_block_text_secondary", fg)
        add_rounded_rect(slide, *rect.to_emu(), fill_hex=fill, border_hex=border_hex or None,
                         border_width=Pt(MIN_RULE_PT), radius_cm=radius_cm)
    elif variant == "glass":
        fill, fg, fg_muted = c["surface"], c["text_primary"], c["text_secondary"]
        add_frosted_glass_card(slide, *rect.to_emu(), t=t, radius_cm=radius_cm, highlight=highlight)
    elif variant in ("surface", "tint"):
        fill = c["surface"] if variant == "surface" else (
            c.get("surface_tint") or c.get("surface_elevated") or c["sub_block"]
        )
        fg, fg_muted = c["text_primary"], c["text_secondary"]
        b_hex = c["border"] if border_hex is None else (border_hex or None)
        add_rounded_rect(slide, *rect.to_emu(), fill_hex=fill, border_hex=b_hex,
                         border_width=Pt(MIN_RULE_PT), radius_cm=radius_cm)
    else:
        raise ValueError(f"Unknown surface card variant: {variant!r}")
    accent = next(
        (col for col in (c.get("accent"), c.get("primary"), fg) if col and _contrast_ratio(col, fill) >= 4.5),
        fg,
    )
    return SurfaceCtx(rect, rect.inset(pad_x, pad_y), fg, fg_muted, accent, fill)


def add_text_in(
    slide, rect: Rect, text: str, font_name: str = "Helvetica", font_size: float = 16,
    color_hex: str = "#000000", bold: bool = False, alignment: PP_ALIGN = PP_ALIGN.LEFT,
    line_spacing: float = 1.20, ea_font: str = "PingFang TC", v_anchor: MSO_ANCHOR | None = None,
):
    """Rect-native text box ensuring explicit <a:ea> on paragraph defRPr and every run rPr."""
    tx = add_text(slide, *rect.to_emu(), text=text, font_name=font_name, font_size=font_size,
                  color_hex=color_hex, bold=bold, alignment=alignment,
                  line_spacing=line_spacing, ea_font=ea_font)
    if v_anchor is not None:
        tx.text_frame.vertical_anchor = v_anchor
        tx.text_frame.margin_top = tx.text_frame.margin_bottom = Inches(0.0)
    for p in tx.text_frame.paragraphs:
        _ensure_ea(p.font._element, ea_font)
        for run in p.runs:
            _ensure_ea(run._r.get_or_add_rPr(), ea_font)
    return tx


def add_rule_in(slide, x_in: float, y_in: float, w_in: float, color_hex: str, thickness_pt: float = 1.15):
    """Draw a horizontal rule clamped to >= 1.0 pt so it never drops out on macOS."""
    return add_rule(slide, Inches(x_in), Inches(y_in), Inches(w_in), color_hex,
                    thickness=Pt(max(MIN_RULE_PT, float(thickness_pt))))


def add_connector_arrow(
    slide, x1_in: float, y1_in: float, x2_in: float, y2_in: float,
    color_hex: str, pt: float = 1.75, dashed: bool = False, routing: str = "straight",
):
    """Add a native PowerPoint connector ('straight'|'elbow') with valid OOXML arrowhead."""
    use_elbow = routing == "elbow" and abs(x2_in - x1_in) > 1e-3 and abs(y2_in - y1_in) > 1e-3
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.ELBOW if use_elbow else MSO_CONNECTOR.STRAIGHT,
        Inches(x1_in), Inches(y1_in), Inches(x2_in), Inches(y2_in),
    )
    conn.line.color.rgb = hex_to_rgb(color_hex)
    conn.line.width = Pt(max(MIN_RULE_PT, float(pt)))
    if dashed:
        conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    ln = conn.line._get_or_add_ln()
    for old in ln.findall(qn("a:tailEnd")):
        ln.remove(old)
    tail = parse_xml(f'<a:tailEnd xmlns:a="{A_NS}" type="triangle" w="med" len="med"/>')
    ext = ln.find(qn("a:extLst"))
    ln.insert(list(ln).index(ext), tail) if ext is not None else ln.append(tail)
    return conn


def add_xy_chart(
    slide, rect: Rect, series_specs: list[dict[str, Any]], t: dict[str, Any],
    x_range: tuple[float, ...] | None = None, y_range: tuple[float, ...] | None = None,
    x_title: str | None = None, y_title: str | None = None, direct_labels: bool = True,
):
    """Build a linear XY scatter-line chart with transparent fills, legend, titles, and direct labels."""
    if not series_specs:
        raise ValueError("series_specs must not be empty")
    c = t["colors"]
    dp, base_muted = t.get("data_palette", [c["primary"], c["accent"]]), t.get("baseline_muted", c["text_muted"])
    resolved, all_x, all_y = [], [], []
    for idx, spec in enumerate(series_specs):
        pts = [(float(x), float(y)) for x, y in spec["points"]]
        dashed = bool(spec.get("dashed", False))
        col = spec.get("color") or (base_muted if dashed else dp[idx % len(dp)])
        w_pt = float(spec.get("width_pt", 1.75 if dashed else 2.75))
        resolved.append((spec["name"], pts, col, w_pt, dashed, str(spec.get("end_label", f"{pts[-1][1]:g}"))))
        all_x.extend(x for x, _ in pts)
        all_y.extend(y for _, y in pts)

    x_min, x_max, x_step = _nice_axis_bounds(all_x, x_range, headroom=0.0)
    y_min, y_max, y_step = _nice_axis_bounds(all_y, y_range, headroom=0.08)
    rows = [("legend", 9.0)] + ([("y_title", 7.0)] if y_title else []) + [
        ("mid", 75.0 if (y_title or x_title) else 88.0)
    ] + ([("x_title", 8.0)] if x_title else [])
    zones = dict(zip([k for k, _ in rows], rect.split_v([r for _, r in rows], gap=0.04)))

    leg_slots = zones["legend"].split_h([max(1.0, len(s[0]) + 4) for s in resolved], gap=0.10)
    for (name, _, col, w_pt, dashed, _), slot in zip(resolved, leg_slots):
        sw_w, ym = min(0.32, slot.w * 0.25), slot.y + slot.h * 0.5
        seg = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Inches(slot.x), Inches(ym), Inches(slot.x + sw_w), Inches(ym)
        )
        seg.line.color.rgb, seg.line.width = hex_to_rgb(col), Pt(max(MIN_RULE_PT, w_pt))
        if dashed:
            seg.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        add_text_in(slide, Rect(slot.x + sw_w + 0.06, slot.y, max(0.25, slot.w - sw_w - 0.06), slot.h),
                    name, "Menlo", 9.5, c["text_muted"] if dashed else col, bold=not dashed,
                    line_spacing=1.0, v_anchor=MSO_ANCHOR.MIDDLE)
    if y_title:
        add_text_in(slide, zones["y_title"], y_title, "Menlo", 9.5, c["text_muted"],
                    line_spacing=1.0, v_anchor=MSO_ANCHOR.MIDDLE)
    plot_r, end_col_r = zones["mid"].split_h([84, 16], gap=0.04) if direct_labels else (zones["mid"], None)

    xy_data = XyChartData()
    for name, pts, *_ in resolved:
        s_data = xy_data.add_series(name)
        for xv, yv in pts:
            s_data.add_data_point(xv, yv)
    chart = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, *plot_r.to_emu(), xy_data).chart
    chart.has_legend = False

    cs = chart._chartSpace
    sp_none = f'<c:spPr xmlns:c="{C_NS}" xmlns:a="{A_NS}"><a:noFill/><a:ln w="0"><a:noFill/></a:ln></c:spPr>'
    for old in cs.findall(qn("c:spPr")):
        cs.remove(old)
    c_chart = cs.find(qn("c:chart"))
    cs.insert(list(cs).index(c_chart) + 1, parse_xml(sp_none)) if c_chart is not None else cs.append(parse_xml(sp_none))
    pa = c_chart.find(qn("c:plotArea")) if c_chart is not None else None
    if pa is not None:
        for old in pa.findall(qn("c:spPr")):
            pa.remove(old)
        ext = pa.find(qn("c:extLst"))
        pa.insert(list(pa).index(ext), parse_xml(sp_none)) if ext is not None else pa.append(parse_xml(sp_none))

    g_clean = c["border"].lstrip("#")
    for ax, lo, hi, step, show_grid in (
        (chart.category_axis, x_min, x_max, x_step, False),
        (chart.value_axis, y_min, y_max, y_step, True),
    ):
        ax.minimum_scale, ax.maximum_scale, ax.major_unit = lo, hi, step
        ax.has_major_gridlines = show_grid
        ax.format.line.color.rgb, ax.format.line.width = hex_to_rgb(c["border"]), Pt(MIN_RULE_PT)
        ax.tick_labels.font.name, ax.tick_labels.font.size = "Menlo", Pt(9.5)
        ax.tick_labels.font.color.rgb = hex_to_rgb(c["text_muted"])
        if show_grid:
            gl = ax.major_gridlines._element
            for old in gl.findall(qn("c:spPr")):
                gl.remove(old)
            gl.append(parse_xml(
                f'<c:spPr xmlns:c="{C_NS}" xmlns:a="{A_NS}"><a:ln w="12700"><a:solidFill>'
                f'<a:srgbClr val="{g_clean}"><a:alpha val="45000"/></a:srgbClr></a:solidFill></a:ln></c:spPr>'
            ))
        _reorder_ax(ax._element)
    for tag in ("a:defRPr", "a:rPr"):
        for rpr in cs.iter(qn(tag)):
            _ensure_ea(rpr, "PingFang TC")

    for idx, (_, _, col, w_pt, dashed, _) in enumerate(resolved):
        ser = chart.plots[0].series[idx]
        ser.smooth = False
        ser.format.line.color.rgb, ser.format.line.width = hex_to_rgb(col), Pt(max(MIN_RULE_PT, w_pt))
        if dashed:
            ser.format.line.dash_style = MSO_LINE_DASH_STYLE.DASH

    if direct_labels and end_col_r is not None:
        top_y, bot_y, lbl_h, min_step = plot_r.y + 0.12, plot_r.bottom - 0.30, 0.24, 0.27
        entries = sorted(
            [(pts[-1][1], lbl, c["text_muted"] if d else col, not d) for _, pts, col, _, d, lbl in resolved],
            key=lambda it: it[0], reverse=True,
        )
        ys = [max(end_col_r.y, min(end_col_r.bottom - lbl_h,
                  top_y + (1.0 - max(0.0, min(1.0, (yv - y_min) / max(1e-9, y_max - y_min)))) * max(0.25, bot_y - top_y) - lbl_h * 0.5))
              for yv, *_ in entries]
        for i in range(1, len(ys)):
            ys[i] = max(ys[i], ys[i - 1] + min_step)
        if ys and ys[-1] > end_col_r.bottom - lbl_h:
            ys[-1] = end_col_r.bottom - lbl_h
            for i in range(len(ys) - 2, -1, -1):
                ys[i] = min(ys[i], ys[i + 1] - min_step)
        for y0, (_, lbl, col, bold) in zip(ys, entries):
            add_text_in(slide, Rect(end_col_r.x, max(end_col_r.y, y0), end_col_r.w, lbl_h), lbl,
                        "Menlo", 10.0, col, bold=bold, line_spacing=1.0, v_anchor=MSO_ANCHOR.MIDDLE)
    if x_title:
        add_text_in(slide, Rect(plot_r.x, zones["x_title"].y, plot_r.w, zones["x_title"].h), x_title,
                    "Menlo", 9.5, c["text_muted"], alignment=PP_ALIGN.CENTER,
                    line_spacing=1.0, v_anchor=MSO_ANCHOR.MIDDLE)
    return chart


def write_speaker_notes_md(deck_path: str | Path, notes_by_slide: dict[int, str] | list[str]) -> Path:
    """Write a <deck_stem>.notes.md sidecar file (safe alternative to slide.notes_slide)."""
    p = Path(deck_path)
    out = p.with_name(f"{p.stem}.notes.md")
    items = list(enumerate(notes_by_slide, 1)) if isinstance(notes_by_slide, list) else sorted(notes_by_slide.items())
    lines = [f"# Speaker Notes — {p.stem}", ""]
    for idx, note in items:
        lines.extend([f"## Slide {idx}", "", str(note).strip(), ""])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    return out
