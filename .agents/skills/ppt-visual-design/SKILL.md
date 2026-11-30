---
name: ppt-visual-design
description: >-
  Use this skill whenever designing, generating, styling, or refining PowerPoint
  (.pptx) presentations in this repository. Teaches the visual rules (canvas size,
  typography, physical corner radius, concentric white-figure plates, colorblind-safe
  charts), explains the 5 selectable style templates, and defines the native editable
  PPTX generation and QA workflow.
---

# PPT Visual Design & Template Skill

This skill encodes the exact visual standards and template catalog so any AI agent can produce clean, consistent, native-editable PowerPoint decks instead of generic AI slides.

## 1. Non-Negotiable Visual Standards

- **Canvas**: Standard 16:9 **`13.333 × 7.5 in` (`33.87 × 19.05 cm`)**. Never use non-standard scaled canvases (such as 20 × 11.25 in).
- **Margins**: Left/Right `0.6 in` (`1.52 cm`), Top/Bottom `0.4 in` (`1.02 cm`). Keep slide page numbers clear of all charts and cards.
- **Typography**:
  - **Titles**: Latin **`Palatino Linotype`** (serif) + CJK **`PingFang TC`** (sans-serif; fallback `Noto Sans TC` / `Microsoft JhengHei`).
  - **Body & Labels**: Latin **`Helvetica`** (sans-serif; Windows fallback `Arial`) + CJK **`PingFang TC`**.
  - **Critical OOXML Rule**: When generating PPTX via `python-pptx`, always set `<a:ea typeface="PingFang TC"/>` explicitly alongside `p.font.name`, otherwise PowerPoint falls back to an unintended CJK font.
  - **Minimum Sizes**: Body text **≥ 18 pt** on presentation slides (14–16 pt only for chart captions/footnotes; ≥ 11 pt for page numbers).
- **Rounded Corners (Physical Radius Iron Laws)**:
  - Avoid harsh 90° corners on cards and frames. Target **4%–8% of the short edge**:
    - Badges / small tags (short edge `< 3 cm`): `0.15–0.20 cm` (default `0.18 cm`)
    - Standard cards & image frames (short edge `6–12 cm`): **`0.25–0.40 cm`** (default **`0.30 cm`**)
    - Large backdrop panels (short edge `> 15 cm`): `0.50–0.70 cm`
  - **Fixed Physical Radius per Slide**: Every card on the same slide must share the **same physical corner radius** (default `0.30 cm`), NOT proportional scaling. In OOXML `roundRect`, compute per shape:
    `adj = radius_cm / min(width_cm, height_cm)` (clamped to `[0, 0.5]`).
  - **Concentric Corner Formula**: When an outer card wraps an inner image/chart with padding `P`:
    `R_outer = R_inner + P` (e.g., `R_outer = 0.30 cm`, `P = 0.15 cm` → `R_inner = 0.15 cm`).
- **White-Background Scientific Figures on Dark Themes**:
  - Never paste a raw white-background plot directly onto a dark slide (patchwork look).
  - Always wrap it inside a light rounded concentric plate (`white_figure_plate` from `config/themes.json`) following `R_outer = R_inner + P`.
- **Native Editability**:
  - Shapes, text boxes, tables, and charts (`XL_CHART_TYPE`) must be native PowerPoint editable objects—never flatten whole slides into images to fake a template.
- **Colorblind Safety & Contrast**:
  - Avoid red-green pairings; use blue vs. orange/amber/terracotta/teal data palettes from `config/themes.json`. Verify text contrast meets WCAG AA (≥ 4.5:1 normal text).

## 2. Selectable Template Catalog (`templates/` & `config/themes.json`)

Different slides or decks may intentionally switch themes while keeping the same grid, font pairing, and `0.30 cm` corner curvature. All HEX tokens live in [config/themes.json](../../../config/themes.json).

| Theme ID | Template File | Visual Character | Best Used For |
| --- | --- | --- | --- |
| `T01_Cold_Dark_Tech` | `templates/T01_冷冽深色科技風.pptx` | Deep cold slate (`#0D1520`), ice blue `#56B4E9`, teal `#3DD1C2`, restrained gold `#F0B45A` | Covers, section dividers, multiscale/HPC/AI workflows, technical interview highlights |
| `T02_Morandi_Editorial` | `templates/T02_清新文青莫蘭迪風.pptx` | Warm oat (`#F4F1EC`), sage green `#4F695E`, misty blue `#536A7A`, terracotta `#9B563F` | Research motivation, narrative framing, personal background, concept comparison, conclusions |
| `T03_Swiss_Academic` | `templates/T03_學術極簡純白風.pptx` | Pure white (`#FFFFFF`), navy `#1D4A75`, vermilion `#D55E00` | Dense white-background paper figures (Matplotlib/VASP/OVITO), multi-plot results, thesis defense |
| `T04_Engineering_Slate` | `templates/T04_工程結構冷灰風.pptx` | Cool mist gray (`#F1F4F6`) + white cards, deep teal-slate `#244C5A` | CAE / thermal-fluid evaluation, parameter tables, dual-column engineering fit |
| `T05_Glassmorphic_Teal` | `templates/T05_深海毛玻璃風.pptx` | Deep ocean teal (`#0C1A24`), layered frosted cards `#132736`/`#1A3348`, cyan `#5EC4D4`, warm gold `#E8C97A` | Hero covers, value propositions, stacked `01/02/03` numbered step cards, high-impact metrics |

Also inspect `templates/三種風格_簡報樣稿.pptx` for additional multi-slide editorial composition references.

## 3. Execution & Validation Workflow

1. **Read tokens first**: Load [config/themes.json](../../../config/themes.json) rather than hardcoding colors or fonts.
2. **Select theme per slide/deck**: Match the slide's content density (e.g., `T03` for dense white plots, `T01`/`T05` for covers & method flows, `T02` for motivation/storytelling, `T04` for engineering comparisons).
3. **Regenerate standard templates** (when updating `config/themes.json`):
   ```bash
   .venv/bin/python scripts/generate_templates.py
   ```
4. **Verify before claiming completion**:
   - Inspect PPTX XML to confirm canvas is `13.333 × 7.500 in`, `a:ea` is `PingFang TC`, charts/tables are native XML, and no text clips or overlaps page numbers.
   - Read [docs/DESIGN_SPEC.md](../../../docs/DESIGN_SPEC.md) for full specs and roadmap.
