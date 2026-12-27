"""Division problem generation."""

import random


def generate_division_problems(count: int = 21) -> list[tuple[int, str, int]]:
    """Return raw division operand/operator tuples."""
    if count < 1:
        raise ValueError("count must be at least 1")

    problems: list[tuple[int, str, int]] = []
    for _ in range(count):
        divisor = random.randint(1, 12)
        quotient = random.randint(1, 12)
        dividend = divisor * quotient
        problems.append((dividend, "÷", divisor))

    return problems
