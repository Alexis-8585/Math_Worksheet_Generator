"""Multiplication problem generation."""

import random


def generate_multiplication_problems(count: int = 21) -> list[tuple[int, str, int]]:
    """Return raw multiplication operand/operator tuples."""
    if count < 1:
        raise ValueError("count must be at least 1")

    problems: list[tuple[int, str, int]] = []
    for _ in range(count):
        first = random.randint(0, 12)
        second = random.randint(0, 12)
        problems.append((first, "×", second))

    return problems
