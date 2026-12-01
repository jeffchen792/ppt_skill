"""
Top-Journal Scientific Diagram Builder (SVG + Draw.io Dual Export).

Reads `diagram_palettes.journal_pastel_blocks` from `config/themes.json`
and builds publication-grade research pipelines (Type A: 4-Step Phase Containers)
and architecture schematics (Type B: Dashed Containers + Zoom-in Callouts).

Zero external dependencies (Python stdlib only).

Usage:
  .venv/bin/python .agents/skills/diagram-design/scripts/diagram_builder.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path(__file__).resolve().parents[4]
THEMES_PATH = REPO_ROOT / "config" / "themes.json"
EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"

FONT_SANS = "'Helvetica Neue', 'PingFang TC', 'Noto Sans TC', Arial, sans-serif"
FONT_MONO = "'Menlo', 'JetBrains Mono', monospace"


def load_diagram_palette(name: str = "journal_pastel_blocks") -> dict:
    data = json.loads(THEMES_PATH.read_text(encoding="utf-8"))
    return data["diagram_palettes"][name]


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


class DiagramCanvas:
    """Dual-target (SVG + Draw.io mxGraph) scientific diagram builder."""

    def __init__(self, width: float, height: float, palette_name: str = "journal_pastel_blocks"):
        self.w = width
        self.h = height
        self.pal = load_diagram_palette(palette_name)
        self.svg_defs: list[str] = []
        self.svg_layers: dict[str, list[str]] = {
            "bg": [],
            "containers": [],
            "arrows": [],
            "nodes": [],
            "labels": [],
        }
        self._markers: dict[str, str] = {}
        self._drawio_cells: list[str] = []
        self._cell_id = 2

        # Clean paper background
        bg = self.pal["canvas_bg"]
        self.svg_layers["bg"].append(
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="{bg}" />'
        )

    def _next_id(self) -> int:
        cid = self._cell_id
        self._cell_id += 1
        return cid

    def _role(self, role: str) -> dict:
        return self.pal["roles"].get(role, self.pal["roles"]["backbone"])

    def _ensure_marker(self, color: str) -> str:
        key = color.lstrip("#").lower()
        if key not in self._markers:
            mid = f"arr_{key}"
            self._markers[key] = mid
            self.svg_defs.append(
                f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" '
                f'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
                f'<path d="M 0 1.2 L 9.2 5 L 0 8.8 z" fill="{color}"/>'
                f'</marker>'
            )
        return self._markers[key]

    def _svg_multiline_text(
        self,
        cx: float,
        cy: float,
        lines: Sequence[str],
        font_size: float,
        color: str,
        bold: bool = False,
        font_family: str = FONT_SANS,
        anchor: str = "middle",
        line_h_factor: float = 1.28,
    ) -> str:
        lh = font_size * line_h_factor
        start_y = cy - (len(lines) - 1) * lh / 2.0
        weight = "700" if bold else "500"
        parts = [
            f'<text x="{cx:.1f}" y="{start_y:.1f}" text-anchor="{anchor}" '
            f'dominant-baseline="central" font-family="{font_family}" '
            f'font-size="{font_size}" font-weight="{weight}" fill="{color}">'
        ]
        for idx, ln in enumerate(lines):
            dy = "0" if idx == 0 else f"{lh:.1f}"
            parts.append(f'<tspan x="{cx:.1f}" dy="{dy}">{_esc(ln)}</tspan>')
        parts.append("</text>")
        return "".join(parts)

    def _add_drawio_rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        value: str,
        fill: str,
        stroke: str,
        stroke_w: float = 1.4,
        rounded: bool = True,
        dashed: bool = False,
        font_size: float = 12,
        bold: bool = False,
        valign: str = "middle",
        font_color: str | None = None,
    ) -> int:
        cid = self._next_id()
        fc = font_color or self.pal["ink"]
        style = (
            f"rounded={'1' if rounded else '0'};whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_w};"
            f"dashed={'1' if dashed else '0'};fontSize={font_size};"
            f"fontStyle={'1' if bold else '0'};fontColor={fc};verticalAlign={valign};"
            f"fontFamily=Helvetica Neue;"
        )
        val_html = _esc(value).replace("\n", "&lt;br&gt;")
        self._drawio_cells.append(
            f'<mxCell id="{cid}" value="{val_html}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/>'
            f'</mxCell>'
        )
        return cid

    # ── High-Level Diagram Primitives ─────────────────────────────────────────

    def title_banner(self, x: float, y: float, title: str, subtitle: str = ""):
        ink = self.pal["ink"]
        muted = self.pal["ink_muted"]
        self.svg_layers["labels"].append(
            f'<rect x="{x:.1f}" y="{y - 8:.1f}" width="10" height="10" rx="2" fill="{ink}"/>'
            f'<text x="{x + 18:.1f}" y="{y + 1:.1f}" font-family="{FONT_SANS}" '
            f'font-size="16" font-weight="700" fill="{ink}">{_esc(title)}</text>'
        )
        if subtitle:
            self.svg_layers["labels"].append(
                f'<text x="{x + 18:.1f}" y="{y + 20:.1f}" font-family="{FONT_SANS}" '
                f'font-size="11.5" font-weight="500" fill="{muted}">{_esc(subtitle)}</text>'
            )

    def phase_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        step_title: str,
        bar_h: float = 30.0,
        rx: float = 10.0,
    ):
        """Type A (IMG_5316) rounded phase container with integrated bottom Step footer bar."""
        pf = self.pal["containers"]["phase_frame"]
        pb = self.pal["phase_bar"]
        clip_id = f"clip_phase_{self._next_id()}"
        self.svg_defs.append(
            f'<clipPath id="{clip_id}">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"/>'
            f'</clipPath>'
        )
        bar_y = y + h - bar_h
        self.svg_layers["containers"].append(
            f'<g>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{pf["fill"]}" stroke="none"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'<rect x="{x:.1f}" y="{bar_y:.1f}" width="{w:.1f}" height="{bar_h:.1f}" fill="{pb["fill"]}"/>'
            f'<line x1="{x:.1f}" y1="{bar_y:.1f}" x2="{x + w:.1f}" y2="{bar_y:.1f}" '
            f'stroke="{pb["stroke"]}" stroke-width="1.3"/>'
            f'</g>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="none" stroke="{pf["stroke"]}" stroke-width="1.6"/>'
            f'{self._svg_multiline_text(x + w / 2.0, bar_y + bar_h / 2.0, [step_title], 13.0, pb["text"], bold=True)}'
            f'</g>'
        )
        self._add_drawio_rect(x, y, w, h, "", pf["fill"], pf["stroke"], 1.6, True)
        self._add_drawio_rect(x, bar_y, w, bar_h, step_title, pb["fill"], pb["stroke"], 1.3, False, False, 12.5, True)

    def dashed_container(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        style: str = "outer_cool",
        label: str = "",
        label_pos: str = "top_left",
        rx: float = 16.0,
    ):
        """Type B (IMG_5317) soft-tinted dashed outer/zoom container."""
        st = self.pal["containers"].get(style, self.pal["containers"]["outer_cool"])
        dash_attr = f' stroke-dasharray="{st["dash"]}"' if st.get("dash") else ""
        self.svg_layers["containers"].append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.8"{dash_attr}/>'
        )
        if label:
            ink = self.pal["ink"]
            if label_pos == "left_vertical":
                lx, ly = x + 15.0, y + h / 2.0
                self.svg_layers["labels"].append(
                    f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="central" '
                    f'transform="rotate(-90 {lx:.1f} {ly:.1f})" font-family="{FONT_SANS}" '
                    f'font-size="13" font-weight="700" fill="{ink}">{_esc(label)}</text>'
                )
            elif label_pos == "right_vertical":
                lx, ly = x + w - 15.0, y + h / 2.0
                self.svg_layers["labels"].append(
                    f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="central" '
                    f'transform="rotate(90 {lx:.1f} {ly:.1f})" font-family="{FONT_SANS}" '
                    f'font-size="13" font-weight="700" fill="{ink}">{_esc(label)}</text>'
                )
            elif label_pos == "bottom_center":
                self.svg_layers["labels"].append(
                    self._svg_multiline_text(x + w / 2.0, y + h - 14.0, [label], 12.5, ink, bold=True)
                )
            else:
                self.svg_layers["labels"].append(
                    f'<text x="{x + 14:.1f}" y="{y + 20:.1f}" font-family="{FONT_SANS}" '
                    f'font-size="12.5" font-weight="700" fill="{ink}">{_esc(label)}</text>'
                )
        self._add_drawio_rect(x, y, w, h, label if label_pos == "top_left" else "", st["fill"], st["stroke"], 1.8, True, True, 12, True, "top")

    def node(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        subtitle: str = "",
        role: str = "backbone",
        strong: bool = False,
        rx: float = 7.0,
        font_size: float = 12.0,
        badge: str = "",
        dashed: bool = False,
    ):
        """Pastel-filled node with crisp same-hue stroke and pure ink text."""
        r = self._role(role)
        fill = r["fill_strong"] if strong else r["fill"]
        stroke = r["stroke"]
        ink = self.pal["ink"]
        muted = self.pal["ink_muted"]
        dash_attr = ' stroke-dasharray="5,3"' if dashed else ""

        svg_parts = [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.4"{dash_attr}/>'
        ]
        cx = x + w / 2.0
        if subtitle:
            t_lines = title.split("\n")
            s_lines = subtitle.split("\n")
            cy_t = y + h * 0.36
            cy_s = y + h * 0.70
            sub_col = ink if strong else muted
            svg_parts.append(self._svg_multiline_text(cx, cy_t, t_lines, font_size, ink, bold=True))
            svg_parts.append(self._svg_multiline_text(cx, cy_s, s_lines, max(9.5, font_size - 2.0), sub_col, bold=False))
        else:
            svg_parts.append(self._svg_multiline_text(cx, y + h / 2.0, title.split("\n"), font_size, ink, bold=True))

        if badge:
            bx = x + w - 28.0
            by = y + 5.0
            svg_parts.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="23" height="14" rx="4" '
                f'fill="{stroke}"/>'
                f'<text x="{bx + 11.5:.1f}" y="{by + 7.2:.1f}" text-anchor="middle" '
                f'dominant-baseline="central" font-family="{FONT_MONO}" font-size="8.2" '
                f'font-weight="700" fill="#FFFFFF">{_esc(badge)}</text>'
            )

        self.svg_layers["nodes"].append("".join(svg_parts))
        full_val = f"{title}\n{subtitle}" if subtitle else title
        self._add_drawio_rect(x, y, w, h, full_val, fill, stroke, 1.4, True, dashed, font_size, True)

    def trapezoid(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        role: str = "hero_tunable",
        direction: str = "down",
        inset: float = 14.0,
        font_size: float = 12.0,
    ):
        """Symmetric trapezoid for Down-sampling / Up-sampling / Funnel blocks (IMG_5317)."""
        r = self._role(role)
        fill = r["fill_strong"]
        stroke = r["stroke"]
        ink = self.pal["ink"]
        if direction == "down":
            pts = [(x, y), (x + w, y), (x + w - inset, y + h), (x + inset, y + h)]
        else:
            pts = [(x + inset, y), (x + w - inset, y), (x + w, y + h), (x, y + h)]
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        self.svg_layers["nodes"].append(
            f'<polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'{self._svg_multiline_text(x + w / 2.0, y + h / 2.0, label.split("\n"), font_size, ink, bold=True)}'
        )
        self._add_drawio_rect(x, y, w, h, label, fill, stroke, 1.4, False, False, font_size, True)

    def op_circle(self, cx: float, cy: float, r: float = 11.0, symbol: str = "+", role: str = "neutral_white"):
        """Crisp mathematical operator circle (⊕, ⊗, Σ, σ, S)."""
        col = self._role(role)
        ink = self.pal["ink"]
        self.svg_layers["nodes"].append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col["fill"]}" stroke="{col["stroke"]}" stroke-width="1.5"/>'
            f'<text x="{cx:.1f}" y="{cy + 0.5:.1f}" text-anchor="middle" dominant-baseline="central" '
            f'font-family="{FONT_SANS}" font-size="{r * 1.32:.1f}" font-weight="700" fill="{ink}">{_esc(symbol)}</text>'
        )

    def ortho_arrow(
        self,
        points: Sequence[tuple[float, float]],
        role: str = "backbone",
        dashed: bool = False,
        width: float = 1.8,
        arrow_end: bool = True,
        label: str = "",
        label_pos: tuple[float, float] | None = None,
    ):
        """Orthogonal polyline connector with role-matched arrow color."""
        col = self._role(role)["arrow"]
        mid = self._ensure_marker(col)
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        dash_attr = ' stroke-dasharray="5,3"' if dashed else ""
        end_attr = f' marker-end="url(#{mid})"' if arrow_end else ""
        self.svg_layers["arrows"].append(
            f'<polyline points="{pts_str}" fill="none" stroke="{col}" '
            f'stroke-width="{width}" stroke-linejoin="round"{dash_attr}{end_attr}/>'
        )
        if label:
            lx, ly = label_pos if label_pos else (
                (points[0][0] + points[-1][0]) / 2.0,
                (points[0][1] + points[-1][1]) / 2.0 - 10.0,
            )
            self.svg_layers["labels"].append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="{self.pal["ink"]}">{_esc(label)}</text>'
            )

        # Draw.io edge with explicit sourcePoint / targetPoint + intermediate waypoints
        cid = self._next_id()
        style = (
            f"edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;"
            f"strokeColor={col};strokeWidth={width};dashed={'1' if dashed else '0'};"
            f"endArrow={'classic' if arrow_end else 'none'};"
        )
        x0, y0 = points[0]
        x1, y1 = points[-1]
        wp_xml = ""
        if len(points) > 2:
            pts_xml = "".join(f'<mxPoint x="{px:.1f}" y="{py:.1f}"/>' for px, py in points[1:-1])
            wp_xml = f'<Array as="points">{pts_xml}</Array>'
        self._drawio_cells.append(
            f'<mxCell id="{cid}" value="{_esc(label)}" style="{style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry">'
            f'<mxPoint x="{x0:.1f}" y="{y0:.1f}" as="sourcePoint"/>'
            f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="targetPoint"/>'
            f'{wp_xml}</mxGeometry></mxCell>'
        )

    def zoom_callout(
        self,
        src_top: tuple[float, float],
        src_bot: tuple[float, float],
        dst_top: tuple[float, float],
        dst_bot: tuple[float, float],
        role: str = "hero_tunable",
    ):
        """Signature IMG_5317 pair of dashed diagonal callout lines linking backbone to zoom panel."""
        col = self._role(role)["stroke"]
        for (x1, y1), (x2, y2) in ((src_top, dst_top), (src_bot, dst_bot)):
            self.svg_layers["arrows"].append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{col}" stroke-width="1.5" stroke-dasharray="6,4" opacity="0.88"/>'
            )

    def block_arrow(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        direction: str = "right",
        role: str = "neutral_white",
    ):
        """Open chevron block arrow between pipeline stages (IMG_5316)."""
        r = self._role(role)
        if direction == "right":
            hw = min(w * 0.42, 16.0)
            sh = h * 0.28
            pts = [
                (x, y + sh), (x + w - hw, y + sh), (x + w - hw, y),
                (x + w, y + h / 2.0),
                (x + w - hw, y + h), (x + w - hw, y + h - sh), (x, y + h - sh),
            ]
        else:
            hh = min(h * 0.45, 14.0)
            sw = w * 0.28
            pts = [
                (x + sw, y), (x + w - sw, y), (x + w - sw, y + h - hh),
                (x + w, y + h - hh), (x + w / 2.0, y + h),
                (x, y + h - hh), (x + sw, y + h - hh),
            ]
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        self.svg_layers["arrows"].append(
            f'<polygon points="{pts_str}" fill="{r["fill"]}" stroke="{r["stroke"]}" stroke-width="1.4" stroke-linejoin="round"/>'
        )

    def legend_box(self, x: float, y: float, w: float, h: float, items: Sequence[tuple[str, str, str]]):
        """Dashed corner legend box: items = [(kind, symbol_or_role, description), ...]."""
        ink = self.pal["ink"]
        self.svg_layers["containers"].append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
            f'fill="#FFFFFF" fill-opacity="0.72" stroke="#33475B" stroke-width="1.4" stroke-dasharray="5,3"/>'
        )
        step = h / (len(items) + 0.5)
        for idx, (kind, token, desc) in enumerate(items):
            cy = y + step * (idx + 0.75)
            if kind == "role":
                r = self._role(token)
                self.svg_layers["nodes"].append(
                    f'<rect x="{x + 14:.1f}" y="{cy - 7:.1f}" width="22" height="14" rx="4" '
                    f'fill="{r["fill_strong"]}" stroke="{r["stroke"]}" stroke-width="1.3"/>'
                )
            else:
                self.op_circle(x + 25.0, cy, r=8.5, symbol=token)
            self.svg_layers["labels"].append(
                f'<text x="{x + 46:.1f}" y="{cy + 0.5:.1f}" dominant-baseline="central" '
                f'font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{ink}">{_esc(desc)}</text>'
            )

    def render_svg(self) -> str:
        defs_xml = f"<defs>{''.join(self.svg_defs)}</defs>" if self.svg_defs else ""
        body = "".join(
            "".join(self.svg_layers[layer])
            for layer in ("bg", "containers", "arrows", "nodes", "labels")
        )
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'{defs_xml}\n{body}\n</svg>\n'
        )

    def render_drawio(self, diagram_name: str = "Scientific Diagram") -> str:
        cells = "\n        ".join(self._drawio_cells)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<mxfile host="app.diagrams.net" agent="diagram-design-skill">\n'
            f'  <diagram name="{_esc(diagram_name)}" id="diag_1">\n'
            f'    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" '
            f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{int(self.w)}" pageHeight="{int(self.h)}">\n'
            f'      <root>\n'
            f'        <mxCell id="0"/>\n'
            f'        <mxCell id="1" parent="0"/>\n'
            f'        {cells}\n'
            f'      </root>\n'
            f'    </mxGraphModel>\n'
            f'  </diagram>\n'
            f'</mxfile>\n'
        )

    def save(self, stem_path: Path, diagram_name: str = "Scientific Diagram") -> tuple[Path, Path]:
        svg_path = stem_path.with_suffix(".svg")
        drawio_path = stem_path.with_suffix(".drawio")
        svg_path.write_text(self.render_svg(), encoding="utf-8")
        drawio_path.write_text(self.render_drawio(diagram_name), encoding="utf-8")
        return svg_path, drawio_path


# ─────────────────────────────────────────────────────────────────────────────
# Showcase Demos (Type A: 4-Step Pipeline + Type B: Dashed Zoom-in Architecture)
# ─────────────────────────────────────────────────────────────────────────────
def build_demo_type_a_pipeline(out_stem: Path) -> tuple[Path, Path]:
    """Type A (IMG_5316 style): 4-Step Phase Container Materials Research Pipeline."""
    d = DiagramCanvas(1120, 680)
    d.title_banner(
        28, 30,
        "Atomistic Na-Ion Storage Pipeline — Halogenated Nanographene Anodes",
        "Type A: 4-Step Phase Containers (config/themes.json -> journal_pastel_blocks)",
    )

    # Top-Left: Step 1 (x=28, y=68, w=510, h=152)
    d.phase_box(28, 68, 510, 152, "Step 1: DFT Dataset Construction (VASP)")
    d.node(48, 86, 146, 86, "Initial Structures", "6F / 6Cl / Pure HBC\nLattice 0.9–1.1×", role="backbone")
    d.node(214, 86, 150, 86, "Close-Contact Scan", "+1,200 repulsion\nframes (Na–Na)", role="hero_tunable", strong=True, badge="KEY")
    d.node(384, 86, 134, 86, "6,112 Frames", "Energy & Force\nDFT Labels", role="feature_mint")
    d.ortho_arrow([(194, 129), (214, 129)], role="backbone")
    d.ortho_arrow([(364, 129), (384, 129)], role="hero_tunable")

    # Mid-Left: Step 2 (x=28, y=236, w=510, h=188)
    d.phase_box(28, 236, 510, 188, "Step 2: Local Environment & Descriptor")
    d.node(48, 256, 142, 118, "Atomic Coord.", "C, H, F/Cl, Na\nrcut = 8.0 Å", role="backbone")
    d.block_arrow(200, 301, 28, 28, direction="right")
    d.node(238, 256, 134, 118, "Se_e2_a Graph", "2-body Smooth\nEmbedding Net", role="transform_lilac")
    d.block_arrow(382, 301, 28, 28, direction="right")
    d.node(420, 256, 98, 118, "Descriptor\nMatrix D", "Symmetry\nInvariant", role="feature_mint")

    # Vertical connector Step 1 -> Step 2
    d.ortho_arrow([(451, 220), (451, 236)], role="backbone")

    # Right Column: Step 3 (x=558, y=68, w=534, h=356)
    d.phase_box(558, 68, 534, 356, "Step 3: DeepMD Training & Active Feedback")
    d.node(584, 92, 270, 56, "Descriptor Embedding Network", "3-layer MLP (25 → 50 → 100)", role="transform_lilac")
    d.node(584, 168, 270, 56, "Fitting Network (Energy & Force)", "240 × 3 ResNet · 3M steps", role="backbone", strong=True)
    d.node(584, 244, 270, 56, "Model Validation Gate", "Force RMSE = 0.115 eV/Å (R²=0.984)", role="compute_amber")
    d.node(584, 320, 270, 54, "Frozen DeepMD Potential (.pb)", "Ready for 1,920-atom LAMMPS", role="feature_mint")

    # Feedback loop on right of Step 3 (like IMG_5316 Explanation Network Update/Compare loop!)
    d.node(916, 136, 152, 62, "Active Sampling", "High-loading MD\nuncertainty check", role="hero_tunable")
    d.node(916, 236, 152, 62, "VASP Relabel", "Fix Na–Na overlap\noutliers", role="hero_tunable", strong=True)

    d.ortho_arrow([(719, 148), (719, 168)], role="backbone")
    d.ortho_arrow([(719, 224), (719, 244)], role="backbone")
    d.ortho_arrow([(719, 300), (719, 320)], role="feature_mint")
    d.ortho_arrow([(854, 272), (916, 272)], role="hero_tunable", label="Fail", label_pos=(885, 260))
    d.ortho_arrow([(992, 236), (992, 198)], role="hero_tunable")
    d.ortho_arrow([(992, 136), (992, 118), (854, 118)], role="hero_tunable", label="Retrain", label_pos=(926, 106))

    # Cross-phase arrow Step 2 -> Step 3
    d.block_arrow(535, 300, 28, 28, direction="right", role="backbone")

    # Bottom Full-Width: Step 4 (x=28, y=444, w=1064, h=212)
    d.phase_box(28, 444, 1064, 212, "Step 4: Open-System GCMC + NPT Screening & Mechanism Analysis")
    d.node(52, 474, 200, 128, "Hybrid GCMC + NPT", "1,000 cycles @ 300 K\nμ = -0.18 eV\n1,920-atom supercell", role="backbone")
    d.trapezoid(284, 492, 150, 92, "Capacity &\nStrain Filter", role="feature_mint", direction="down", inset=16)
    d.node(470, 470, 265, 62, "6F-HBC: ~230 mAh/g (Hero)", "Lz +31.4% · Desodiation +1.8%", role="hero_tunable", strong=True)
    d.node(470, 546, 265, 62, "6Cl-HBC: ~110 mAh/g (Locked)", "XY Rearrangement · +13.3% residual", role="backbone")
    d.node(786, 474, 280, 128, "Physical Mechanism Map", "Edge-dominated adsorption (85%+)\nFluorination boosts high-μ uptake\nwith reversible vertical breathing", role="compute_amber")

    d.ortho_arrow([(719, 424), (719, 444)], role="feature_mint")
    d.ortho_arrow([(252, 538), (291, 538)], role="backbone")
    d.ortho_arrow([(429, 520), (452, 520), (452, 501), (470, 501)], role="hero_tunable")
    d.ortho_arrow([(423, 554), (452, 554), (452, 577), (470, 577)], role="backbone")
    d.ortho_arrow([(735, 501), (760, 501), (760, 524), (786, 524)], role="hero_tunable")
    d.ortho_arrow([(735, 577), (760, 577), (760, 552), (786, 552)], role="backbone")

    return d.save(out_stem, "Type A 4-Step Pipeline")


def build_demo_type_b_zoomin(out_stem: Path) -> tuple[Path, Path]:
    """Type B (IMG_5317 style): Dashed Outer Block + Left/Right Zoom-in Callouts."""
    d = DiagramCanvas(1120, 620)
    d.title_banner(
        28, 30,
        "Hybrid GCMC–MLIP Simulation Block with Short-Range Repulsion Adapter",
        "Type B: Dashed Outer Container + Diagonal Zoom-in Callouts + Operator Symbols",
    )

    # Outer Cool Dashed Container
    d.dashed_container(28, 70, 1064, 524, style="outer_cool", label="Hybrid Simulation Block", label_pos="left_vertical")

    # Left Warm Zoom-in Panel (Input/Sampling Detail)
    d.dashed_container(68, 96, 214, 308, style="zoom_warm", label="Repulsion Filter", label_pos="bottom_center")
    d.trapezoid(100, 120, 150, 44, "Pair Dist d(Na–Na)", role="hero_tunable", direction="down", inset=14)
    d.node(100, 188, 150, 44, "ZBL / DFT Guard", role="hero_tunable")
    d.trapezoid(100, 256, 150, 44, "Accept / Reject", role="hero_tunable", direction="up", inset=14)
    d.node(100, 322, 150, 44, "Safe Insert", role="hero_tunable", strong=True)
    d.ortho_arrow([(175, 164), (175, 188)], role="hero_tunable")
    d.ortho_arrow([(175, 232), (175, 256)], role="hero_tunable")
    d.ortho_arrow([(175, 300), (175, 322)], role="hero_tunable")

    # Bottom-Left Legend Box
    d.legend_box(
        68, 424, 214, 148,
        [
            ("role", "hero_tunable", "Tunable / Key Fix"),
            ("role", "backbone", "Frozen Backbone"),
            ("op", "+", "Residual Update"),
            ("op", "Σ", "Multi-term Sum"),
        ],
    )

    # Center Vertical Backbone
    bx, bw = 342, 260
    d.node(bx, 106, bw, 46, "GCMC Insertion Adapter", role="hero_tunable", badge="KEY")
    d.op_circle(bx + bw / 2.0, 184, 13, "+")
    d.node(bx, 222, bw, 46, "DeepMD Force Evaluator", role="backbone", strong=True, badge="FIX")
    d.node(bx, 290, bw, 46, "NPT Barostat (300 K)", role="backbone", strong=True, badge="FIX")
    d.node(bx, 358, bw, 46, "Bottleneck Strain Module", role="hero_tunable", badge="KEY")
    d.op_circle(bx + bw / 2.0, 434, 13, "S")
    d.op_circle(bx + bw / 2.0, 482, 13, "+")
    d.node(bx, 520, bw, 46, "Cycle Telemetry Output", role="feature_mint")

    # Backbone vertical arrows + residual skip lines
    cx = bx + bw / 2.0
    d.ortho_arrow([(cx, 78), (cx, 106)], role="backbone")
    d.ortho_arrow([(cx, 152), (cx, 171)], role="backbone")
    d.ortho_arrow([(cx, 197), (cx, 222)], role="backbone")
    d.ortho_arrow([(cx, 268), (cx, 290)], role="backbone")
    d.ortho_arrow([(cx, 336), (cx, 358)], role="backbone")
    d.ortho_arrow([(cx, 404), (cx, 421)], role="backbone")
    d.ortho_arrow([(cx, 447), (cx, 469)], role="backbone")
    d.ortho_arrow([(cx, 495), (cx, 520)], role="backbone")
    # Skip connection 1 (around GCMC Adapter)
    d.ortho_arrow([(cx, 88), (bx + bw + 26, 88), (bx + bw + 26, 184), (cx + 13, 184)], role="backbone", label="×N", label_pos=(bx + bw + 40, 104))
    # Skip connection 2 (around DeepMD + NPT + Bottleneck)
    d.ortho_arrow([(cx, 208), (bx - 24, 208), (bx - 24, 482), (cx - 13, 482)], role="backbone")

    # Right Warm Zoom-in Panel (Multi-Scale Strain Decomposition Detail)
    d.dashed_container(674, 96, 392, 476, style="zoom_warm", label="StrainOp", label_pos="right_vertical")
    # Top row inside right panel: FFT/RDF + 2x2 Matrix visual
    d.node(718, 128, 92, 46, "RDF(r)", role="hero_tunable", strong=True)
    d.op_circle(764, 208, 12, "+")
    # 2x2 Grid Block (like DWT h1/h2/v1/c1 in IMG_5317!)
    d.node(846, 118, 86, 56, "ΔLx", role="feature_mint")
    d.node(932, 118, 86, 56, "ΔLy", role="compute_amber")
    d.node(846, 174, 86, 56, "ΔLz", role="backbone")
    d.node(932, 174, 86, 56, "V_cell", role="compute_amber", strong=True)

    # Inner dashed sub-container (3 parallel scale branches -> Σ -> 1x1 -> +)
    d.dashed_container(712, 260, 316, 222, style="outer_cool", rx=12)
    d.node(728, 286, 84, 38, "Edge Sites", role="transform_lilac", font_size=10.5)
    d.node(824, 286, 84, 38, "Interlayer", role="transform_lilac", font_size=10.5)
    d.node(920, 286, 84, 38, "Defect Pore", role="transform_lilac", font_size=10.5)
    d.op_circle(866, 358, 12, "Σ")
    d.op_circle(866, 400, 12, "+")
    d.node(818, 430, 96, 36, "Linear Mix", role="compute_amber", font_size=11.0)

    # Bottom node of right zoom panel
    d.op_circle(764, 534, 12, "+")
    d.node(820, 512, 126, 44, "Strain Tensor", role="hero_tunable", strong=True)

    # Arrows inside right zoom panel
    d.ortho_arrow([(764, 174), (764, 196)], role="hero_tunable")
    d.ortho_arrow([(776, 208), (846, 208)], role="hero_tunable")
    d.ortho_arrow([(866, 230), (866, 286)], role="hero_tunable")
    d.ortho_arrow([(866, 246), (770, 246), (770, 286)], role="hero_tunable")
    d.ortho_arrow([(866, 246), (962, 246), (962, 286)], role="hero_tunable")
    d.ortho_arrow([(770, 324), (770, 358), (854, 358)], role="transform_lilac")
    d.ortho_arrow([(866, 324), (866, 346)], role="transform_lilac")
    d.ortho_arrow([(962, 324), (962, 358), (878, 358)], role="transform_lilac")
    d.ortho_arrow([(866, 370), (866, 388)], role="hero_tunable")
    d.ortho_arrow([(866, 412), (866, 430)], role="compute_amber")
    d.ortho_arrow([(866, 466), (866, 512)], role="hero_tunable")
    d.ortho_arrow([(718, 151), (696, 151), (696, 534), (752, 534)], role="hero_tunable")
    d.ortho_arrow([(776, 534), (820, 534)], role="hero_tunable")

    # Signature Diagonal Dashed Zoom-in Callouts (Backbone -> Left & Right Panels!)
    d.zoom_callout((bx, 108), (bx, 150), (282, 104), (282, 392), role="hero_tunable")
    d.zoom_callout((bx + bw, 360), (bx + bw, 402), (674, 106), (674, 562), role="hero_tunable")

    return d.save(out_stem, "Type B Zoom-in Architecture")


def main():
    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    p1 = build_demo_type_a_pipeline(EXAMPLES_DIR / "demo_pipeline_4step")
    p2 = build_demo_type_b_zoomin(EXAMPLES_DIR / "demo_zoomin_architecture")
    print("Generated Type A:", p1[0].name, "+", p1[1].name)
    print("Generated Type B:", p2[0].name, "+", p2[1].name)


if __name__ == "__main__":
    main()
