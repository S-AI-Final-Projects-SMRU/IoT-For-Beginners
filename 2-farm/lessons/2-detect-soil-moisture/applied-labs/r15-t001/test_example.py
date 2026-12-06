"""Unit tests for the R15-T001 moisture-control hysteresis example."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t001_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class MoistureHysteresisTests(unittest.TestCase):
    """Verify normal, boundary, and invalid-input hysteresis behavior."""

    def test_default_sequence_from_off(self) -> None:
        readings = [700, 250, 400, 650]
        self.assertEqual(
            example.evaluate_readings(readings, initial_state="off"),
            ["off", "on", "on", "off"],
        )

    def test_boundaries_300_and_600_retain_previous_state(self) -> None:
        # Starting off: 300 and 600 remain off; 299 turns on;
        # then 300 and 600 retain on; 601 turns off; then 600 and 300 retain off.
        readings = [300, 600, 299, 300, 600, 601, 600, 300]
        self.assertEqual(
            example.evaluate_readings(readings, initial_state="off"),
            ["off", "off", "on", "on", "on", "off", "off", "off"],
        )

    def test_adc_range_endpoints_0_and_1023(self) -> None:
        self.assertEqual(
            example.evaluate_readings([0, 1023], initial_state="off"),
            ["on", "off"],
        )

    def test_out_of_range_readings_raise_value_error(self) -> None:
        for invalid in (-1, -100, 1024, 2000):
            with self.subTest(reading=invalid):
                with self.assertRaises(ValueError):
                    example.evaluate_readings([invalid])

    def test_non_integer_readings_raise_value_error(self) -> None:
        for invalid in (400.5, "400", None, True, False):
            with self.subTest(reading=invalid):
                with self.assertRaises(ValueError):
                    example.evaluate_readings([invalid])  # type: ignore[list-item]

    def test_invalid_initial_state_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            example.MoistureHysteresisController(initial_state="idle")

    def test_initial_state_on_retains_and_turns_off(self) -> None:
        self.assertEqual(
            example.evaluate_readings([400, 300, 600, 601], initial_state="on"),
            ["on", "on", "on", "off"],
        )

    def test_empty_readings_returns_empty_list(self) -> None:
        self.assertEqual(example.evaluate_readings([]), [])

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main([])
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "Initial state: off\n"
            "Readings: [700, 250, 400, 650]\n"
            "Watering states: ['off', 'on', 'on', 'off']\n",
        )


if __name__ == "__main__":
    unittest.main()
