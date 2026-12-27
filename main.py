"""Generate a four-page third-grade math worksheet packet."""

import json
from pathlib import Path
import shutil
import subprocess
from glob import glob
from collections.abc import Sequence
from collections.abc import Mapping

from generators.addition import generate_addition_problems
from generators.division import generate_division_problems
from generators.multiplication import generate_multiplication_problems
from generators.subtraction import generate_subtraction_problems


FIRST_PAGE_PROBLEM_COUNT = 24
CONTINUATION_PAGE_PROBLEM_COUNT = 27
Problem = tuple[int, str, int]


def format_problem_item(
    number: int,
    problem: Problem,
    problem_height: str = "1.08in",
) -> str:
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
        rf"\begin{{minipage}}[c][{problem_height}][c]{{\linewidth}}"
        + rf"\makebox[\linewidth][c]{{\textbf{{{number}.}}\quad ${{{equation}}}$}}"
        + r"\end{minipage}"
    )


def format_problem_grid(
    problems: Sequence[Problem],
    start_number: int = 1,
) -> str:
    """Render a numbered list as a three-column worksheet grid."""
    if len(problems) not in (
        FIRST_PAGE_PROBLEM_COUNT,
        CONTINUATION_PAGE_PROBLEM_COUNT,
    ):
        raise ValueError(
            f"Each page must contain {FIRST_PAGE_PROBLEM_COUNT} or "
            f"{CONTINUATION_PAGE_PROBLEM_COUNT} problems"
        )

    rows = []
    problem_height = "1.08in"
    for row_start in range(0, len(problems), 3):
        cells = [
            format_problem_item(
                start_number + index,
                problems[index],
                problem_height,
            )
            for index in range(row_start, row_start + 3)
        ]
        rows.append(" & ".join(cells) + r" \\[0.10in]")
    return "\n".join(rows)


DEFAULT_PAGE_COUNTS = {
    "addition": 1,
    "subtraction": 1,
    "multiplication": 1,
    "division": 1,
}


def parse_page_counts(response: str) -> dict[str, int]:
    """Parse one line of page counts from JSON or key=value text."""
    response = response.strip()
    if not response:
        return DEFAULT_PAGE_COUNTS.copy()

    counts: dict[str, int] = {}
    try:
        parsed = json.loads(response)
        if isinstance(parsed, dict):
            counts = parsed
    except json.JSONDecodeError:
        pass

    if not counts:
        import re

        aliases = {
            "add": "addition",
            "sub": "subtraction",
            "mul": "multiplication",
            "div": "division",
        }
        for key, value in re.findall(
            r"(add|sub|mul|div)\s*[=:]\s*(\d+)",
            response,
            flags=re.IGNORECASE,
        ):
            counts[aliases[key.lower()]] = int(value)

    if not counts:
        raise ValueError(
            "Use the format: add=1, sub=1, "
            "mul=1, div=1"
        )

    normalized = DEFAULT_PAGE_COUNTS.copy()
    aliases = {
        "add": "addition",
        "sub": "subtraction",
        "mul": "multiplication",
        "div": "division",
    }
    for key, value in counts.items():
        normalized_key = str(key).strip().lower()
        normalized_key = aliases.get(normalized_key, normalized_key)
        if normalized_key not in normalized:
            raise ValueError(f"Unknown math type: {key}")
        if isinstance(value, bool):
            raise ValueError(f"{normalized_key} page count must be a non-negative integer")
        try:
            page_count = int(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"{normalized_key} page count must be a non-negative integer"
            ) from exc
        if page_count < 0:
            raise ValueError(
                f"{normalized_key} page count must be a non-negative integer"
            )
        normalized[normalized_key] = page_count

    return normalized


def ask_for_page_counts() -> dict[str, int]:
    """Ask once for the page count of every math type."""
    prompt = (
        "Enter the number of pages for each type in this format:\n"
        "add=1, sub=1, mul=1, div=1\n"
        "Pages: "
    )
    while True:
        try:
            response = input(prompt)
        except EOFError:
            return DEFAULT_PAGE_COUNTS.copy()
        try:
            return parse_page_counts(response)
        except ValueError as exc:
            print(f"Invalid page counts: {exc}")


def build_worksheet_latex(
    page_counts: Mapping[str, int] | Sequence[int] | None = None,
    **kwargs: int,
) -> str:
    """Build the worksheet packet with one header per math type."""
    if page_counts is None:
        counts = DEFAULT_PAGE_COUNTS.copy()
    elif isinstance(page_counts, Mapping):
        counts = parse_page_counts(json.dumps(page_counts))
    else:
        if len(page_counts) != 4:
            raise ValueError("A four-item sequence is required: addition, subtraction, multiplication, division")
        counts = dict(zip(("addition", "subtraction", "multiplication", "division"), page_counts))
        counts = parse_page_counts(json.dumps(counts))

    if kwargs:
        counts = parse_page_counts(
            json.dumps({**counts, **{key.lower(): value for key, value in kwargs.items()}})
        )

    generators = {
        "addition": (generate_addition_problems, "Addition Practice"),
        "subtraction": (generate_subtraction_problems, "Subtraction Practice"),
        "multiplication": (generate_multiplication_problems, "Multiplication Practice"),
        "division": (generate_division_problems, "Division Practice"),
    }

    pages: list[str] = []
    for math_type, (generator, title) in generators.items():
        page_count = counts[math_type]
        if page_count == 0:
            continue

        total_problem_count = (
            FIRST_PAGE_PROBLEM_COUNT
            + (page_count - 1) * CONTINUATION_PAGE_PROBLEM_COUNT
        )
        starting_problem_number = 1
        for page_index in range(page_count):
            problem_count = (
                FIRST_PAGE_PROBLEM_COUNT
                if page_index == 0
                else CONTINUATION_PAGE_PROBLEM_COUNT
            )
            problems = generator(problem_count)
            if page_index == 0:
                page_text = (
                    "\\begin{center}\n"
                    "\\textbf{\\Large " + title + "}\n"
                    "\\end{center}\n"
                    "\\noindent Name: \\rule{1.55in}{0.4pt}\\hfill "
                    "Date: \\rule{0.9in}{0.4pt}\\hfill "
                    f"Score: \\rule{{0.45in}}{{0.4pt}} / {total_problem_count}\n"
                    "\\vspace{0.12in}\\hrule\\vspace{0.16in}\n"
                )
            else:
                # Continuation pages keep the questions together and omit the
                # repeated header for this math type.
                page_text = "\\vspace{0.12in}\n"

            page_text += (
                "\\renewcommand{\\arraystretch}{1.0}\n"
                "\\begin{tabularx}{\\textwidth}{@{}XXX@{}}\n"
                + format_problem_grid(problems, starting_problem_number)
                + "\n\\end{tabularx}\n"
                + "\\vfill\n"
                + r"\noindent\hfill\thepage"
            )
            pages.append(page_text)
            starting_problem_number += problem_count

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
        "\\setlength{\\parindent}{0pt}\n"
        "\\begin{document}\n"
        + body
        + "\\end{document}\n"
    )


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
    page_counts = ask_for_page_counts()
    pdf_path = compile_worksheet(tex_path, page_counts)
    print(f"Created {tex_path}")
    print(f"Created {pdf_path}")


if __name__ == "__main__":
    main()
