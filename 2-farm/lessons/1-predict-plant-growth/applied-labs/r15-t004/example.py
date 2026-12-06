"""Local growing-degree day (GDD) example for Lesson 1 (R15-T004).

Computes daily GDD = max(0, (minimum + maximum) / 2 - base) in degrees Celsius,
records the intermediate state after each day, and accumulates the total GDD
using the Python 3 standard library only.
"""

from __future__ import annotations

import math
from typing import Iterable

DEFAULT_BASE = 10
DEFAULT_DAYS: list[tuple[int | float, int | float]] = [
    (8, 16),
    (12, 20),
    (2, 8),
]


def validate_number(value: int | float, name: str) -> int | float:
    """Validate that a temperature or base value is a finite int or float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"{name} must be a finite number, got {type(value).__name__}: {value!r}"
        )
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    return value


def daily_gdd(
    minimum: int | float,
    maximum: int | float,
    base: int | float = DEFAULT_BASE,
) -> float:
    """Compute one day's growing-degree contribution above base."""
    min_temp = validate_number(minimum, "minimum")
    max_temp = validate_number(maximum, "maximum")
    base_temp = validate_number(base, "base")

    if min_temp > max_temp:
        raise ValueError(
            f"minimum ({min_temp}) cannot be greater than maximum ({max_temp})."
        )

    average = (min_temp + max_temp) / 2
    return float(max(0.0, average - base_temp))


def accumulate_gdd(
    days: Iterable[tuple[int | float, int | float]],
    base: int | float = DEFAULT_BASE,
) -> dict[str, object]:
    """Accumulate daily GDD and record the intermediate state after each day."""
    base_temp = validate_number(base, "base")
    running_total = 0.0
    trace: list[dict[str, float | int]] = []

    for day_index, (minimum, maximum) in enumerate(days, start=1):
        contribution = daily_gdd(minimum, maximum, base=base_temp)
        running_total += contribution
        trace.append(
            {
                "day": day_index,
                "minimum": minimum,
                "maximum": maximum,
                "daily_gdd": contribution,
                "running_total": running_total,
            }
        )

    return {
        "base": base_temp,
        "trace": trace,
        "total": running_total,
    }


def main() -> int:
    """Run the local GDD fixture and print the day-by-day state trace."""
    result = accumulate_gdd(DEFAULT_DAYS, base=DEFAULT_BASE)
    print(f"Base temperature: {result['base']} C")
    for step in result["trace"]:  # type: ignore[attr-defined]
        print(
            f"Day {step['day']}: min={step['minimum']}, max={step['maximum']} | "
            f"Daily GDD: {step['daily_gdd']} | Running Total: {step['running_total']}"
        )
    print(f"Total GDD: {result['total']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
