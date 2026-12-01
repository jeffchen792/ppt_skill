"""
Automated Gate-4 QA validator for Presentation Design System (.pptx).

Usage:
  .venv/bin/python scripts/validate_pptx.py path/to/deck.pptx [more.pptx ...]

Hard checks (cause non-zero exit):
  1. Canvas must be standard 16:9 (13.333 x 7.500 in, +/-0.03 in).
  2. No shape may overflow slide bounds or collide with bottom page-number zone.
  3. Zero geometric collision between sibling text boxes, tables, and charts.
  4. Zero text-wrap overflow (CJK/Latin estimated height exceeding box or parent card).
  5. Severe overcrowding block (true union whitespace < 15%).
  6. Every paragraph containing CJK characters must explicitly declare <a:ea typeface="..."/>.
  7. No banned AI-slop filler phrases or generic bare-noun titles on content slides.

Soft warnings (reported, do not fail exit code):
  - Low whitespace (< 24% on content slides).
  - Dense text box (> 160 chars or > 6 non-empty lines).
"""

from __future__ import annotations

import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from pptx import Presentation

# Allow running from repo root or scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout_engine import (  # noqa: E402
    Rect,
    compute_whitespace_ratio,
    estimate_wrapped_lines,
)

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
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


def _shape_rect(sh) -> Rect:
    return Rect(
        sh.left / 914400.0,
        sh.top / 914400.0,
        sh.width / 914400.0,
        sh.height / 914400.0,
    )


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

    for s_idx, slide in enumerate(prs.slides, 1):
        text_items: list[tuple[str, Rect, float, str]] = []  # (name, rect, est_h, snippet)
        chart_table_items: list[tuple[str, str, Rect]] = []  # (kind, name, rect)
        card_rects: list[tuple[str, Rect]] = []
        fg_rects: list[Rect] = []

        for sh in slide.shapes:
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
                chart_table_items.append(("chart", sh.name, r))
                fg_rects.append(r)
            elif is_table:
                chart_table_items.append(("table", sh.name, r))
                fg_rects.append(r)
            elif is_autoshape:
                # Ignore 1px rules/hairlines as cards, but count substantial cards/badges
                if r.w >= 0.70 and r.h >= 0.32:
                    card_rects.append((sh.name, r))
                    fg_rects.append(r)
            elif is_picture:
                # Exclude huge ambient glow orbs (bleeding off canvas or huge square orbs >= 2.2 in)
                if r.x >= -0.02 and r.right <= w_in + 0.02 and r.y >= -0.02 and r.bottom <= h_in + 0.02:
                    if not (abs(r.w - r.h) < 0.05 and r.w >= 2.0):
                        fg_rects.append(r)

            if sh.has_text_frame and not is_table:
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

    # 5. XML-level CJK <a:ea> check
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
