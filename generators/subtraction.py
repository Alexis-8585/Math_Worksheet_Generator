"""Subtraction problem generation."""

import random


def generate_subtraction_problems(count: int = 21) -> list[tuple[int, str, int]]:
    """Return raw subtraction operand/operator tuples."""
    if count < 1:
        raise ValueError("count must be at least 1")

    problems: list[tuple[int, str, int]] = []
    for _ in range(count):
        smaller = random.randint(10, 999)
        larger = random.randint(max(smaller, 20), 999)
        problems.append((larger, "-", smaller))

    return problems
