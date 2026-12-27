"""Addition problem generation."""

import random


def generate_addition_problems(count: int = 21) -> list[tuple[int, str, int]]:
    """Return raw addition operand/operator tuples."""
    if count < 1:
        raise ValueError("count must be at least 1")

    problems: list[tuple[int, str, int]] = []
    for _ in range(count):
        first = random.randint(10, 999)
        second = random.randint(10, 999)
        problems.append((first, "+", second))

    return problems
