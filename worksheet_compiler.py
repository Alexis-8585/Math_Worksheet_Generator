"""Compile worksheet LaTeX to PDF with TinyTeX."""

from collections.abc import Mapping, Sequence
from glob import glob
from pathlib import Path
import shutil
import subprocess

from worksheet_document import build_worksheet_latex


def compile_worksheet(
    tex_path: Path,
    page_counts: Mapping[str, int] | Sequence[int] | None = None,
) -> Path:
    """Compile worksheet.tex with TinyTeX's pdflatex executable."""
    if tex_path.suffix != ".tex":
        raise ValueError("tex_path must point to a .tex file")

    tex_path = tex_path.resolve()
    tex_path.parent.mkdir(parents=True, exist_ok=True)
    tex_path.write_text(build_worksheet_latex(page_counts), encoding="utf-8")

    pdflatex_path = find_pdflatex()
    command = [
        pdflatex_path,
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-output-directory=" + str(tex_path.parent),
        tex_path.name,
    ]
    try:
        result = subprocess.run(
            command,
            check=False,
            cwd=str(tex_path.parent),
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            result = subprocess.run(
                command,
                check=False,
                cwd=str(tex_path.parent),
                capture_output=True,
                text=True,
            )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "pdflatex was not found. Install TinyTeX and ensure pdflatex is on PATH."
        ) from exc

    pdf_path = tex_path.with_suffix(".pdf")
    if result.returncode != 0:
        details = (result.stdout + "\n" + result.stderr).strip()
        raise RuntimeError(
            "pdflatex failed to compile worksheet.tex"
            + (":\n" + details if details else ".")
        )

    if not pdf_path.exists():
        raise RuntimeError("pdflatex completed without creating worksheet.pdf")

    return pdf_path


def find_pdflatex() -> str:
    """Find pdflatex on PATH or in a common TinyTeX installation location."""
    executable = shutil.which("pdflatex")
    if executable:
        return executable

    candidates = [
        str(Path.home() / "Library" / "TinyTeX" / "bin" / "*" / "pdflatex"),
        str(Path.home() / ".TinyTeX" / "bin" / "*" / "pdflatex"),
        "/usr/local/bin/pdflatex",
        "/opt/homebrew/bin/pdflatex",
    ]
    for candidate in candidates:
        matches = glob(candidate)
        for match in matches:
            path = Path(match)
            if path.is_file():
                return str(path)

    raise RuntimeError(
        "pdflatex was not found. Install TinyTeX and ensure pdflatex is on PATH."
    )
