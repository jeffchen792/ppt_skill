"""
Automated Gate-4 QA validator for Presentation Design System (.pptx).

Usage:
  .venv/bin/python scripts/validate_pptx.py path/to/deck.pptx [more.pptx ...]

Hard checks (cause non-zero exit):
  1. Canvas must be standard 16:9 (13.333 x 7.500 in, +/-0.03 in).
  2. No shape may overflow slide bounds or collide with bottom page-number zone.
  3. Zero geometric collision between sibling text boxes, tables, and charts.
  4. Zero text-wrap overflow (CJK/Latin estimated height exceeding box or parent card)
     and zero table cell wrap height explosion (table.y + est_table_h > 6.95 in).
  5. Severe overcrowding block (true union whitespace < 15%).
  6. Every paragraph containing CJK characters in slides AND charts
     (ppt/slides/slide*.xml and ppt/charts/chart*.xml) must explicitly declare
     <a:ea typeface="..."/>.
  7. Actual-surface WCAG contrast check: text vs tightest enclosing opaque solid
     card (or slide solid background) must achieve >= 3.0:1 (severe failure).
  8. No banned AI-slop filler phrases or generic bare-noun titles on content slides.

Soft warnings (reported, do not fail exit code):
  - Low whitespace (< 24% on content slides).
  - Dense text box (> 160 chars or > 6 non-empty lines).
  - Normal text (< 24 pt, or < 18.7 pt bold) with WCAG contrast in [3.0, 4.5).
  - Sub-1pt thin solid hairline (< 0.98 pt, length >= 18 pt) that may vanish on macOS.
  - Raster picture aspect-ratio drift (> 10%, skipping glow orbs and feathered masks).
  - Consecutive content slides with identical card-grid layout fingerprints (>= 2 cards).
"""

from __future__ import annotations

import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from pptx import Presentation
from pptx.enum.dml import MSO_COLOR_TYPE, MSO_FILL

# Allow running from repo root or scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout_engine import (  # noqa: E402
    Rect,
    compute_whitespace_ratio,
    estimate_wrapped_lines,
)

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
C_NS = "http://schemas.openxmlformats.org/drawingml/2006/chart"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
CJK_RE = re.compile(r"[\u4e00-\u9fff]")

AI_SLOP_BLACKLIST = [
    "顯著提升", "全面優化", "賦能", "多維度解析",
    "展現卓越潛力", "具有重要意義", "系統性探索",
]

BARE_NOUN_TITLES = {
    "results", "result", "methodology", "methods", "introduction",
    "conclusion", "conclusions", "background", "overview", "summary",
    "實驗結果", "研究方法", "結論", "個人特質", "背景介紹", "研究背景",
}

# Known decorative alpha-mask PNG dimensions (feathered edge masks & ambient glow orbs)
_DECORATIVE_MASK_SIZES = {(180, 32), (32, 180), (220, 220)}


def _shape_rect(sh) -> Rect:
    return Rect(
        sh.left / 914400.0,
        sh.top / 914400.0,
        sh.width / 914400.0,
        sh.height / 914400.0,
    )


def _srgb_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance for a 6-digit hex color."""
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0

    def _lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def _wcag_contrast(fg_hex: str, bg_hex: str) -> float:
    """Compute WCAG 2.1 contrast ratio between two 6-digit RGB hex strings."""
    l1 = _srgb_luminance(fg_hex)
    l2 = _srgb_luminance(bg_hex)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def _extract_fill_surface(fill_obj, container_el) -> tuple[str | None, bool]:
    """Classify a shape or background fill for WCAG contrast checking.

    Returns ``(solid_hex, is_blended)``:
      - ``("RRGGBB", False)``: opaque solid fill; safe to evaluate exact contrast.
      - ``(None, True)``: translucent (alpha < 95%), gradient, picture, or pattern
        fill where alpha/gradient blending applies — skip exact contrast check.
      - ``(None, False)``: transparent / noFill — fall through to underlying surface.
    """
    ft = fill_obj.type
    if ft in (MSO_FILL.GRADIENT, MSO_FILL.PICTURE, MSO_FILL.PATTERNED):
        return None, True
    if ft != MSO_FILL.SOLID:
        return None, False

    # Inspect direct fill alpha inside <p:spPr> or <p:bgPr> (avoid <a:ln> stroke alpha)
    if container_el is not None:
        fill_parent = container_el.find(f"{{{P_NS}}}spPr")
        if fill_parent is None:
            fill_parent = container_el.find(f"{{{P_NS}}}bgPr")
        if fill_parent is None:
            fill_parent = container_el
        solid_el = fill_parent.find(f"{{{A_NS}}}solidFill")
        if solid_el is not None:
            srgb_el = solid_el.find(f"{{{A_NS}}}srgbClr")
            if srgb_el is not None:
                alpha_el = srgb_el.find(f"{{{A_NS}}}alpha")
                if alpha_el is not None:
                    try:
                        if int(alpha_el.attrib.get("val", "100000")) < 95000:
                            return None, True
                    except ValueError:
                        pass

    try:
        if fill_obj.fore_color.type == MSO_COLOR_TYPE.RGB:
            return str(fill_obj.fore_color.rgb), False
    except Exception:
        pass
    return None, False


def _resolve_slide_bg(slide) -> tuple[str | None, bool]:
    """Resolve effective slide background fill (checking slide -> layout -> master)."""
    for owner in (
        slide,
        getattr(slide, "slide_layout", None),
        getattr(getattr(slide, "slide_layout", None), "slide_master", None),
    ):
        if owner is None:
            continue
        bg = getattr(owner, "background", None)
        if bg is None:
            continue
        hex_val, blended = _extract_fill_surface(bg.fill, bg._element)
        if hex_val is not None or blended:
            return hex_val, blended
    return None, False


def _estimate_textframe_height(sh, box_w_in: float) -> float:
    """Estimate rendered height (in inches) of a python-pptx text_frame."""
    total_h = 0.04
    for p in sh.text_frame.paragraphs:
        txt = p.text
        # Resolve font size from paragraph or first run
        pt = 14.0
        bold = bool(p.font.bold)
        if p.font.size is not None:
            pt = p.font.size.pt
        elif p.runs and p.runs[0].font.size is not None:
            pt = p.runs[0].font.size.pt
            bold = bool(p.runs[0].font.bold)
        ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) and p.line_spacing > 0.5 else 1.20
        lines = estimate_wrapped_lines(txt, box_w_in, pt, bold=bold)
        total_h += lines * (pt / 72.0) * ls
    return total_h


def _estimate_table_height(sh) -> float:
    """Estimate rendered height (in inches) of a table accounting for cell wrapping."""
    tbl = sh.table
    col_ws = [c.width / 914400.0 for c in tbl.columns]
    total_h = 0.0

    for row in tbl.rows:
        row_h = max(0.0, row.height / 914400.0)
        for ci, cell in enumerate(row.cells):
            if getattr(cell, "is_spanned", False):
                continue
            span_w = max(1, getattr(cell, "span_width", 1))
            span_h = max(1, getattr(cell, "span_height", 1))
            cw = sum(col_ws[ci : ci + span_w]) if ci < len(col_ws) else 1.5
            ml = (cell.margin_left if cell.margin_left is not None else 91440) / 914400.0
            mr = (cell.margin_right if cell.margin_right is not None else 91440) / 914400.0
            mt = (cell.margin_top if cell.margin_top is not None else 45720) / 914400.0
            mb = (cell.margin_bottom if cell.margin_bottom is not None else 45720) / 914400.0
            inner_w = max(0.25, cw - ml - mr)

            cell_h = mt + mb
            for p in cell.text_frame.paragraphs:
                txt = p.text
                pt = 12.0
                bold = bool(p.font.bold)
                if p.font.size is not None:
                    pt = p.font.size.pt
                else:
                    run_pts = [run.font.size.pt for run in p.runs if run.font.size is not None]
                    if run_pts:
                        pt = max(run_pts)
                    if any(run.font.bold for run in p.runs):
                        bold = True
                ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) and p.line_spacing > 0.5 else 1.15
                lines = estimate_wrapped_lines(txt, inner_w, pt, bold=bold)
                cell_h += lines * (pt / 72.0) * ls
                if p.space_before is not None:
                    cell_h += p.space_before / 914400.0
                if p.space_after is not None:
                    cell_h += p.space_after / 914400.0

            row_h = max(row_h, cell_h / span_h)
        total_h += row_h

    return total_h


def _is_decorative_mask_or_orb(sh, r: Rect, nat_w: int, nat_h: int, w_in: float, h_in: float) -> bool:
    """Return True for intentional ambient glow orbs or thin feathered PNG edge masks."""
    try:
        ctype = sh.image.content_type
    except Exception:
        ctype = ""

    if ctype == "image/png":
        if (nat_w, nat_h) in _DECORATIVE_MASK_SIZES:
            return True
        # Thin feathered alpha-mask strip (e.g. <= 40 px on short edge, high aspect ratio)
        short_px, long_px = min(nat_w, nat_h), max(nat_w, nat_h)
        if short_px <= 40 and (long_px / max(1, short_px)) >= 4.0:
            return True
        # Large square ambient glow orb or canvas-bleeding overlay
        if nat_w == nat_h and abs(r.w - r.h) < 0.05 and r.w >= 2.0:
            return True
        if r.x < -0.02 or r.y < -0.02 or r.right > w_in + 0.02 or r.bottom > h_in + 0.02:
            return True
    return False


def validate_file(pptx_path: Path) -> tuple[list[str], list[str], float]:
    errors: list[str] = []
    warnings: list[str] = []

    if not pptx_path.exists():
        return [f"File not found: {pptx_path}"], [], 0.0

    prs = Presentation(str(pptx_path))
    w_in = prs.slide_width / 914400.0
    h_in = prs.slide_height / 914400.0
    if abs(w_in - 13.333) > 0.03 or abs(h_in - 7.5) > 0.03:
        errors.append(f"Non-standard canvas {w_in:.3f}x{h_in:.3f} in (expected 13.333x7.500 in)")

    ws_samples: list[float] = []
    prev_layout_fp: tuple[int, tuple[tuple[float, float, float, float], ...], bool, bool] | None = None

    for s_idx, slide in enumerate(prs.slides, 1):
        text_items: list[tuple[str, Rect, float, str]] = []  # (name, rect, est_h, snippet)
        chart_table_items: list[tuple[str, str, Rect]] = []  # (kind, name, rect)
        card_rects: list[tuple[str, Rect]] = []
        fg_rects: list[Rect] = []
        # Surface containers in z-order: (z_idx, name, rect, solid_hex, is_blended)
        surface_containers: list[tuple[int, str, Rect, str | None, bool]] = []
        fp_cards: list[tuple[float, float, float, float]] = []
        slide_has_chart = False
        slide_has_table = False
        slide_bg_hex, slide_bg_blended = _resolve_slide_bg(slide)

        for z_idx, sh in enumerate(slide.shapes):
            r = _shape_rect(sh)
            is_picture = sh.shape_type == 13
            is_chart = sh.has_chart
            is_table = sh.has_table
            is_textbox = sh.has_text_frame and not is_table and not is_chart and sh.shape_type == 17
            is_autoshape = sh.shape_type == 1

            # 1. Bounds & footer encroachment (skip intentionally oversized background glow pictures)
            if not is_picture:
                if r.right > w_in + 0.08 or r.bottom > h_in + 0.08 or r.x < -0.08 or r.y < -0.08:
                    errors.append(
                        f"Slide {s_idx}: shape '{sh.name}' out of bounds "
                        f"({r.x:.2f},{r.y:.2f} -> {r.right:.2f},{r.bottom:.2f})"
                    )
                if r.y < 6.90 and r.bottom > 7.03:
                    errors.append(
                        f"Slide {s_idx}: shape '{sh.name}' encroaches footer zone (bottom={r.bottom:.2f} in)"
                    )

            # Classify foreground elements for overlap & whitespace checks
            if is_chart:
                slide_has_chart = True
                chart_table_items.append(("chart", sh.name, r))
                fg_rects.append(r)
            elif is_table:
                slide_has_table = True
                chart_table_items.append(("table", sh.name, r))
                fg_rects.append(r)
                # Table cell wrap height explosion check
                est_table_h = _estimate_table_height(sh)
                if r.y + est_table_h > 6.95:
                    errors.append(
                        f"Slide {s_idx}: table '{sh.name}' wrapped height overflow "
                        f"(y={r.y:.2f} + est_h={est_table_h:.2f} = {r.y + est_table_h:.2f} in > 6.95 in)"
                    )
            elif is_autoshape:
                fill_hex, is_blended = _extract_fill_surface(sh.fill, sh._element)
                # Sub-1pt thin hairline warning (solid-filled thin rectangle)
                if sh.fill.type == MSO_FILL.SOLID:
                    w_pt = r.w * 72.0
                    h_pt = r.h * 72.0
                    min_pt = min(w_pt, h_pt)
                    max_pt = max(w_pt, h_pt)
                    if 0.0 < min_pt < 0.98 and max_pt >= 18.0:
                        warnings.append(
                            f"Slide {s_idx}: sub-1pt hairline '{sh.name}' ({min_pt:.2f} pt < 1.0 pt) "
                            "— may vanish in macOS QuickLook/Keynote"
                        )
                # Track non-transparent shapes as potential contrast surfaces
                if r.w >= 0.30 and r.h >= 0.20 and (fill_hex is not None or is_blended):
                    surface_containers.append((z_idx, sh.name, r, fill_hex, is_blended))
                # Ignore 1px rules/hairlines as cards, but count substantial cards/badges
                if r.w >= 0.70 and r.h >= 0.32:
                    card_rects.append((sh.name, r))
                    fg_rects.append(r)
                # Substantial cards for coarse layout fingerprint
                if r.w >= 1.20 and r.h >= 0.80:
                    fp_cards.append((
                        round(r.x * 2.0) / 2.0,
                        round(r.y * 2.0) / 2.0,
                        round(r.w * 2.0) / 2.0,
                        round(r.h * 2.0) / 2.0,
                    ))
            elif is_picture:
                # Exclude huge ambient glow orbs (bleeding off canvas or huge square orbs >= 2.0 in)
                if r.x >= -0.02 and r.right <= w_in + 0.02 and r.y >= -0.02 and r.bottom <= h_in + 0.02:
                    if not (abs(r.w - r.h) < 0.05 and r.w >= 2.0):
                        fg_rects.append(r)
                # Raster picture aspect-ratio drift soft warning (> 10%)
                try:
                    img = sh.image
                    ctype = img.content_type or ""
                    nat_w, nat_h = img.size
                except Exception:
                    ctype, nat_w, nat_h = "", 0, 0
                is_raster = ctype.startswith("image/") and not any(
                    v in ctype for v in ("svg", "wmf", "emf")
                )
                if (
                    is_raster
                    and nat_w > 0
                    and nat_h > 0
                    and r.w > 0.01
                    and r.h > 0.01
                    and not _is_decorative_mask_or_orb(sh, r, nat_w, nat_h, w_in, h_in)
                ):
                    placed_ar = r.w / r.h
                    nat_ar = nat_w / nat_h
                    drift = abs((placed_ar / nat_ar) - 1.0)
                    if drift > 0.10:
                        warnings.append(
                            f"Slide {s_idx}: picture '{sh.name}' aspect-ratio drift {drift * 100:.1f}% "
                            f"(placed {r.w:.2f}x{r.h:.2f} in vs native {nat_w}x{nat_h} px)"
                        )

            if sh.has_text_frame and not is_table and not is_chart:
                full_text = sh.text_frame.text.strip()
                if not full_text:
                    continue

                # AI slop clichés
                for bad in AI_SLOP_BLACKLIST:
                    if bad in full_text:
                        errors.append(f"Slide {s_idx}: contains banned AI cliché '{bad}'")

                # Bare-noun titles on content slides
                if s_idx >= 2 and r.y < 1.35:
                    first_line = full_text.splitlines()[0].strip().lower()
                    if first_line in BARE_NOUN_TITLES:
                        errors.append(
                            f"Slide {s_idx}: generic bare-noun title '{full_text.splitlines()[0].strip()}' "
                            "(use assertion title)"
                        )

                # Soft speaker-anchor density warning
                non_empty_lines = [ln for ln in full_text.splitlines() if ln.strip()]
                if len(full_text) > 160 or len(non_empty_lines) > 6:
                    warnings.append(
                        f"Slide {s_idx}: dense text box ({len(full_text)} chars, {len(non_empty_lines)} lines) "
                        "— consider tightening to anchor points"
                    )

                # Actual-surface WCAG contrast check (two-tier: < 3.0 ERROR, 3.0-4.5 normal text WARN)
                surf_hex: str | None = None
                skip_contrast = False
                if is_autoshape:
                    own_hex, own_blended = _extract_fill_surface(sh.fill, sh._element)
                    if own_blended:
                        skip_contrast = True
                    elif own_hex is not None:
                        surf_hex = own_hex
                if not skip_contrast and surf_hex is None:
                    cx, cy = r.x + r.w * 0.5, r.y + r.h * 0.5
                    enclosing_surf = [
                        c for c in surface_containers
                        if c[0] < z_idx and c[2].x <= cx <= c[2].right and c[2].y <= cy <= c[2].bottom
                    ]
                    if enclosing_surf:
                        _, _, _, c_hex, c_blended = min(enclosing_surf, key=lambda c: c[2].area)
                        if c_blended:
                            skip_contrast = True
                        else:
                            surf_hex = c_hex
                    else:
                        if slide_bg_blended:
                            skip_contrast = True
                        else:
                            surf_hex = slide_bg_hex

                if not skip_contrast and surf_hex is not None:
                    reported_pairs: set[tuple[str, str, str]] = set()
                    for p in sh.text_frame.paragraphs:
                        if not p.text.strip():
                            continue
                        p_fg: str | None = None
                        try:
                            if p.font.color is not None and p.font.color.type == MSO_COLOR_TYPE.RGB:
                                p_fg = str(p.font.color.rgb)
                        except Exception:
                            pass
                        p_pt = p.font.size.pt if p.font.size is not None else None
                        p_bold = bool(p.font.bold)
                        runs = list(p.runs) if p.runs else [None]
                        for run in runs:
                            rtxt = (run.text if run is not None else p.text).strip()
                            if not rtxt:
                                continue
                            fg_hex: str | None = None
                            if run is not None:
                                try:
                                    if run.font.color is not None and run.font.color.type == MSO_COLOR_TYPE.RGB:
                                        fg_hex = str(run.font.color.rgb)
                                except Exception:
                                    pass
                            fg_hex = fg_hex or p_fg
                            if fg_hex is None:
                                continue
                            pt = (
                                run.font.size.pt
                                if (run is not None and run.font.size is not None)
                                else (p_pt if p_pt is not None else 14.0)
                            )
                            bold = bool((run is not None and run.font.bold) or p_bold)
                            is_large = (pt >= 24.0) or (bold and pt >= 18.7)
                            cr = _wcag_contrast(fg_hex, surf_hex)
                            snippet = rtxt[:24]
                            if cr < 3.0:
                                key = ("err", fg_hex, surf_hex)
                                if key not in reported_pairs:
                                    reported_pairs.add(key)
                                    errors.append(
                                        f"Slide {s_idx}: low WCAG contrast in '{sh.name}' ('{snippet}…'): "
                                        f"#{fg_hex} on #{surf_hex} = {cr:.2f}:1 (< 3.0:1)"
                                    )
                            elif not is_large and cr < 4.5:
                                key = ("warn", fg_hex, surf_hex)
                                if key not in reported_pairs:
                                    reported_pairs.add(key)
                                    warnings.append(
                                        f"Slide {s_idx}: WCAG AA normal-text contrast in '{sh.name}' ('{snippet}…'): "
                                        f"#{fg_hex} on #{surf_hex} = {cr:.2f}:1 (< 4.5:1 at {pt:.1f}pt)"
                                    )

                if is_autoshape:
                    # Heuristic only: actual wrapping and autofit differ by renderer.
                    tf = sh.text_frame
                    text_w = max(0.01, r.w - (tf.margin_left + tf.margin_right) / 914400.0)
                    text_h = max(0.0, r.h - (tf.margin_top + tf.margin_bottom) / 914400.0)
                    est_h = _estimate_textframe_height(sh, text_w)
                    if est_h > text_h + 0.22:
                        warnings.append(
                            f"Slide {s_idx}: possible text overflow in shape '{sh.name}': "
                            f"estimated {est_h:.2f} in > available {text_h:.2f} in; "
                            "check rendering and autofit"
                        )

                if is_textbox:
                    est_h = _estimate_textframe_height(sh, r.w)
                    snippet = full_text.splitlines()[0][:24]
                    text_items.append((sh.name, r, est_h, snippet))
                    fg_rects.append(r)

                    # Text-wrap overflow check (conservative margin so single-line slight font diff won't false-alarm)
                    if est_h > r.h + 0.22:
                        errors.append(
                            f"Slide {s_idx}: text overflow in '{sh.name}' ('{snippet}…'): "
                            f"est_h={est_h:.2f} in > box_h={r.h:.2f} in"
                        )

                    # Parent card containment check: if textbox center starts inside a card, ensure it stays inside
                    cx, cy = r.x + r.w * 0.5, r.y + min(r.h * 0.5, 0.15)
                    enclosing = [
                        (cname, cr)
                        for cname, cr in card_rects
                        if cr.x <= cx <= cr.right and cr.y <= cy <= cr.bottom and cr.w >= r.w * 0.85
                    ]
                    if enclosing:
                        # Pick tightest enclosing card
                        cname, cr = min(enclosing, key=lambda x: x[1].area)
                        if r.y + est_h > cr.bottom + 0.12 or r.right > cr.right + 0.08:
                            errors.append(
                                f"Slide {s_idx}: text '{sh.name}' ('{snippet}…') overflows parent card '{cname}' "
                                f"(text_est_bottom={r.y + est_h:.2f} vs card_bottom={cr.bottom:.2f})"
                            )

        # 2. Sibling TextBox-to-TextBox geometric collision check
        for i in range(len(text_items)):
            n1, r1, _, s1 = text_items[i]
            for j in range(i + 1, len(text_items)):
                n2, r2, _, s2 = text_items[j]
                if r1.intersects(r2, tol=0.06):
                    errors.append(
                        f"Slide {s_idx}: text collision between '{n1}' ('{s1}') and '{n2}' ('{s2}')"
                    )

        # 3. Chart/Table collisions (with each other, or with textboxes)
        for i in range(len(chart_table_items)):
            k1, n1, r1 = chart_table_items[i]
            for j in range(i + 1, len(chart_table_items)):
                k2, n2, r2 = chart_table_items[j]
                if r1.intersects(r2, tol=0.06):
                    errors.append(f"Slide {s_idx}: {k1} '{n1}' overlaps {k2} '{n2}'")
            if k1 == "table":
                for tn, tr, _, ts in text_items:
                    if r1.intersects(tr, tol=0.06):
                        errors.append(f"Slide {s_idx}: text '{tn}' ('{ts}') overlaps table '{n1}'")

        # 4. True union whitespace ratio
        ws = compute_whitespace_ratio(fg_rects, w_in, h_in)
        ws_samples.append(ws)
        if ws < 0.15:
            errors.append(f"Slide {s_idx}: severely overcrowded (whitespace={ws * 100:.1f}% < 15%)")
        elif ws < 0.24:
            warnings.append(f"Slide {s_idx}: tight whitespace ({ws * 100:.1f}% < 24%) — consider more breathing room")

        # 4b. Consecutive duplicate layout fingerprint warning (content slides >= 2)
        if s_idx >= 2:
            fp_cards.sort()
            cur_fp = (len(fp_cards), tuple(fp_cards), slide_has_chart, slide_has_table)
            if prev_layout_fp is not None and len(fp_cards) >= 2 and cur_fp == prev_layout_fp:
                warnings.append(
                    f"Slide {s_idx}: consecutive duplicate layout fingerprint with Slide {s_idx - 1} "
                    f"({len(fp_cards)} cards in identical grid) — vary slide skeleton"
                )
            prev_layout_fp = cur_fp

    # 5. XML-level CJK <a:ea> check (slides AND charts)
    with zipfile.ZipFile(pptx_path) as z:
        slide_xmls = sorted(
            [n for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")],
            key=lambda x: int(x.split("slide")[-1].split(".")[0]),
        )
        for idx, sn in enumerate(slide_xmls, 1):
            root = ET.fromstring(z.read(sn))
            missing_ea = 0
            for p in root.iter(f"{{{A_NS}}}p"):
                p_text = "".join(t.text or "" for t in p.iter(f"{{{A_NS}}}t"))
                if not CJK_RE.search(p_text):
                    continue
                has_ea = any(
                    ea.attrib.get("typeface", "").strip() != ""
                    for ea in p.iter(f"{{{A_NS}}}ea")
                )
                if not has_ea:
                    missing_ea += 1
            if missing_ea > 0:
                errors.append(f"Slide {idx}: {missing_ea} CJK paragraph(s) missing explicit <a:ea typeface=.../>")

        chart_xmls = sorted(
            [n for n in z.namelist() if n.startswith("ppt/charts/chart") and n.endswith(".xml")],
            key=lambda x: int(x.split("chart")[-1].split(".")[0]),
        )
        for cn in chart_xmls:
            chart_name = Path(cn).name
            root = ET.fromstring(z.read(cn))
            missing_ea = 0
            for p in root.iter(f"{{{A_NS}}}p"):
                p_text = "".join(t.text or "" for t in p.iter(f"{{{A_NS}}}t"))
                if not CJK_RE.search(p_text):
                    continue
                has_ea = any(
                    ea.attrib.get("typeface", "").strip() != ""
                    for ea in p.iter(f"{{{A_NS}}}ea")
                )
                if not has_ea:
                    missing_ea += 1
            if missing_ea > 0:
                errors.append(
                    f"Chart '{chart_name}': {missing_ea} CJK paragraph(s) missing explicit <a:ea typeface=.../>"
                )
            else:
                # Also check cached chart labels (<c:v>) when chart declares no <a:ea> anywhere
                has_cv_cjk = any(
                    el.text and CJK_RE.search(el.text)
                    for el in root.iter(f"{{{C_NS}}}v")
                )
                if has_cv_cjk:
                    chart_has_ea = any(
                        ea.attrib.get("typeface", "").strip() != ""
                        for ea in root.iter(f"{{{A_NS}}}ea")
                    )
                    if not chart_has_ea:
                        errors.append(
                            f"Chart '{chart_name}': CJK chart labels (<c:v>) missing explicit <a:ea typeface=.../>"
                        )

    min_ws = min(ws_samples) * 100.0 if ws_samples else 100.0
    return errors, warnings, min_ws


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/validate_pptx.py <file1.pptx> [file2.pptx ...]")
        return 2

    any_fail = False
    for arg in sys.argv[1:]:
        p = Path(arg)
        errors, warnings, min_ws = validate_file(p)
        status = "FAIL" if errors else "PASS"
        print(f"[{status}] {p.name} (errors={len(errors)}, warnings={len(warnings)}, min_whitespace={min_ws:.1f}%)")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN : {w}")
        if errors:
            any_fail = True

    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
