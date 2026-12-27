"""Built-in unittest checks for worksheet generators and PDF compilation."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from generators.addition import generate_addition_problems
from generators.subtraction import generate_subtraction_problems
from generators.multiplication import generate_multiplication_problems
from generators.division import generate_division_problems
from main import (
    build_worksheet_latex,
    compile_worksheet,
    format_problem_item,
    parse_page_counts,
)


PROJECT_DIR = Path(__file__).resolve().parent
class GeneratorTests(unittest.TestCase):
    def assert_problem_list(self, generator, count=21):
        problems = generator(count)
        self.assertEqual(len(problems), count)
        self.assertTrue(all(isinstance(problem, tuple) for problem in problems))
        self.assertTrue(all(len(problem) == 3 for problem in problems))
        self.assertTrue(all(type(problem[0]) is int for problem in problems))
        self.assertTrue(all(type(problem[2]) is int for problem in problems))

    def test_addition_generator(self):
        problems = generate_addition_problems(21)
        self.assert_problem_list(generate_addition_problems)
        for first, operator, second in problems:
            self.assertEqual(operator, "+")
            self.assertGreaterEqual(first, 10)
            self.assertLessEqual(first, 999)
            self.assertGreaterEqual(second, 10)
            self.assertLessEqual(second, 999)

    def test_subtraction_generator(self):
        problems = generate_subtraction_problems(21)
        self.assert_problem_list(generate_subtraction_problems)
        for minuend, operator, subtrahend in problems:
            self.assertEqual(operator, "-")
            self.assertGreaterEqual(minuend, 20)
            self.assertGreaterEqual(subtrahend, 10)
            self.assertLessEqual(minuend, 999)
            self.assertLessEqual(subtrahend, 999)
            self.assertGreaterEqual(minuend - subtrahend, 0)

    def test_multiplication_generator(self):
        problems = generate_multiplication_problems(21)
        self.assert_problem_list(generate_multiplication_problems)
        for first, operator, second in problems:
            self.assertEqual(operator, "×")
            self.assertGreaterEqual(first, 0)
            self.assertLessEqual(first, 12)
            self.assertGreaterEqual(second, 0)
            self.assertLessEqual(second, 12)
            self.assertGreaterEqual(first, second)

    def test_division_generator(self):
        problems = generate_division_problems(21)
        self.assert_problem_list(generate_division_problems)
        for dividend, operator, divisor in problems:
            self.assertEqual(operator, "÷")
            self.assertGreaterEqual(dividend, 1)
            self.assertLessEqual(dividend, 144)
            self.assertGreaterEqual(divisor, 1)
            self.assertLessEqual(divisor, 12)
            self.assertEqual(dividend % divisor, 0)


class WorksheetTemplateTests(unittest.TestCase):
    def test_alias_page_count_prompt_format(self):
        counts = parse_page_counts("add=2, sub=1, mul=3, div=4")
        self.assertEqual(counts, {
            "addition": 2,
            "subtraction": 1,
            "multiplication": 3,
            "division": 4,
        })

    def test_question_number_is_adjacent_to_equation(self):
        item = format_problem_item(1, (245, "+", 123))
        self.assertIn(r"\makebox[\linewidth][c]{\textbf{1.}\quad ${\begin{array}{r}", item)

    def test_template_contains_requested_page_layout(self):
        latex = build_worksheet_latex()
        self.assertIn(r"\usepackage[scaled=0.95]{helvet}", latex)
        self.assertIn(r"\begin{tabularx}{\textwidth}{@{}XXX@{}}", latex)
        self.assertEqual(latex.count(r"\begin{tabularx}"), 4)
        self.assertEqual(latex.count(r"Score: \rule{0.45in}{0.4pt} / 24"), 4)
        self.assertIn(
            r"{\color[gray]{0.65}\footnotesize\noindent\hfill Page "
            r"\thepage\ of \pageref{LastPage}}",
            latex,
        )
        self.assertIn(r"\pagestyle{empty}", latex)
        self.assertIn("Addition Practice", latex)
        self.assertIn("Subtraction Practice", latex)
        self.assertIn("Multiplication Practice", latex)
        self.assertIn("Division Practice", latex)

    def test_score_total_covers_all_pages_for_each_operation(self):
        latex = build_worksheet_latex(
            {"addition": 2, "subtraction": 3, "multiplication": 1, "division": 0}
        )
        self.assertIn(r"Score: \rule{0.45in}{0.4pt} / 51", latex)
        self.assertIn(r"Score: \rule{0.45in}{0.4pt} / 78", latex)
        self.assertEqual(latex.count(r"Score: \rule{0.45in}{0.4pt} / 24"), 1)

    def test_continuation_page_has_continuing_numbers(self):
        latex = build_worksheet_latex(
            {"addition": 2, "subtraction": 0, "multiplication": 0, "division": 0}
        )
        self.assertEqual(latex.count(r"\begin{tabularx}"), 2)
        self.assertIn(r"\textbf{25.}", latex)

    def test_numbering_resets_for_each_operation(self):
        latex = build_worksheet_latex(
            {"addition": 2, "subtraction": 1, "multiplication": 0, "division": 0}
        )
        addition_continuation = r"\textbf{25.}"
        subtraction_first = r"\textbf{1.}"
        self.assertIn(addition_continuation, latex)
        self.assertIn(subtraction_first, latex)
        subtraction_start = latex.find("Subtraction Practice")
        self.assertGreater(subtraction_start, latex.find(addition_continuation))
        self.assertIn(r"\textbf{1.}", latex[subtraction_start:])


class MainIntegrationTests(unittest.TestCase):
    def test_total_page_count_matches_six_page_pdf(self):
        page_counts = {
            "addition": 3,
            "subtraction": 1,
            "multiplication": 1,
            "division": 1,
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            tex_path = Path(temp_dir) / "worksheet.tex"
            pdf_path = compile_worksheet(tex_path, page_counts)
            self.assertTrue(pdf_path.is_file())
            aux_content = tex_path.with_suffix(".aux").read_text(encoding="utf-8")

        self.assertIn(r"\newlabel{LastPage}{{}{6}}", aux_content)

    def test_main_runs_and_creates_pdf(self):
        tex_path = PROJECT_DIR / "worksheet.tex"
        pdf_path = PROJECT_DIR / "worksheet.pdf"

        tex_path.unlink(missing_ok=True)
        pdf_path.unlink(missing_ok=True)

        result = subprocess.run(
            [sys.executable, str(PROJECT_DIR / "main.py")],
            cwd=str(PROJECT_DIR),
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stdout + "\n" + result.stderr)
        self.assertTrue(tex_path.is_file(), "worksheet.tex was not created")
        self.assertTrue(pdf_path.is_file(), "worksheet.pdf was not created")
        self.assertGreater(pdf_path.stat().st_size, 0, "worksheet.pdf is empty")


if __name__ == "__main__":
    unittest.main(verbosity=2)
