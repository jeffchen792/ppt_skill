"""
Deterministic geometric layout & collision-prevention engine for 16:9 PowerPoint (.pptx).

Gives AI agents exact spatial primitives so they NEVER guess raw magic coordinates,
never overlap sibling textboxes/charts/tables, never overflow text out of cards,
and always preserve intentional whitespace & breathing padding.

All coordinates are in inches (16:9 canvas = 13.333 x 7.500 in).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pptx.util import Inches

CANVAS_W = 13.333
CANVAS_H = 7.500
MARGIN_X = 0.65
MARGIN_TOP = 0.45
FOOTER_Y = 7.08
SAFE_BOTTOM = 6.88

CJK_CHAR_RE = re.compile(r"[\u2e80-\u9fff\uf900-\ufaff\ufe30-\ufe4f\uff00-\uffef]")


class LayoutOverflowError(ValueError):
    """Raised when a flow layout exceeds its container's safe boundary."""


@dataclass(frozen=True)
class Rect:
    """Axis-aligned rectangle in inches."""

    x: float
    y: float
    w: float
    h: float

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    @property
    def area(self) -> float:
        return max(0.0, self.w) * max(0.0, self.h)

    def to_emu(self) -> tuple[int, int, int, int]:
        return Inches(self.x), Inches(self.y), Inches(self.w), Inches(self.h)

    def inset(self, pad_x: float = 0.28, pad_y: float | None = None) -> "Rect":
        py = pad_x if pad_y is None else pad_y
        nw = self.w - 2.0 * pad_x
        nh = self.h - 2.0 * py
        if nw <= 0 or nh <= 0:
            raise LayoutOverflowError(
                f"Rect {self} too small for inset(pad_x={pad_x}, pad_y={py})"
            )
        return Rect(self.x + pad_x, self.y + py, nw, nh)

    def split_h(self, ratios: list[float] | tuple[float, ...], gap: float = 0.28) -> list["Rect"]:
        """Split horizontally into non-overlapping columns with exact gutter `gap`."""
        n = len(ratios)
        if n == 0:
            return []
        avail_w = self.w - gap * (n - 1)
        if avail_w <= 0:
            raise LayoutOverflowError(f"Not enough width ({self.w:.2f} in) for {n} cols with gap {gap}")
        total = sum(ratios)
        out: list[Rect] = []
        cx = self.x
        for idx, r in enumerate(ratios):
            cw = avail_w * (r / total)
            if idx == n - 1:
                cw = self.right - cx
            out.append(Rect(cx, self.y, cw, self.h))
            cx += cw + gap
        return out

    def split_v(self, ratios: list[float] | tuple[float, ...], gap: float = 0.24) -> list["Rect"]:
        """Split vertically into non-overlapping rows with exact gutter `gap`."""
        n = len(ratios)
        if n == 0:
            return []
        avail_h = self.h - gap * (n - 1)
        if avail_h <= 0:
            raise LayoutOverflowError(f"Not enough height ({self.h:.2f} in) for {n} rows with gap {gap}")
        total = sum(ratios)
        out: list[Rect] = []
        cy = self.y
        for idx, r in enumerate(ratios):
            ch = avail_h * (r / total)
            if idx == n - 1:
                ch = self.bottom - cy
            out.append(Rect(self.x, cy, self.w, ch))
            cy += ch + gap
        return out

    def intersection_area(self, other: "Rect", min_gap: float = 0.0) -> float:
        """Return overlapping area (optionally inflated by min_gap/2 on each side)."""
        half = min_gap / 2.0
        ix = min(self.right + half, other.right + half) - max(self.x - half, other.x - half)
        iy = min(self.bottom + half, other.bottom + half) - max(self.y - half, other.y - half)
        if ix <= 0.0 or iy <= 0.0:
            return 0.0
        return ix * iy

    def intersects(self, other: "Rect", tol: float = 0.04) -> bool:
        ix = min(self.right, other.right) - max(self.x, other.x)
        iy = min(self.bottom, other.bottom) - max(self.y, other.y)
        return ix > tol and iy > tol

    def contains(self, inner: "Rect", tol: float = 0.04) -> bool:
        return (
            inner.x >= self.x - tol
            and inner.y >= self.y - tol
            and inner.right <= self.right + tol
            and inner.bottom <= self.bottom + tol
        )


def slide_safe_rect() -> Rect:
    """Full safe zone inside outer margins and above footer zone."""
    return Rect(MARGIN_X, MARGIN_TOP, CANVAS_W - 2 * MARGIN_X, SAFE_BOTTOM - MARGIN_TOP)


def content_rect(header_bottom_in: float = 1.76) -> Rect:
    """Standard content body zone below assertion title + hairline rule."""
    return Rect(MARGIN_X, header_bottom_in, CANVAS_W - 2 * MARGIN_X, SAFE_BOTTOM - header_bottom_in)


def estimate_line_width_in(line: str, font_pt: float, bold: bool = False) -> float:
    """Estimate rendered width in inches for mixed CJK + Latin text."""
    scale = 1.06 if bold else 1.0
    em = (font_pt / 72.0) * scale
    total = 0.0
    for ch in line:
        if CJK_CHAR_RE.match(ch):
            total += 1.02 * em
        elif ch in " \t":
            total += 0.30 * em
        elif ch in "ilI1.,:;|!'\"`":
            total += 0.34 * em
        elif ch in "MWmw@#%&":
            total += 0.82 * em
        elif ch.isupper():
            total += 0.68 * em
        else:
            total += 0.56 * em
    return total


def estimate_wrapped_lines(text: str, box_w_in: float, font_pt: float, bold: bool = False) -> int:
    """Estimate number of rendered lines inside `box_w_in` (accounting for internal margins)."""
    eff_w = max(0.25, box_w_in - 0.08)
    lines = 0
    for para in text.split("\n"):
        if not para.strip():
            lines += 1
            continue
        w = estimate_line_width_in(para, font_pt, bold=bold)
        lines += max(1, math.ceil(w / eff_w))
    return max(1, lines)


def estimate_text_height(
    text: str,
    box_w_in: float,
    font_pt: float,
    line_spacing: float = 1.20,
    bold: bool = False,
) -> float:
    """Conservative rendered height estimate (inches) for mixed CJK/Latin text."""
    n_lines = estimate_wrapped_lines(text, box_w_in, font_pt, bold=bold)
    line_h = (font_pt / 72.0) * max(1.05, line_spacing)
    return n_lines * line_h + 0.06


class VStack:
    """Auto-flow vertical stacker that prevents text overlap & card overflow by construction."""

    def __init__(self, container: Rect, gap: float = 0.14):
        self.container = container
        self.gap = gap
        self.cursor_y = container.y

    @property
    def remaining_h(self) -> float:
        return self.container.bottom - self.cursor_y

    def place_box(self, height_in: float, gap_after: float | None = None) -> Rect:
        if self.cursor_y + height_in > self.container.bottom + 0.02:
            raise LayoutOverflowError(
                f"VStack overflow: need bottom={self.cursor_y + height_in:.2f} in > "
                f"container bottom={self.container.bottom:.2f} in"
            )
        r = Rect(self.container.x, self.cursor_y, self.container.w, height_in)
        self.cursor_y += height_in + (self.gap if gap_after is None else gap_after)
        return r

    def place_text(
        self,
        text: str,
        font_pt: float,
        line_spacing: float = 1.20,
        bold: bool = False,
        gap_after: float | None = None,
        min_h: float = 0.0,
    ) -> Rect:
        est_h = max(min_h, estimate_text_height(text, self.container.w, font_pt, line_spacing, bold))
        return self.place_box(est_h, gap_after=gap_after)

    def spacer(self, height_in: float) -> None:
        self.cursor_y += height_in


def compute_whitespace_ratio(
    rects: list[Rect],
    canvas_w: float = CANVAS_W,
    canvas_h: float = CANVAS_H,
    grid_x: int = 133,
    grid_y: int = 75,
) -> float:
    """Compute true union whitespace ratio [0.0..1.0] without double-counting nested boxes."""
    if not rects:
        return 1.0
    cw = canvas_w / grid_x
    ch = canvas_h / grid_y
    covered = 0
    total = grid_x * grid_y
    for gy in range(grid_y):
        cy = (gy + 0.5) * ch
        for gx in range(grid_x):
            cx = (gx + 0.5) * cw
            for r in rects:
                if r.x <= cx <= r.right and r.y <= cy <= r.bottom:
                    covered += 1
                    break
    return 1.0 - (covered / total)
