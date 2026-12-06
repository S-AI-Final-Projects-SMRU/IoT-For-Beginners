"""Unit tests for the R15-T004 growing-degree calculation and state trace."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t004_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class GrowingDegreeTests(unittest.TestCase):
    """Verify GDD formula, state trace, invariants, boundaries, and validation."""

    def test_default_fixture_daily_contributions_running_totals_and_total(self) -> None:
        result = example.accumulate_gdd(
            [(8, 16), (12, 20), (2, 8)],
            base=10,
        )
        trace = result["trace"]
        self.assertEqual([step["daily_gdd"] for step in trace], [2.0, 6.0, 0.0])
        self.assertEqual([step["running_total"] for step in trace], [2.0, 8.0, 8.0])
        self.assertEqual(result["total"], 8.0)

    def test_state_trace_invariants(self) -> None:
        days = [(8, 16), (12, 20), (2, 8), (15, 25)]
        result = example.accumulate_gdd(days, base=10)
        trace = result["trace"]

        self.assertEqual(
            [step["daily_gdd"] for step in trace], [2.0, 6.0, 0.0, 10.0]
        )
        self.assertEqual(
            [step["running_total"] for step in trace], [2.0, 8.0, 8.0, 18.0]
        )
        self.assertEqual(result["total"], 18.0)

        self.assertEqual(len(trace), len(days))
        previous_total = 0.0
        for step in trace:
            self.assertGreaterEqual(step["daily_gdd"], 0.0)
            self.assertEqual(
                step["running_total"], previous_total + step["daily_gdd"]
            )
            self.assertGreaterEqual(step["running_total"], previous_total)
            previous_total = step["running_total"]

        self.assertEqual(
            sum(step["daily_gdd"] for step in trace), result["total"]
        )
        self.assertEqual(trace[-1]["running_total"], result["total"])

    def test_empty_days_returns_empty_trace_and_zero_total(self) -> None:
        result = example.accumulate_gdd([], base=10)
        self.assertEqual(result["trace"], [])
        self.assertEqual(result["total"], 0.0)

    def test_boundary_cases(self) -> None:
        self.assertEqual(example.daily_gdd(10, 10, base=10), 0.0)
        self.assertEqual(example.daily_gdd(14, 14, base=10), 4.0)
        self.assertEqual(example.daily_gdd(-5, 5, base=10), 0.0)

    def test_minimum_greater_than_maximum_rejected(self) -> None:
        with self.assertRaises(ValueError):
            example.accumulate_gdd([(16, 8)], base=10)

    def test_invalid_non_numeric_boolean_and_non_finite_rejected(self) -> None:
        invalid_pairs = [
            (True, 15),
            (10, False),
            ("10", 20),
            (10, None),
            (float("nan"), 20),
            (10, float("inf")),
        ]
        for minimum, maximum in invalid_pairs:
            with self.subTest(minimum=minimum, maximum=maximum):
                with self.assertRaises(ValueError):
                    example.daily_gdd(minimum, maximum, base=10)  # type: ignore[arg-type]

        with self.assertRaises(ValueError):
            example.accumulate_gdd([(10, 20)], base=True)

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "Base temperature: 10 C\n"
            "Day 1: min=8, max=16 | Daily GDD: 2.0 | Running Total: 2.0\n"
            "Day 2: min=12, max=20 | Daily GDD: 6.0 | Running Total: 8.0\n"
            "Day 3: min=2, max=8 | Daily GDD: 0.0 | Running Total: 8.0\n"
            "Total GDD: 8.0\n",
        )


if __name__ == "__main__":
    unittest.main()
