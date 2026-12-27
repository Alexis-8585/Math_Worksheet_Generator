"""Collect and validate worksheet page counts."""

import json
import re


DEFAULT_PAGE_COUNTS = {
    "addition": 1,
    "subtraction": 1,
    "multiplication": 1,
    "division": 1,
}

PAGE_COUNT_ALIASES = {
    "add": "addition",
    "sub": "subtraction",
    "mul": "multiplication",
    "div": "division",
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
        for key, value in re.findall(
            r"(add|sub|mul|div)\s*[=:]\s*(\d+)",
            response,
            flags=re.IGNORECASE,
        ):
            counts[PAGE_COUNT_ALIASES[key.lower()]] = int(value)

    if not counts:
        raise ValueError("Use the format: add=1, sub=1, mul=1, div=1")

    normalized = DEFAULT_PAGE_COUNTS.copy()
    for key, value in counts.items():
        normalized_key = str(key).strip().lower()
        normalized_key = PAGE_COUNT_ALIASES.get(normalized_key, normalized_key)
        if normalized_key not in normalized:
            raise ValueError(f"Unknown math type: {key}")
        if isinstance(value, bool):
            raise ValueError(
                f"{normalized_key} page count must be a non-negative integer"
            )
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
