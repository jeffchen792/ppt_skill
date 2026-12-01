"""
Automated Gate-4 QA validator for Presentation Design System (.pptx).

Usage:
  .venv/bin/python scripts/validate_pptx.py path/to/deck.pptx [more.pptx ...]

Hard checks (cause non-zero exit):
  1. Canvas must be standard 16:9 (13.333 x 7.500 in, +/-0.03 in).
  2. No shape may overflow slide bounds or collide with bottom page-number zone.
  3. Every paragraph containing CJK characters must explicitly declare <a:ea typeface="..."/>.
  4. No banned AI-slop filler phrases (from ppt-content-storytelling blacklist).
  5. No generic bare-noun titles (e.g., "Results", "研究方法") on content slides.

Soft warnings (reported, do not fail exit code):
  - Text box exceeding 160 chars or 6 non-empty lines (potential slideument).
"""

import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from pptx import Presentation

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


def validate_file(pptx_path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not pptx_path.exists():
        return [f"File not found: {pptx_path}"], []

    prs = Presentation(str(pptx_path))
    w_in = prs.slide_width / 914400.0
    h_in = prs.slide_height / 914400.0
    if abs(w_in - 13.333) > 0.03 or abs(h_in - 7.5) > 0.03:
        errors.append(f"Non-standard canvas {w_in:.3f}x{h_in:.3f} in (expected 13.333x7.500 in)")

    for s_idx, slide in enumerate(prs.slides, 1):
        for sh in slide.shapes:
            left = sh.left / 914400.0
            top = sh.top / 914400.0
            right = (sh.left + sh.width) / 914400.0
            bottom = (sh.top + sh.height) / 914400.0

            # Skip intentionally oversized ambient background glow pictures (which bleed off edges)
            is_picture = sh.shape_type == 13
            if not is_picture:
                if right > w_in + 0.08 or bottom > h_in + 0.08 or left < -0.08 or top < -0.08:
                    errors.append(f"Slide {s_idx}: shape '{sh.name}' out of bounds ({left:.2f},{top:.2f} -> {right:.2f},{bottom:.2f})")
                if top < 6.90 and bottom > 7.03:
                    errors.append(f"Slide {s_idx}: shape '{sh.name}' encroaches footer zone (bottom={bottom:.2f} in)")

            if sh.has_text_frame:
                full_text = sh.text_frame.text.strip()
                if not full_text:
                    continue

                # Check AI slop clichés
                for bad in AI_SLOP_BLACKLIST:
                    if bad in full_text:
                        errors.append(f"Slide {s_idx}: contains banned AI cliché '{bad}'")

                # Check bare-noun titles on content slides (slides >= 2)
                if s_idx >= 2 and top < 1.35:
                    first_line = full_text.splitlines()[0].strip().lower()
                    if first_line in BARE_NOUN_TITLES:
                        errors.append(f"Slide {s_idx}: generic bare-noun title '{full_text.splitlines()[0].strip()}' (use assertion title)")

                # Soft check: speaker-anchor density (skip tables)
                non_empty_lines = [ln for ln in full_text.splitlines() if ln.strip()]
                if len(full_text) > 160 or len(non_empty_lines) > 6:
                    warnings.append(f"Slide {s_idx}: dense text box ({len(full_text)} chars, {len(non_empty_lines)} lines) — consider tightening to anchor points")

    # XML-level CJK <a:ea> check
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
                # Check paragraph defRPr or run rPr for <a:ea typeface="...">
                has_ea = any(
                    ea.attrib.get("typeface", "").strip() != ""
                    for ea in p.iter(f"{{{A_NS}}}ea")
                )
                if not has_ea:
                    missing_ea += 1
            if missing_ea > 0:
                errors.append(f"Slide {idx}: {missing_ea} CJK paragraph(s) missing explicit <a:ea typeface=.../>")

    return errors, warnings


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/validate_pptx.py <file1.pptx> [file2.pptx ...]")
        return 2

    any_fail = False
    for arg in sys.argv[1:]:
        p = Path(arg)
        errors, warnings = validate_file(p)
        status = "FAIL" if errors else "PASS"
        print(f"[{status}] {p.name} (errors={len(errors)}, warnings={len(warnings)})")
        for e in errors:
            print(f"  ERROR: {e}")
        for w in warnings:
            print(f"  WARN : {w}")
        if errors:
            any_fail = True

    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
