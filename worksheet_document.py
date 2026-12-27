"""Format math problems and assemble worksheet LaTeX."""

import json
from collections.abc import Mapping, Sequence

from generators.addition import generate_addition_problems
from generators.division import generate_division_problems
from generators.multiplication import generate_multiplication_problems
from generators.subtraction import generate_subtraction_problems
from worksheet_input import DEFAULT_PAGE_COUNTS, parse_page_counts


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
    for row_start in range(0, len(problems), 3):
        cells = [
            format_problem_item(
                start_number + index,
                problems[index],
                "1.08in",
            )
            for index in range(row_start, row_start + 3)
        ]
        rows.append(" & ".join(cells) + r" \\[0.10in]")
    return "\n".join(rows)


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
            raise ValueError(
                "A four-item sequence is required: addition, subtraction, "
                "multiplication, division"
            )
        counts = dict(
            zip(
                ("addition", "subtraction", "multiplication", "division"),
                page_counts,
            )
        )
        counts = parse_page_counts(json.dumps(counts))

    if kwargs:
        counts = parse_page_counts(
            json.dumps(
                {**counts, **{key.lower(): value for key, value in kwargs.items()}}
            )
        )

    generators = {
        "addition": (generate_addition_problems, "Addition Practice"),
        "subtraction": (generate_subtraction_problems, "Subtraction Practice"),
        "multiplication": (
            generate_multiplication_problems,
            "Multiplication Practice",
        ),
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
                page_text = "\\vspace{0.12in}\n"

            page_text += (
                "\\renewcommand{\\arraystretch}{1.0}\n"
                "\\begin{tabularx}{\\textwidth}{@{}XXX@{}}\n"
                + format_problem_grid(problems, starting_problem_number)
                + "\n\\end{tabularx}\n"
                + "\\vfill\n"
                + r"{\color[gray]{0.65}\footnotesize\noindent\hfill Page "
                + r"\thepage\ of \pageref{LastPage}}"
            )
            pages.append(page_text)
            starting_problem_number += problem_count

    body = "\\newpage\n".join(pages)

    return (
        "\\documentclass[12pt]{article}\n"
        "\\usepackage[margin=0.55in]{geometry}\n"
        "\\usepackage{amsmath}\n"
        "\\usepackage{array}\n"
        "\\usepackage{color}\n"
        "\\usepackage{tabularx}\n"
        "\\usepackage[scaled=0.95]{helvet}\n"
        "\\renewcommand{\\familydefault}{\\sfdefault}\n"
        "\\setlength{\\tabcolsep}{5pt}\n"
        "\\pagestyle{empty}\n"
        "\\setlength{\\parindent}{0pt}\n"
        "\\makeatletter\n"
        "\\AtEndDocument{\\immediate\\write\\@auxout{"
        "\\string\\newlabel{LastPage}{{}{\\thepage}}}}\n"
        "\\makeatother\n"
        "\\begin{document}\n"
        + body
        + "\\end{document}\n"
    )
