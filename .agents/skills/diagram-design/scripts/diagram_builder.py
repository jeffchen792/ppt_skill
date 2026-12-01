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

import argparse
import base64
import html
import json
import math
import zlib
from itertools import combinations
from pathlib import Path
from typing import Sequence
from urllib.parse import quote

SKILL_DIR = Path(__file__).resolve().parents[1]
THEMES_PATH = next((parent / "config/themes.json" for parent in SKILL_DIR.parents
                    if (parent / "config/themes.json").is_file()), None)
EXAMPLES_DIR = SKILL_DIR / "examples"

FONT_SANS = "'Helvetica Neue', 'PingFang TC', 'Noto Sans TC', Arial, sans-serif"
FONT_MONO = "'Menlo', 'JetBrains Mono', monospace"
MIN_TEXT_CONTRAST = 4.5


def load_diagram_palette(name: str = "journal_pastel_blocks", themes_path: Path | None = None) -> dict:
    path = themes_path or THEMES_PATH
    if path is None:
        raise ValueError("No config/themes.json found. Pass themes_path or --themes.")
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data["diagram_palettes"][name]


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _relative_luminance(color: str) -> float:
    hex_rgb = color.removeprefix("#")
    if len(hex_rgb) == 3:
        hex_rgb = "".join(digit * 2 for digit in hex_rgb)
    if len(hex_rgb) != 6:
        raise ValueError(f"Expected an opaque RGB hex color, got {color!r}.")
    srgb = [int(hex_rgb[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return sum(c * weight for c, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def _contrast(foreground: str, background: str) -> float:
    dark, light = sorted((_relative_luminance(foreground), _relative_luminance(background)))
    return (light + 0.05) / (dark + 0.05)


def _check_text_color(foreground: str, background: str, label: str) -> None:
    ratio = _contrast(foreground, background)
    if ratio < MIN_TEXT_CONTRAST:
        raise ValueError(f"Text contrast for {label!r} is {ratio:.2f}:1 (needs {MIN_TEXT_CONTRAST}:1).")


class DiagramCanvas:
    """Dual-target (SVG + Draw.io mxGraph) scientific diagram builder."""

    def __init__(
        self, width: float, height: float,
        palette_name: str = "journal_pastel_blocks", *, themes_path: Path | None = None,
    ):
        if not all(math.isfinite(value) and value > 0 for value in (width, height)):
            raise ValueError("Canvas dimensions must be finite and positive.")
        self.w = width
        self.h = height
        self.pal = load_diagram_palette(palette_name, themes_path)
        self.svg_defs: list[str] = []
        self.svg_layers: dict[str, list[str]] = {
            "bg": [],
            "containers": [],
            "arrows": [],
            "nodes": [],
            "labels": [],
        }
        self._markers: dict[str, str] = {}
        self._drawio_cells: dict[str, list[str]] = {
            layer: [] for layer in ("containers", "arrows", "nodes", "labels")
        }
        self._cell_id = 2
        self._foreground_nodes: list[tuple[str, float, float, float, float, bool]] = []
        self._routes: list[tuple[tuple[float, float], ...]] = []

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
        if role not in self.pal["roles"]:
            raise ValueError(f"Unknown diagram role: {role}")
        return self.pal["roles"][role]

    def _check_box(self, x: float, y: float, w: float, h: float) -> None:
        if not all(math.isfinite(value) for value in (x, y, w, h)):
            raise ValueError("Coordinates and dimensions must be finite.")
        if w <= 0 or h <= 0 or x < 0 or y < 0 or x + w > self.w or y + h > self.h:
            raise ValueError(f"Box {(x, y, w, h)} does not fit the canvas.")

    def _check_point(self, x: float, y: float) -> None:
        if not (0 <= x <= self.w and 0 <= y <= self.h):
            raise ValueError(f"Point {(x, y)} does not fit the canvas.")

    def validate_geometry(self) -> None:
        """Check foreground node boxes and orthogonal routes before exporting."""
        for first, second in combinations(self._foreground_nodes, 2):
            name, left, top, right, bottom, _ = first
            other_name, other_left, other_top, other_right, other_bottom, _ = second
            if (max(left, other_left) < min(right, other_right)
                    and max(top, other_top) < min(bottom, other_bottom)):
                raise ValueError(f"Node {name!r} overlaps {other_name!r}.")
        # Container frames can surround nodes. Diagonal callouts and angled/curved
        # shapes need a visual check, since their bounding boxes include empty corners.
        for route in self._routes:
            for (x1, y1), (x2, y2) in zip(route, route[1:]):
                for name, left, top, right, bottom, rectangular in self._foreground_nodes:
                    if not rectangular:
                        continue
                    if x1 == x2:
                        enters = left < x1 < right and max(min(y1, y2), top) < min(max(y1, y2), bottom)
                    else:
                        enters = top < y1 < bottom and max(min(x1, x2), left) < min(max(x1, x2), right)
                    if enters:
                        raise ValueError(f"Connector {(x1, y1)} → {(x2, y2)} crosses node {name!r}.")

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
        *,
        layer: str = "nodes",
        shape: str = "rectangle",
        align: str = "center",
        extra_style: str = "",
    ) -> int:
        cid = self._next_id()
        fc = font_color or self.pal["ink"]
        style = (
            f"rounded={'1' if rounded else '0'};whiteSpace=wrap;html=1;"
            f"fillColor={fill};strokeColor={stroke};strokeWidth={stroke_w};"
            f"dashed={'1' if dashed else '0'};fontSize={font_size};"
            f"fontStyle={'1' if bold else '0'};fontColor={fc};verticalAlign={valign};"
            f"fontFamily=Helvetica Neue;shape={shape};align={align};spacing=0;"
            f"{extra_style}"
        )
        # Escape the HTML label and then its containing XML attribute.
        val_html = _esc(_esc(value).replace("\n", "<br>"))
        self._drawio_cells[layer].append(
            f'<mxCell id="{cid}" value="{val_html}" style="{_esc(style)}" vertex="1" parent="1">'
            f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" as="geometry"/>'
            f'</mxCell>'
        )
        return cid

    def _drawio_label(
        self, x: float, y: float, w: float, h: float, value: str,
        size: float, color: str, *, align: str = "center", rotation: int = 0,
        bold: bool = True,
    ) -> None:
        self._add_drawio_rect(
            x, y, w, h, value, "none", "none", 0, False, font_size=size,
            bold=bold, font_color=color, layer="labels", align=align,
            extra_style=f"rotation={rotation};whiteSpace=nowrap;",
        )

    def _drawio_edge(
        self, points: Sequence[tuple[float, float]], color: str, width: float, *,
        arrow_end: bool, dash: str = "",
    ) -> None:
        style = (
            f"noEdgeStyle=1;rounded=0;strokeColor={color};strokeWidth={width};"
            f"endArrow={'classic' if arrow_end else 'none'};endSize=5;"
        )
        if dash:
            style += f"dashed=1;dashPattern={dash};fixDash=1;"
        start, end = points[0], points[-1]
        waypoints = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in points[1:-1])
        self._drawio_cells["arrows"].append(
            f'<mxCell id="{self._next_id()}" style="{style}" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry">'
            f'<mxPoint x="{start[0]:.1f}" y="{start[1]:.1f}" as="sourcePoint"/>'
            f'<mxPoint x="{end[0]:.1f}" y="{end[1]:.1f}" as="targetPoint"/>'
            f'<Array as="points">{waypoints}</Array></mxGeometry></mxCell>'
        )

    @staticmethod
    def _drawio_stencil(width: float, height: float, path: str) -> str:
        # diagrams.net embeds a URI-encoded, raw-deflated stencil in the cell style.
        definition = (
            f'<shape name="Diagram primitive" w="{width}" h="{height}" aspect="variable" '
            f'strokewidth="inherit"><foreground><path>{path}</path>'
            f'<fillstroke/></foreground></shape>'
        )
        compressor = zlib.compressobj(wbits=-15)
        payload = compressor.compress(quote(definition, safe="").encode("ascii")) + compressor.flush()
        return f"stencil({base64.b64encode(payload).decode('ascii')})"

    # ── High-Level Diagram Primitives ─────────────────────────────────────────

    def title_banner(self, x: float, y: float, title: str, subtitle: str = ""):
        self._check_box(x, y - 10, self.w - x - 1, 38 if subtitle else 20)
        ink = self.pal["ink"]
        muted = self.pal["ink_muted"]
        _check_text_color(ink, self.pal["canvas_bg"], title)
        if subtitle:
            _check_text_color(muted, self.pal["canvas_bg"], subtitle)
        self._add_drawio_rect(x, y - 8, 10, 10, "", ink, "none", 0, layer="labels")
        self._drawio_label(x + 18, y - 13, self.w - x - 20, 22, title, 16, ink, align="left")
        if subtitle:
            self._drawio_label(x + 18, y + 7, self.w - x - 20, 18, subtitle, 11.5, muted,
                               align="left", bold=False)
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
        self._check_box(x, y, w, h)
        if not (0 <= rx <= min(w, h) / 2 and rx <= bar_h < h):
            raise ValueError("Invalid phase banner height or corner radius.")
        pf = self.pal["containers"]["phase_frame"]
        pb = self.pal["phase_bar"]
        _check_text_color(pb["text"], pb["fill"], step_title)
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
        self._add_drawio_rect(x, y, w, h, "", pf["fill"], pf["stroke"], 1.6, bool(rx),
                              layer="containers", extra_style=f"absoluteArcSize=1;arcSize={2 * rx};")
        path = (
            f'<move x="0" y="0"/><line x="{w}" y="0"/><line x="{w}" y="{bar_h - rx}"/>'
            f'<quad x1="{w}" y1="{bar_h}" x2="{w - rx}" y2="{bar_h}"/>'
            f'<line x="{rx}" y="{bar_h}"/><quad x1="0" y1="{bar_h}" x2="0" y2="{bar_h - rx}"/><close/>'
        )
        self._add_drawio_rect(
            x, bar_y, w, bar_h, step_title, pb["fill"], pf["stroke"], 1.3, False,
            font_size=13, bold=True, font_color=pb["text"], layer="containers",
            shape=self._drawio_stencil(w, bar_h, path),
        )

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
        self._check_box(x, y, w, h)
        if label_pos not in {"top_left", "left_vertical", "right_vertical", "bottom_center"}:
            raise ValueError(f"Unknown container label position: {label_pos}")
        if style not in self.pal["containers"]:
            raise ValueError(f"Unknown container style: {style}")
        st = self.pal["containers"][style]
        if label:
            _check_text_color(self.pal["ink"], st["fill"], label)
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
        dash_style = f'dashPattern={st["dash"].replace(",", " ")};fixDash=1;' if st["dash"] else ""
        self._add_drawio_rect(x, y, w, h, "", st["fill"], st["stroke"], 1.8, bool(rx),
                              bool(st["dash"]), layer="containers",
                              extra_style=f"absoluteArcSize=1;arcSize={2 * rx};{dash_style}")
        if label:
            if label_pos in {"left_vertical", "right_vertical"}:
                rotation = -90 if label_pos == "left_vertical" else 90
                self._drawio_label(lx - h / 2, ly - 10, h, 20, label, 13, ink, rotation=rotation)
            elif label_pos == "bottom_center":
                self._drawio_label(x, y + h - 24, w, 20, label, 12.5, ink)
            else:
                self._drawio_label(x + 14, y + 6, w - 28, 20, label, 12.5, ink, align="left")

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
        self._check_box(x, y, w, h)
        r = self._role(role)
        fill = r["fill_strong"] if strong else r["fill"]
        stroke = r["stroke"]
        ink = self.pal["ink"]
        muted = self.pal["ink_muted"]
        _check_text_color(ink, fill, title)
        sub_col = ink if strong else muted
        if subtitle:
            _check_text_color(sub_col, fill, subtitle)
        if badge:
            badge_ink = max(("#FFFFFF", ink), key=lambda color: _contrast(color, stroke))
            _check_text_color(badge_ink, stroke, badge)
        self._foreground_nodes.append((title, x, y, x + w, y + h, True))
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
                f'font-weight="700" fill="{badge_ink}">{_esc(badge)}</text>'
            )

        self.svg_layers["nodes"].append("".join(svg_parts))
        extra_style = f"absoluteArcSize=1;arcSize={2 * rx};"
        if dashed:
            extra_style += "dashPattern=5 3;fixDash=1;"
        self._add_drawio_rect(x, y, w, h, title if not subtitle else "", fill, stroke,
                              1.4, bool(rx), dashed, font_size, True, extra_style=extra_style)
        if subtitle:
            self._drawio_label(x, cy_t - font_size / 2, w, font_size, title, font_size, ink)
            sub_size = max(9.5, font_size - 2.0)
            self._drawio_label(x, cy_s - sub_size / 2, w, sub_size, subtitle, sub_size, sub_col, bold=False)
        if badge:
            self._add_drawio_rect(bx, by, 23, 14, badge, stroke, "none", 0,
                                  font_size=8.2, bold=True, font_color=badge_ink,
                                  extra_style="absoluteArcSize=1;arcSize=8;fontFamily=Menlo;")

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
        self._check_box(x, y, w, h)
        if direction not in {"down", "up"} or not 0 <= inset < w / 2:
            raise ValueError("Trapezoid needs up/down and an inset smaller than half its width.")
        r = self._role(role)
        fill = r["fill_strong"]
        stroke = r["stroke"]
        ink = self.pal["ink"]
        _check_text_color(ink, fill, label)
        self._foreground_nodes.append((label, x, y, x + w, y + h, False))
        if direction == "down":
            pts = [(x, y), (x + w, y), (x + w - inset, y + h), (x + inset, y + h)]
        else:
            pts = [(x + inset, y), (x + w - inset, y), (x + w, y + h), (x, y + h)]
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        self.svg_layers["nodes"].append(
            f'<polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="1.4" stroke-linejoin="round"/>'
            f'{self._svg_multiline_text(x + w / 2.0, y + h / 2.0, label.split("\n"), font_size, ink, bold=True)}'
        )
        self._add_drawio_rect(
            x, y, w, h, label, fill, stroke, 1.4, False, False, font_size, True,
            shape="trapezoid", extra_style=f"fixedSize=1;size={inset};flipV={int(direction == 'down')};",
        )

    def op_circle(self, cx: float, cy: float, r: float = 11.0, symbol: str = "+", role: str = "neutral_white"):
        """Crisp mathematical operator circle (⊕, ⊗, Σ, σ, S)."""
        self._check_box(cx - r, cy - r, 2 * r, 2 * r)
        col = self._role(role)
        ink = self.pal["ink"]
        _check_text_color(ink, col["fill"], symbol)
        self._foreground_nodes.append((symbol, cx - r, cy - r, cx + r, cy + r, False))
        self._add_drawio_rect(cx - r, cy - r, 2 * r, 2 * r, symbol, col["fill"], col["stroke"],
                              1.5, False, font_size=r * 1.32, bold=True, shape="ellipse")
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
        if len(points) < 2 or not math.isfinite(width) or width <= 0:
            raise ValueError("A connector needs at least two points and positive stroke width.")
        for x, y in points:
            self._check_point(x, y)
        for start, end in zip(points, points[1:]):
            if start == end or (start[0] != end[0] and start[1] != end[1]):
                raise ValueError(f"Connector segment {start} → {end} is not orthogonal.")
        if label:
            lx, ly = label_pos if label_pos else (
                (points[0][0] + points[-1][0]) / 2.0,
                (points[0][1] + points[-1][1]) / 2.0 - 10.0,
            )
            self._check_point(lx, ly)
        col = self._role(role)["arrow"]
        self._routes.append(tuple(points))
        mid = self._ensure_marker(col) if arrow_end else None
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        dash_attr = ' stroke-dasharray="5,3"' if dashed else ""
        end_attr = f' marker-end="url(#{mid})"' if arrow_end else ""
        self.svg_layers["arrows"].append(
            f'<polyline points="{pts_str}" fill="none" stroke="{col}" '
            f'stroke-width="{width}" stroke-linejoin="round"{dash_attr}{end_attr}/>'
        )
        if label:
            self.svg_layers["labels"].append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" dominant-baseline="central" '
                f'font-family="{FONT_SANS}" font-size="11" font-weight="600" fill="{self.pal["ink"]}">{_esc(label)}</text>'
            )

            self._drawio_label(lx - 70, ly - 8, 140, 16, label, 11, self.pal["ink"])
        self._drawio_edge(points, col, width, arrow_end=arrow_end, dash="5 3" if dashed else "")

    def zoom_callout(
        self,
        src_top: tuple[float, float],
        src_bot: tuple[float, float],
        dst_top: tuple[float, float],
        dst_bot: tuple[float, float],
        role: str = "hero_tunable",
    ):
        """Signature IMG_5317 pair of dashed diagonal callout lines linking backbone to zoom panel."""
        for point in (src_top, src_bot, dst_top, dst_bot):
            self._check_point(*point)
        col = self._role(role)["stroke"]
        for (x1, y1), (x2, y2) in ((src_top, dst_top), (src_bot, dst_bot)):
            self._drawio_edge(((x1, y1), (x2, y2)), col, 1.5, arrow_end=False, dash="6 4")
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
        self._check_box(x, y, w, h)
        if direction not in {"right", "down"}:
            raise ValueError("Block arrow direction must be right or down.")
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

        stencil_path = "".join(
            f'<{"move" if index == 0 else "line"} x="{px - x:.2f}" y="{py - y:.2f}"/>'
            for index, (px, py) in enumerate(pts)
        ) + "<close/>"
        self._add_drawio_rect(x, y, w, h, "", r["fill"], r["stroke"], 1.4, False,
                              layer="arrows", shape=self._drawio_stencil(w, h, stencil_path))

    def legend_box(self, x: float, y: float, w: float, h: float, items: Sequence[tuple[str, str, str]]):
        """Dashed corner legend box: items = [(kind, symbol_or_role, description), ...]."""
        self._check_box(x, y, w, h)
        if not items or w <= 60 or h / (len(items) + 0.5) < 20:
            raise ValueError("Legend needs at least one item and 20 px per row.")
        for kind, token, _ in items:
            if kind == "role":
                self._role(token)
            elif kind != "op":
                raise ValueError(f"Unknown legend item type: {kind}")
        ink = self.pal["ink"]
        self._add_drawio_rect(x, y, w, h, "", "#FFFFFF", "#33475B", 1.4, True, True,
                              layer="containers", extra_style="dashPattern=5 3;fixDash=1;fillOpacity=72;")
        self.svg_layers["containers"].append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
            f'fill="#FFFFFF" fill-opacity="0.72" stroke="#33475B" stroke-width="1.4" stroke-dasharray="5,3"/>'
        )
        step = h / (len(items) + 0.5)
        for idx, (kind, token, desc) in enumerate(items):
            cy = y + step * (idx + 0.75)
            if kind == "role":
                r = self._role(token)
                self._add_drawio_rect(x + 14, cy - 7, 22, 14, "", r["fill_strong"], r["stroke"], 1.3)
                self.svg_layers["nodes"].append(
                    f'<rect x="{x + 14:.1f}" y="{cy - 7:.1f}" width="22" height="14" rx="4" '
                    f'fill="{r["fill_strong"]}" stroke="{r["stroke"]}" stroke-width="1.3"/>'
                )
            else:
                self.op_circle(x + 25.0, cy, r=8.5, symbol=token)
            self._drawio_label(x + 46, cy - 8, w - 52, 16, desc, 11.5, ink, align="left")
            self.svg_layers["labels"].append(
                f'<text x="{x + 46:.1f}" y="{cy + 0.5:.1f}" dominant-baseline="central" '
                f'font-family="{FONT_SANS}" font-size="11.5" font-weight="600" fill="{ink}">{_esc(desc)}</text>'
            )

    def render_svg(self) -> str:
        defs_xml = "\n".join(("<defs>", *self.svg_defs, "</defs>")) if self.svg_defs else ""
        body = "\n".join(element for layer in self.svg_layers.values() for element in layer)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'{defs_xml}\n{body}\n</svg>\n'
        )

    def render_drawio(self, diagram_name: str = "Scientific Diagram") -> str:
        cells = "\n        ".join(cell for layer in self._drawio_cells.values() for cell in layer)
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
        self.validate_geometry()
        stem_path = Path(stem_path)
        stem_path.parent.mkdir(parents=True, exist_ok=True)
        svg_path = stem_path.with_suffix(".svg")
        drawio_path = stem_path.with_suffix(".drawio")
        svg_path.write_text(self.render_svg(), encoding="utf-8")
        drawio_path.write_text(self.render_drawio(diagram_name), encoding="utf-8")
        return svg_path, drawio_path


# ─────────────────────────────────────────────────────────────────────────────
# Showcase Demos (Type A: 4-Step Pipeline + Type B: Dashed Zoom-in Architecture)
# ─────────────────────────────────────────────────────────────────────────────
def build_demo_type_a_pipeline(out_stem: Path, *, themes_path: Path | None = None) -> tuple[Path, Path]:
    """Four-stage materials modeling example with a validation feedback loop."""
    d = DiagramCanvas(1120, 680, themes_path=themes_path)
    d.title_banner(
        28, 30,
        "Atomistic workflow for sodium storage in nanographene",
        "Illustrative materials workflow. Labels and branches are examples.",
    )

    # Top-Left: Step 1 (x=28, y=68, w=510, h=152)
    d.phase_box(28, 68, 510, 152, "Step 1: DFT Dataset Construction (VASP)")
    d.node(48, 86, 146, 86, "Initial Structures", "Fluorinated, chlorinated\nand pristine models", role="backbone")
    d.node(214, 86, 150, 86, "Close-Contact Scan", "Sample short Na–Na\nseparations", role="hero_tunable", strong=True, badge="KEY")
    d.node(384, 86, 134, 86, "DFT Reference Set", "Energy and force\nlabels", role="feature_mint")
    d.ortho_arrow([(194, 129), (214, 129)], role="backbone")
    d.ortho_arrow([(364, 129), (384, 129)], role="hero_tunable")

    # Mid-Left: Step 2 (x=28, y=236, w=510, h=188)
    d.phase_box(28, 236, 510, 188, "Step 2: Local Environment & Descriptor")
    d.node(48, 256, 142, 118, "Atomic Positions", "C, H, F/Cl, Na\nLocal neighborhood", role="backbone")
    d.block_arrow(200, 301, 28, 28, direction="right")
    d.node(238, 256, 134, 118, "Se_e2_a Graph", "2-body Smooth\nEmbedding Net", role="transform_lilac")
    d.block_arrow(382, 301, 28, 28, direction="right")
    d.node(420, 256, 98, 118, "Descriptor\nMatrix D", "Symmetry\nInvariant", role="feature_mint")

    # Vertical connector Step 1 -> Step 2
    d.ortho_arrow([(451, 220), (451, 236)], role="backbone")

    # Right Column: Step 3 (x=558, y=68, w=534, h=356)
    d.phase_box(558, 68, 534, 356, "Step 3: DeepMD Training & Active Feedback")
    d.node(584, 92, 270, 56, "Descriptor Embedding Network", "Encode local atomic environments", role="transform_lilac")
    d.node(584, 168, 270, 56, "Fitting Network (Energy & Force)", "Fit reference energies and forces", role="backbone", strong=True)
    d.node(584, 244, 270, 56, "Model Validation Gate", "Check held-out energies and forces", role="compute_amber")
    d.node(584, 320, 270, 54, "Frozen DeepMD Potential (.pb)", "Export for atomistic simulation", role="feature_mint")

    # Feedback loop on right of Step 3 (like IMG_5316 Explanation Network Update/Compare loop!)
    d.node(916, 136, 152, 62, "VASP Relabel", "Label high-uncertainty\nstructures", role="hero_tunable")
    d.node(916, 236, 152, 62, "Active Sampling", "Select MD structures\nfor additional labels", role="hero_tunable", strong=True)

    d.ortho_arrow([(719, 148), (719, 168)], role="backbone")
    d.ortho_arrow([(719, 224), (719, 244)], role="backbone")
    d.ortho_arrow([(719, 300), (719, 320)], role="feature_mint", label="Pass", label_pos=(744, 310))
    d.ortho_arrow([(854, 272), (916, 272)], role="hero_tunable", label="Fail", label_pos=(885, 260))
    d.ortho_arrow([(992, 236), (992, 198)], role="hero_tunable")
    d.ortho_arrow([(992, 136), (992, 118), (854, 118)], role="hero_tunable", label="Retrain", label_pos=(926, 106))

    # Cross-phase arrow Step 2 -> Step 3
    d.block_arrow(535, 300, 28, 28, direction="right", role="backbone")

    # Bottom Full-Width: Step 4 (x=28, y=444, w=1064, h=212)
    d.phase_box(28, 444, 1064, 212, "Step 4: Open-System GCMC + NPT Screening & Mechanism Analysis")
    d.node(52, 474, 200, 128, "Hybrid GCMC + NPT", "Set temperature and\nchemical potential\nMonitor equilibration", role="backbone")
    d.trapezoid(284, 492, 150, 92, "Capacity &\nStrain Filter", role="feature_mint", direction="down", inset=16)
    d.node(470, 470, 265, 62, "Fluorinated Candidate", "Compare uptake and vertical strain", role="hero_tunable", strong=True)
    d.node(470, 546, 265, 62, "Chlorinated Candidate", "Compare uptake and in-plane strain", role="backbone")
    d.node(786, 474, 280, 128, "Mechanism Assessment", "Compare edge and interlayer sites\nCheck strain and reversibility", role="compute_amber")

    d.ortho_arrow([(719, 424), (719, 444)], role="feature_mint")
    d.ortho_arrow([(252, 538), (291, 538)], role="backbone")
    d.ortho_arrow([(429, 520), (452, 520), (452, 501), (470, 501)], role="hero_tunable")
    d.ortho_arrow([(423, 554), (452, 554), (452, 577), (470, 577)], role="backbone")
    d.ortho_arrow([(735, 501), (760, 501), (760, 524), (786, 524)], role="hero_tunable")
    d.ortho_arrow([(735, 577), (760, 577), (760, 552), (786, 552)], role="backbone")

    return d.save(out_stem, "Type A 4-Step Pipeline")


def build_demo_type_b_zoomin(out_stem: Path, *, themes_path: Path | None = None) -> tuple[Path, Path]:
    """Simulation backbone with callouts for two illustrative submodules."""
    d = DiagramCanvas(1120, 620, themes_path=themes_path)
    d.title_banner(
        28, 30,
        "Hybrid GCMC–MLIP simulation architecture",
        "Illustrative architecture with expanded insertion and strain-analysis modules.",
    )

    # Outer Cool Dashed Container
    d.dashed_container(28, 70, 1064, 524, style="outer_cool", label="Hybrid Simulation Block", label_pos="left_vertical")

    # Left Warm Zoom-in Panel (Input/Sampling Detail)
    d.dashed_container(68, 96, 214, 308, style="zoom_warm", label="Repulsion Filter", label_pos="bottom_center")
    d.trapezoid(100, 120, 150, 44, "Pair Dist d(Na–Na)", role="hero_tunable", direction="down", inset=14)
    d.node(100, 188, 150, 44, "ZBL / DFT Guard", role="hero_tunable")
    d.trapezoid(100, 256, 150, 44, "Distance Gate", role="hero_tunable", direction="up", inset=14)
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
            ("op", "S", "Scaling"),
        ],
    )

    # Center Vertical Backbone
    bx, bw = 342, 260
    d.node(bx, 106, bw, 46, "GCMC Insertion Adapter", role="hero_tunable", badge="KEY")
    d.op_circle(bx + bw / 2.0, 184, 13, "+")
    d.node(bx, 222, bw, 46, "DeepMD Force Evaluator", role="backbone", strong=True, badge="FIX")
    d.node(bx, 290, bw, 46, "NPT Barostat", role="backbone", strong=True, badge="FIX")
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
    d.ortho_arrow([(cx, 208), (bx - 10, 208), (bx - 10, 482), (cx - 13, 482)], role="backbone")

    # Right Warm Zoom-in Panel (Multi-Scale Strain Decomposition Detail)
    d.dashed_container(674, 96, 392, 476, style="zoom_warm", label="StrainOp", label_pos="right_vertical")
    # Cell history is unpacked into a group of geometry features.
    d.node(706, 145, 112, 56, "Cell History", role="hero_tunable", strong=True)
    d.dashed_container(836, 112, 188, 122, label="Cell Geometry", rx=8)
    d.node(844, 144, 82, 36, "ΔLx", role="feature_mint")
    d.node(934, 144, 82, 36, "ΔLy", role="feature_mint")
    d.node(844, 188, 82, 36, "ΔLz", role="feature_mint")
    d.node(934, 188, 82, 36, "V_cell", role="feature_mint")

    # Inner dashed sub-container: merge three contributions before mixing.
    d.dashed_container(712, 260, 316, 222, style="outer_cool", rx=12)
    d.node(728, 286, 84, 38, "Edge Sites", role="transform_lilac", font_size=10.5)
    d.node(824, 286, 84, 38, "Interlayer", role="transform_lilac", font_size=10.5)
    d.node(920, 286, 84, 38, "Defect Pore", role="transform_lilac", font_size=10.5)
    d.op_circle(866, 358, 12, "Σ")
    d.node(818, 409, 96, 36, "Linear Mix", role="compute_amber", font_size=11.0)
    d.node(803, 512, 126, 44, "Strain Tensor", role="hero_tunable", strong=True)

    # Arrows inside right zoom panel
    d.ortho_arrow([(818, 173), (836, 173)], role="hero_tunable")
    d.ortho_arrow([(930, 234), (930, 246), (866, 246), (866, 286)], role="hero_tunable")
    d.ortho_arrow([(866, 246), (770, 246), (770, 286)], role="hero_tunable")
    d.ortho_arrow([(930, 246), (962, 246), (962, 286)], role="hero_tunable")
    d.ortho_arrow([(770, 324), (770, 358), (854, 358)], role="transform_lilac")
    d.ortho_arrow([(866, 324), (866, 346)], role="transform_lilac")
    d.ortho_arrow([(962, 324), (962, 358), (878, 358)], role="transform_lilac")
    d.ortho_arrow([(866, 370), (866, 409)], role="compute_amber")
    d.ortho_arrow([(866, 445), (866, 512)], role="hero_tunable")

    # Signature Diagonal Dashed Zoom-in Callouts (Backbone -> Left & Right Panels!)
    d.zoom_callout((bx, 108), (bx, 150), (282, 104), (282, 392), role="hero_tunable")
    d.zoom_callout((bx + bw, 360), (bx + bw, 402), (674, 106), (674, 562), role="hero_tunable")

    return d.save(out_stem, "Type B Zoom-in Architecture")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the scientific diagram examples.")
    parser.add_argument("--out-dir", type=Path, default=EXAMPLES_DIR, help="Write SVG and Draw.io here.")
    parser.add_argument("--themes", type=Path, help="Override the repository config/themes.json.")
    parser.add_argument("--demo", choices=("all", "pipeline", "architecture"), default="all")
    args = parser.parse_args()
    for demo, stem, builder in (
        ("pipeline", "demo_pipeline_4step", build_demo_type_a_pipeline),
        ("architecture", "demo_zoomin_architecture", build_demo_type_b_zoomin),
    ):
        if args.demo in {"all", demo}:
            print(*(str(path) for path in builder(args.out_dir / stem, themes_path=args.themes)), sep="\n")


if __name__ == "__main__":
    main()
