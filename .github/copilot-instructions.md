# Math Worksheet Generator Rules
- Generate a `.tex` file and compile it directly into a PDF locally using TinyTeX (`pdflatex` via `subprocess`).
- Structure: `main.py` orchestrates the packet and PDF compilation, and each math type lives in its own module inside `generators/` (`addition.py`, `subtraction.py`, `multiplication.py`, `division.py`).
- Each generator function must return `problems`, a list of LaTeX equation strings.
- Layout: Use `\usepackage{multicol}` for 2- or 3-column high-density pages. No decorative borders.
- Do NOT include or generate an Answer Key section.
- Never let a single file exceed 200 lines.
- Delete unused code instead of commenting it out or leaving fallbacks