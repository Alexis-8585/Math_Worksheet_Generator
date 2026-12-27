"""Orchestrate worksheet input, generation, and PDF compilation."""

from pathlib import Path

from worksheet_compiler import compile_worksheet, find_pdflatex
from worksheet_document import (
    CONTINUATION_PAGE_PROBLEM_COUNT,
    FIRST_PAGE_PROBLEM_COUNT,
    Problem,
    build_worksheet_latex,
    format_problem_grid,
    format_problem_item,
)
from worksheet_input import (
    DEFAULT_PAGE_COUNTS,
    ask_for_page_counts,
    parse_page_counts,
)

__all__ = [
    "CONTINUATION_PAGE_PROBLEM_COUNT",
    "DEFAULT_PAGE_COUNTS",
    "FIRST_PAGE_PROBLEM_COUNT",
    "Problem",
    "ask_for_page_counts",
    "build_worksheet_latex",
    "compile_worksheet",
    "find_pdflatex",
    "format_problem_grid",
    "format_problem_item",
    "main",
    "parse_page_counts",
]


def main() -> None:
    """Generate worksheet.tex and compile it to worksheet.pdf."""
    project_dir = Path(__file__).resolve().parent
    tex_path = project_dir / "worksheet.tex"
    page_counts = ask_for_page_counts()
    pdf_path = compile_worksheet(tex_path, page_counts)
    print(f"Created {tex_path}")
    print(f"Created {pdf_path}")


if __name__ == "__main__":
    main()
