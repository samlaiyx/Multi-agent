from __future__ import annotations

from math import sqrt
from typing import Sequence


def calculate_mean(values: Sequence[float] | None) -> float | None:
    """Return the arithmetic mean, or None for empty input."""
    if not values:
        return None
    return sum(values) / len(values)


def calculate_median(values: Sequence[float] | None) -> float | None:
    """Return the median without mutating input, or None when empty."""
    if not values:
        return None
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def calculate_std(values: Sequence[float] | None) -> float | None:
    """Return the population standard deviation, or None for empty input."""
    mean = calculate_mean(values)
    if mean is None:
        return None
    if len(values) == 1:
        return 0.0
    variance = sum((value - mean) ** 2 for value in values) / len(values)
    return sqrt(variance)
