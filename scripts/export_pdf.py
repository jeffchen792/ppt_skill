"""
Export PowerPoint (.pptx) files to matching PDF (.pdf) files for fast preview & sharing.

Engine priority:
  1. macOS Keynote via AppleScript (best fidelity for PingFang TC / Palatino / Helvetica on macOS)
  2. LibreOffice (`soffice --headless --convert-to pdf`) cross-platform fallback

Usage:
  .venv/bin/python scripts/export_pdf.py path/to/deck.pptx [more.pptx ...]
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


def _escape_applescript_str(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def _export_via_keynote(pptx_path: Path, pdf_path: Path, timeout: int = 45) -> bool:
    if not Path("/Applications/Keynote.app").exists():
        return False
    in_str = _escape_applescript_str(str(pptx_path.resolve()))
    out_str = _escape_applescript_str(str(pdf_path.resolve()))
    script = f'''
set inFile to POSIX file "{in_str}"
set outFile to POSIX file "{out_str}"
tell application "Keynote"
    set doc to open inFile
    export doc to outFile as PDF
    close doc saving no
end tell
'''
    res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(f"Keynote export failed: {res.stderr.strip()}")
    return pdf_path.exists() and pdf_path.stat().st_size > 0


def _export_via_soffice(pptx_path: Path, pdf_path: Path, timeout: int = 60) -> bool:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return False
    out_dir = pdf_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(out_dir), str(pptx_path)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        raise RuntimeError(f"LibreOffice export failed: {res.stderr.strip()}")
    generated = out_dir / f"{pptx_path.stem}.pdf"
    if generated.resolve() != pdf_path.resolve() and generated.exists():
        generated.replace(pdf_path)
    return pdf_path.exists() and pdf_path.stat().st_size > 0


def export_pptx_to_pdf(pptx_path: str | Path, pdf_path: str | Path | None = None) -> Path:
    """Convert a .pptx file to a matching .pdf file (same directory & stem by default)."""
    src = Path(pptx_path).resolve()
    if not src.exists():
        raise FileNotFoundError(f"PPTX not found: {src}")
    dst = Path(pdf_path).resolve() if pdf_path else src.with_suffix(".pdf")
    dst.parent.mkdir(parents=True, exist_ok=True)

    # Prefer Keynote on macOS (preserves macOS system fonts cleanly); fallback to LibreOffice
    if sys.platform == "darwin" and Path("/Applications/Keynote.app").exists():
        if _export_via_keynote(src, dst):
            return dst

    if _export_via_soffice(src, dst):
        return dst

    raise RuntimeError(
        "No supported PPTX-to-PDF exporter found (requires macOS Keynote or LibreOffice `soffice`)."
    )


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/export_pdf.py <file1.pptx> [file2.pptx ...]")
        return 2

    any_err = False
    for arg in sys.argv[1:]:
        src = Path(arg)
        try:
            pdf = export_pptx_to_pdf(src)
            kb = pdf.stat().st_size / 1024.0
            print(f"[PDF] {pdf.name} ({kb:.1f} KB)")
        except Exception as exc:
            print(f"[ERR] {src.name}: {exc}", file=sys.stderr)
            any_err = True
    return 1 if any_err else 0


if __name__ == "__main__":
    raise SystemExit(main())
