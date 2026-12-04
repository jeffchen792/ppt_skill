"""Render scientific chart templates from plot-ready CSV data."""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


MODE_COLUMNS = {
    "trend": ("series", "x", "y", "trend"),
    "band": ("series", "x", "y", "lower", "upper"),
    "panels": ("panel", "series", "x", "y"),
}
STYLE = Path(__file__).with_name("academic.mplstyle")
MARKERS = ("o", "s", "^", "D")
LINESTYLES = ("-", "--", "-.", ":")


@dataclass(frozen=True)
class FigureProfile:
    axis_label: int
    tick_label: int
    legend: int
    title: int
    single_width: float
    panel_width: float


PROFILES = {
    "paper": FigureProfile(10, 8, 8, 11, 3.5, 2.8),
    "report": FigureProfile(15, 12, 12, 17, 7.2, 4.4),
    "slides": FigureProfile(20, 16, 16, 22, 7.2, 4.4),
}


def read_plot_data(path: Path, mode: str) -> dict:
    """Group by panel and series, preserving explicitly missing points as NaN."""
    groups = defaultdict(list)
    seen = set()
    required = MODE_COLUMNS[mode]
    value_columns = required[required.index("y"):]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        absent = set(required) - set(rows.fieldnames or ())
        if absent:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(absent))}")
        for row in rows:
            line = rows.line_num
            series = (row["series"] or "").strip()
            panel = (row["panel"] or "").strip() if mode == "panels" else ""
            if not series or (mode == "panels" and not panel):
                raise ValueError(f"Row {line}: series and panel labels must be present.")
            try:
                x = float(row["x"] or "")
                values = tuple(float(row[key]) if row[key] and row[key].strip() else math.nan
                               for key in value_columns)
            except ValueError as error:
                raise ValueError(f"Row {line}: x and plot values must be numeric.") from error
            if not math.isfinite(x) or any(math.isinf(value) for value in values):
                raise ValueError(f"Row {line}: x must be finite, and plot values may be missing but not infinite.")
            if (panel, series, x) in seen:
                raise ValueError(f"Row {line}: duplicate x={x:g} for series {series!r} in panel {panel!r}.")
            seen.add((panel, series, x))
            if mode == "band":
                y, lower, upper = values
                if math.isnan(lower) != math.isnan(upper):
                    raise ValueError(f"Row {line}: supply both band limits or leave both blank.")
                if not math.isnan(lower) and not lower <= y <= upper:
                    raise ValueError(f"Row {line}: band limits must bracket the central value.")
            groups[panel, series].append((x, *values))

    if not groups or not any(math.isfinite(row[1]) for group in groups.values() for row in group):
        raise ValueError("CSV must contain at least one finite y value.")
    if mode != "panels" and not any(math.isfinite(row[2]) for group in groups.values() for row in group):
        raise ValueError(f"Mode {mode!r} needs at least one finite {value_columns[1]!r} value.")
    return {key: sorted(group) for key, group in groups.items()}


def load_series_styles(groups: dict, custom_colors: list[str] | None = None) -> dict:
    config = next((root / "config/themes.json" for root in STYLE.parents
                   if (root / "config/themes.json").is_file()), None)
    if config is None:
        raise ValueError("Place the scripts in the project containing config/themes.json.")
    settings = json.loads(config.read_text(encoding="utf-8"))
    palette = settings["scientific_palettes"]["okabe_ito_light_safe"]["colors"]
    # Select the preset colors that reach 3:1 against the style's white background.
    colors = custom_colors if custom_colors is not None else [palette[index] for index in (0, 1, 2, 4)]
    series_names = list(dict.fromkeys(series for _, series in groups))
    if len(series_names) > len(MARKERS):
        raise ValueError("These templates support at most four series; split larger comparisons.")
    if len(colors) < len(series_names):
        raise ValueError("Supply at least one custom color for each series.")
    return {
        series: (colors[index], MARKERS[index], LINESTYLES[index])
        for index, series in enumerate(series_names)
    }


def draw_series(axis, data, style, series: str, mode: str):
    x, y, *extra = zip(*data)
    color, marker, linestyle = style
    if mode == "trend":
        axis.scatter(x, y, color=color, marker=marker, s=12, alpha=0.45, linewidths=0)
        return axis.plot(x, extra[0], color=color, linestyle=linestyle, label=series)[0]

    if mode == "band":
        axis.fill_between(x, extra[0], extra[1], color=color, alpha=0.18, linewidth=0)
    return axis.plot(x, y, color=color, marker=marker, markersize=4,
                     linestyle=linestyle, label=series)[0]


def render_plot(args, groups: dict) -> list[Path]:
    styles = load_series_styles(groups, args.colors)
    panel_series = defaultdict(list)
    for (panel, series), rows in groups.items():
        panel_series[panel].append((series, rows))
    panels = list(panel_series)
    if len(panels) > 4:
        raise ValueError("Use at most four metrics per figure to keep the panels readable.")
    if args.mode == "panels" and len(panels) < 2:
        raise ValueError("Panels mode needs at least two distinct panel labels.")

    profile = PROFILES[args.profile]
    axis_label_size = args.axis_label_pt or profile.axis_label
    tick_label_size = args.tick_label_pt or profile.tick_label
    legend_size = args.legend_pt or profile.legend
    count = len(panels)
    columns = count if count < 4 else 2
    width = args.width_in or (profile.single_width if count == 1 else profile.panel_width * columns)
    if args.width_in is not None:
        # At narrow widths, keep axes readable by stacking panels rather than shrinking text.
        text_scale = max(1.0, axis_label_size / profile.axis_label,
                         tick_label_size / profile.tick_label)
        min_panel_width = profile.panel_width * 0.8 * text_scale
        columns = min(columns, max(1, int(width / min_panel_width)))
    rows = math.ceil(count / columns)
    panel_height = width * 0.72 if count == 1 else min(4.3, width / columns * 0.82)
    height_ratios = [panel_height] * rows
    legend_columns = 0
    if len(styles) > 1:
        entry_width = (max(map(len, styles)) * 0.65 + 4) * legend_size / 72
        legend_columns = min(len(styles), max(1, int((width - 0.3) / entry_width)))
        legend_rows = math.ceil(len(styles) / legend_columns)
        height_ratios.insert(0, (1.4 * legend_rows + 0.3) * legend_size / 72)
    fonts = {
        "axes.labelsize": axis_label_size,
        "xtick.labelsize": tick_label_size,
        "ytick.labelsize": tick_label_size,
        "legend.fontsize": legend_size,
    }
    with plt.style.context([STYLE, fonts]):
        fig = plt.figure(figsize=(width, sum(height_ratios)), layout="constrained")
        grid = fig.add_gridspec(len(height_ratios), columns, height_ratios=height_ratios)
        first_panel_row = int(legend_columns > 0)
        axes = []
        for index in range(count):
            row, column = divmod(index, columns)
            axes.append(fig.add_subplot(grid[first_panel_row + row, column],
                                        sharex=axes[0] if axes else None))
        try:
            if args.title:
                fig.suptitle(args.title, fontsize=profile.title, fontweight="bold")
            handles = {}
            for axis, panel in zip(axes, panels):
                for series, data in panel_series[panel]:
                    handles[series] = draw_series(axis, data, styles[series], series, args.mode)
                if args.reference_y is not None:
                    axis.axhline(args.reference_y, color="0.35", linestyle="--", linewidth=0.9, zorder=0)
                if args.max_x_ticks is not None:
                    axis.xaxis.set_major_locator(MaxNLocator(nbins=args.max_x_ticks - 1))
                if args.max_y_ticks is not None:
                    axis.yaxis.set_major_locator(MaxNLocator(nbins=args.max_y_ticks - 1))
                axis.tick_params(labelbottom=True)
                if args.mode == "panels":
                    axis.set_ylabel(panel)
                else:
                    axis.set_xlabel(args.x_label)
                    axis.set_ylabel(args.y_label)
            if args.mode == "panels":
                fig.supxlabel(args.x_label, fontsize=axis_label_size, fontweight="bold")
            if legend_columns:
                legend_area = fig.add_subplot(grid[0, :])
                legend_area.set_axis_off()
                legend_area.legend(handles.values(), handles.keys(), loc="center", ncols=legend_columns)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            paths = [args.out.parent / f"{args.out.name}.{fmt}" for fmt in args.formats]
            for path in paths:
                fig.savefig(path)
            if args.layer_label:
                caption = args.out.parent / f"{args.out.name}.caption.txt"
                caption.write_text(args.layer_label.strip() + "\n", encoding="utf-8")
                paths.append(caption)
            return paths
        finally:
            plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODE_COLUMNS)
    parser.add_argument("csv", type=Path, help="Plot-ready CSV; see the bundled examples.")
    parser.add_argument("--x-label", required=True, help="Quantity and unit, or a defined index.")
    parser.add_argument("--y-label", help="Quantity and unit for trend and band figures.")
    parser.add_argument("--layer-label", help="Meaning of the line or band, saved in the figure caption file.")
    parser.add_argument("--profile", choices=PROFILES, default="report", help="Typography for the final medium.")
    parser.add_argument("--width-in", type=float, help="Final figure width in inches.")
    parser.add_argument("--axis-label-pt", type=float, help="Axis title size in points at final width.")
    parser.add_argument("--tick-label-pt", type=float, help="Tick label size in points at final width.")
    parser.add_argument("--legend-pt", type=float, help="Legend size in points at final width.")
    parser.add_argument("--max-x-ticks", type=int, help="Approximate maximum X tick count.")
    parser.add_argument("--max-y-ticks", type=int, help="Approximate maximum Y tick count.")
    parser.add_argument("--colors", nargs="+", help="Custom #RRGGBB colors in CSV series order; verify contrast and distinguishability.")
    parser.add_argument("--title")
    parser.add_argument("--reference-y", type=float, help="Optional horizontal reference for a single axis.")
    parser.add_argument("--out", required=True, type=Path, help="Output filename stem.")
    parser.add_argument("--formats", nargs="+", choices=("png", "svg", "pdf"), default=("png", "svg"))
    args = parser.parse_args()
    if args.colors is not None and any(not re.fullmatch(r"#[0-9A-Fa-f]{6}", color) for color in args.colors):
        parser.error("--colors must contain #RRGGBB hex colors; quote each color in the shell.")
    if args.width_in is not None and (not math.isfinite(args.width_in) or args.width_in <= 0):
        parser.error("--width-in must be finite and positive.")
    for name in ("axis_label_pt", "tick_label_pt", "legend_pt"):
        value = getattr(args, name)
        if value is not None and (not math.isfinite(value) or value <= 0):
            parser.error(f"--{name.replace('_', '-')} must be finite and positive.")
    for name in ("max_x_ticks", "max_y_ticks"):
        value = getattr(args, name)
        if value is not None and value < 2:
            parser.error(f"--{name.replace('_', '-')} must be at least 2.")
    if args.reference_y is not None and not math.isfinite(args.reference_y):
        parser.error("--reference-y must be finite.")
    if args.mode in {"trend", "band"} and not (args.y_label and args.layer_label):
        parser.error("trend and band require --y-label and --layer-label.")
    if args.mode == "panels" and (args.y_label or args.layer_label or args.reference_y is not None):
        parser.error("panels use each CSV panel label as its y label and omit the global reference line.")
    try:
        paths = render_plot(args, read_plot_data(args.csv, args.mode))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for path in paths:
        print(path)


if __name__ == "__main__":
    main()
