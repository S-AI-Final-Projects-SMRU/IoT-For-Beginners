"""Unit tests for the R15-T005 automated plant-watering offline adapter."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t005_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class AutomatedWateringTests(unittest.TestCase):
    """Verify callable adapter, hysteresis boundaries, and input validation."""

    def test_default_sequence_with_local_adapter(self) -> None:
        readings = [700, 250, 400, 650]
        adapter = example.LocalMoistureAdapter(readings)
        self.assertEqual(
            example.run_watering_controller(
                adapter, steps=len(readings), initial_state="off"
            ),
            ["off", "on", "on", "off"],
        )

    def test_boundaries_300_and_600_retain_previous_state(self) -> None:
        readings = [300, 600, 299, 300, 600, 601, 600, 300]
        adapter = example.LocalMoistureAdapter(readings)
        self.assertEqual(
            example.run_watering_controller(
                adapter, steps=len(readings), initial_state="off"
            ),
            ["off", "off", "on", "on", "on", "off", "off", "off"],
        )

    def test_boundaries_300_and_600_retain_on_state_from_initial_on(self) -> None:
        adapter = example.LocalMoistureAdapter([300, 600])
        self.assertEqual(
            example.run_watering_controller(adapter, steps=2, initial_state="on"),
            ["on", "on"],
        )

    def test_adc_endpoints_0_and_1023(self) -> None:
        adapter = example.LocalMoistureAdapter([0, 1023])
        self.assertEqual(
            example.run_watering_controller(adapter, steps=2, initial_state="off"),
            ["on", "off"],
        )

    def test_custom_callable_interface(self) -> None:
        iterator = iter([400, 300, 600, 601])
        self.assertEqual(
            example.run_watering_controller(
                lambda: next(iterator), steps=4, initial_state="on"
            ),
            ["on", "on", "on", "off"],
        )

    def test_zero_steps_returns_empty_list(self) -> None:
        adapter = example.LocalMoistureAdapter([])
        self.assertEqual(
            example.run_watering_controller(adapter, steps=0, initial_state="off"),
            [],
        )

    def test_out_of_range_and_non_integer_readings_rejected(self) -> None:
        for invalid in (-1, 1024, 400.5, "400", None, True, False):
            with self.subTest(reading=invalid):
                adapter = example.LocalMoistureAdapter([invalid])  # type: ignore[list-item]
                with self.assertRaises(ValueError):
                    example.run_watering_controller(adapter, steps=1)

    def test_invalid_initial_state_and_steps_rejected(self) -> None:
        adapter = example.LocalMoistureAdapter([500])
        with self.assertRaises(ValueError):
            example.run_watering_controller(adapter, steps=1, initial_state="idle")

        for bad_steps in (-1, True, False, 1.5, "2"):
            with self.subTest(steps=bad_steps):
                with self.assertRaises(ValueError):
                    example.run_watering_controller(adapter, steps=bad_steps)  # type: ignore[arg-type]

    def test_exhausted_local_adapter_raises_index_error(self) -> None:
        adapter = example.LocalMoistureAdapter([250])
        with self.assertRaises(IndexError):
            example.run_watering_controller(adapter, steps=2)

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "Initial state: off\n"
            "Readings: [700, 250, 400, 650]\n"
            "Watering states: ['off', 'on', 'on', 'off']\n",
        )


if __name__ == "__main__":
    unittest.main()
