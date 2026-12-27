"""Generate a four-page third-grade math worksheet packet."""

from pathlib import Path
import shutil
import subprocess
from glob import glob
from collections.abc import Sequence

from generators.addition import generate_addition_problems
from generators.division import generate_division_problems
from generators.multiplication import generate_multiplication_problems
from generators.subtraction import generate_subtraction_problems


PROBLEMS_PER_PAGE = 21
Problem = tuple[int, str, int]


def format_problem_item(number: int, problem: Problem) -> str:
    """Render one numbered problem, stacking the operands for arithmetic practice."""
    first, operator, second = problem
    operators = {"+": "+", "-": "-", "×": r"\times", "÷": r"\div"}
    if operator not in operators:
        raise ValueError(f"Unsupported operator: {operator}")

    if operator == "÷":
        equation = rf"{first} \div {second} = \underline{{\hspace{{0.55in}}}}"
    else:
        equation = (
            r"\begin{array}{r}"
            + str(first)
            + r"\\[-0.15ex]"
            + operators[operator]
            + r"\;"
            + str(second)
            + r"\\\hline"
            + r"\rule{0pt}{2.2ex}"
            + r"\end{array}"
        )

    return (
        r"\begin{minipage}[c][1.08in][c]{\linewidth}"
        + rf"\makebox[\linewidth][c]{{\textbf{{{number}.}}\quad ${{{equation}}}$}}"
        + r"\end{minipage}"
    )


def format_problem_grid(problems: Sequence[Problem]) -> str:
    """Render a numbered list as a three-column, seven-row worksheet grid."""
    if len(problems) != PROBLEMS_PER_PAGE:
        raise ValueError(f"Each page must contain {PROBLEMS_PER_PAGE} problems")

    rows = []
    for row_start in range(0, len(problems), 3):
        cells = [
            format_problem_item(index + 1, problems[index])
            for index in range(row_start, row_start + 3)
        ]
        rows.append(" & ".join(cells) + r" \\[0.10in]")
    return "\n".join(rows)


def build_worksheet_latex() -> str:
    """Build the LaTeX source for a four-page worksheet packet."""
    addition = generate_addition_problems(PROBLEMS_PER_PAGE)
    subtraction = generate_subtraction_problems(PROBLEMS_PER_PAGE)
    multiplication = generate_multiplication_problems(PROBLEMS_PER_PAGE)
    division = generate_division_problems(PROBLEMS_PER_PAGE)

    def page(title: str, problems: Sequence[Problem]) -> str:
        return (
            "\\begin{center}\n"
            "\\textbf{\\Large " + title + "}\n"
            "\\end{center}\n"
            "\\noindent Name: \\rule{1.55in}{0.4pt}\\hfill "
            "Date: \\rule{0.9in}{0.4pt}\\hfill "
            f"Score: \\rule{{0.45in}}{{0.4pt}} / {len(problems)}\n"
            "\\vspace{0.12in}\\hrule\\vspace{0.16in}\n"
            "\\renewcommand{\\arraystretch}{1.0}\n"
            "\\begin{tabularx}{\\textwidth}{@{}XXX@{}}\n"
            + format_problem_grid(problems)
            + "\n\\end{tabularx}\n"
        )

    pages = [
        page("Addition Practice", addition),
        page("Subtraction Practice", subtraction),
        page("Multiplication Practice", multiplication),
        page("Division Practice", division),
    ]

    body = "\\newpage\n".join(pages)

    return (
        "\\documentclass[12pt]{article}\n"
        "\\usepackage[margin=0.55in]{geometry}\n"
        "\\usepackage{amsmath}\n"
        "\\usepackage{array}\n"
        "\\usepackage{tabularx}\n"
        "\\usepackage[scaled=0.95]{helvet}\n"
        "\\renewcommand{\\familydefault}{\\sfdefault}\n"
        "\\setlength{\\tabcolsep}{5pt}\n"
        "\\pagestyle{empty}\n"
        "\\setlength{\\parindent}{0pt}\n"
        "\\begin{document}\n"
        + body
        + "\\end{document}\n"
    )


def compile_worksheet(tex_path: Path) -> Path:
    """Compile worksheet.tex with TinyTeX's pdflatex executable."""
    if tex_path.suffix != ".tex":
        raise ValueError("tex_path must point to a .tex file")

    tex_path = tex_path.resolve()
    tex_path.parent.mkdir(parents=True, exist_ok=True)
    tex_path.write_text(build_worksheet_latex(), encoding="utf-8")

    pdflatex_path = find_pdflatex()
    if pdflatex_path is None:
        raise RuntimeError(
            "pdflatex was not found. Install TinyTeX and ensure pdflatex is on PATH."
        )

    try:
        result = subprocess.run(
            [
                pdflatex_path,
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-output-directory=" + str(tex_path.parent),
                tex_path.name,
            ],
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


def main() -> None:
    """Generate worksheet.tex and compile it to worksheet.pdf."""
    project_dir = Path(__file__).resolve().parent
    tex_path = project_dir / "worksheet.tex"
    pdf_path = compile_worksheet(tex_path)
    print(f"Created {tex_path}")
    print(f"Created {pdf_path}")


if __name__ == "__main__":
    main()
