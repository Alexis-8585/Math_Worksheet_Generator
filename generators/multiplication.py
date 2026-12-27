"""Multiplication problem generation."""

import random


def generate_multiplication_problems(count: int = 21) -> list[tuple[int, str, int]]:
    """Return raw multiplication operand/operator tuples."""
    if count < 1:
        raise ValueError("count must be at least 1")

    problems: list[tuple[int, str, int]] = []
    for _ in range(count):
        first, second = sorted((random.randint(0, 12), random.randint(0, 12)), reverse=True)
        problems.append((first, "×", second))

    return problems
