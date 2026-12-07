"""Unit tests for the R15-T003 sensor-message validation example."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t003_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class SensorMessageValidationTests(unittest.TestCase):
    """Verify JSON validation, timestamp ordering, deduplication, and comparison."""

    def test_out_of_order_messages_sorted_by_timestamp(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 2, "reading": 22.5}',
            '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [
                {"device_id": "A", "timestamp": 1, "reading": 21.0},
                {"device_id": "A", "timestamp": 2, "reading": 22.5},
            ],
        )
        self.assertEqual(result["rejected"], [])

    def test_duplicate_device_timestamp_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
            '{"device_id": "A", "timestamp": 1, "reading": 25.0}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(
            result["rejected"],
            [{"raw": raw[1], "reason": "duplicate"}],
        )

    def test_different_devices_same_timestamp_both_accepted(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
            '{"device_id": "B", "timestamp": 1, "reading": 19.5}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["accepted"]), 2)
        self.assertEqual(result["rejected"], [])

    def test_string_reading_rejected(self) -> None:
        raw = ['{"device_id": "A", "timestamp": 3, "reading": "42"}']
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            result["rejected"],
            [{"raw": raw[0], "reason": "invalid_reading"}],
        )

    def test_boolean_and_non_finite_readings_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": true}',
            '{"device_id": "A", "timestamp": 2, "reading": false}',
            '{"device_id": "A", "timestamp": 3, "reading": NaN}',
            '{"device_id": "A", "timestamp": 4, "reading": Infinity}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            [
                "invalid_reading",
                "invalid_reading",
                "invalid_reading",
                "invalid_reading",
            ],
        )

    def test_invalid_timestamps_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": true, "reading": 10}',
            '{"device_id": "A", "timestamp": 1.5, "reading": 10}',
            '{"device_id": "A", "timestamp": "1", "reading": 10}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_timestamp", "invalid_timestamp", "invalid_timestamp"],
        )

    def test_invalid_json_missing_fields_and_empty_device_id(self) -> None:
        raw = [
            "{not valid json",
            '["not", "an", "object"]',
            '{"device_id": "A", "timestamp": 1}',
            '{"device_id": "   ", "timestamp": 1, "reading": 10}',
            '{"device_id": 123, "timestamp": 1, "reading": 10}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            [
                "invalid_json",
                "invalid_json",
                "missing_fields",
                "invalid_device_id",
                "invalid_device_id",
            ],
        )

    def test_additional_json_fields_allowed(self) -> None:
        raw = ['{"device_id": "A", "timestamp": 1, "reading": 20, "unit": "C"}']
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [{"device_id": "A", "timestamp": 1, "reading": 20, "unit": "C"}],
        )
        self.assertEqual(result["rejected"], [])

    def test_very_large_integer_reading_accepted(self) -> None:
        huge = 10**400
        raw = [f'{{"device_id": "A", "timestamp": 1, "reading": {huge}}}']
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [{"device_id": "A", "timestamp": 1, "reading": huge}],
        )
        self.assertEqual(result["rejected"], [])

    def test_direct_implementation_matches_expected_table(self) -> None:
        actual = example.process_messages(example.DEFAULT_FIXTURE)
        self.assertEqual(actual, example.EXPECTED_FIXTURE_RESULT)

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("Both approaches match: True", output)
        self.assertIn("reason=duplicate", output)
        self.assertIn("reason=invalid_reading", output)


if __name__ == "__main__":
    unittest.main()
