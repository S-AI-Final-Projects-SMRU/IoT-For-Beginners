"""Unit tests for the R15-T007 sensor-message validation worked example."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t007_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class SensorMessageValidationTests(unittest.TestCase):
    """Verify schema validation, duplicate handling, ordering, and regression."""

    def test_mandatory_fixture_regression(self) -> None:
        result = example.process_messages(example.MANDATORY_FIXTURE)
        self.assertEqual(
            result,
            {
                "accepted": [
                    {"device_id": "A", "timestamp": 1, "reading": 24.0},
                    {"device_id": "A", "timestamp": 2, "reading": 25.5},
                ],
                "duplicates": [
                    {
                        "raw": '{"device_id": "A", "timestamp": 1, "reading": 26.0}',
                        "device_id": "A",
                        "timestamp": 1,
                        "reason": "duplicate_device_timestamp",
                    }
                ],
                "rejected": [
                    {
                        "raw": '{"device_id": "B", "timestamp": 1, "reading": "hot"}',
                        "reason": "invalid_reading",
                    }
                ],
            },
        )

    def test_out_of_order_messages_sorted_by_timestamp(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 10, "reading": 1.0}',
            '{"device_id": "A", "timestamp": 2, "reading": 2.0}',
            '{"device_id": "A", "timestamp": 5, "reading": 3.0}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            [m["timestamp"] for m in result["accepted"]],
            [2, 5, 10],
        )

    def test_duplicate_same_device_and_timestamp(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": 24.0}',
            '{"device_id": "A", "timestamp": 1, "reading": 99.0}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [{"device_id": "A", "timestamp": 1, "reading": 24.0}],
        )
        self.assertEqual(len(result["duplicates"]), 1)
        self.assertEqual(
            result["duplicates"][0]["reason"], "duplicate_device_timestamp"
        )
        self.assertEqual(result["rejected"], [])

    def test_same_timestamp_accepted_for_different_devices(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": 24.0}',
            '{"device_id": "B", "timestamp": 1, "reading": 19.5}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["accepted"]), 2)
        self.assertEqual(result["duplicates"], [])
        self.assertEqual(result["rejected"], [])

    def test_string_reading_rejected(self) -> None:
        raw = ['{"device_id": "B", "timestamp": 1, "reading": "hot"}']
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            result["rejected"],
            [{"raw": raw[0], "reason": "invalid_reading"}],
        )

    def test_missing_required_fields_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1}',
            '{"device_id": "A", "reading": 20}',
            '{"timestamp": 1, "reading": 20}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["missing_fields", "missing_fields", "missing_fields"],
        )

    def test_empty_or_invalid_device_ids_rejected(self) -> None:
        raw = [
            '{"device_id": "", "timestamp": 1, "reading": 20}',
            '{"device_id": "   ", "timestamp": 1, "reading": 20}',
            '{"device_id": 123, "timestamp": 1, "reading": 20}',
            '{"device_id": null, "timestamp": 1, "reading": 20}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_device_id"] * 4,
        )

    def test_invalid_timestamp_types_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1.5, "reading": 20}',
            '{"device_id": "A", "timestamp": "1", "reading": 20}',
            '{"device_id": "A", "timestamp": null, "reading": 20}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_timestamp"] * 3,
        )

    def test_boolean_timestamp_and_reading_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": true, "reading": 20}',
            '{"device_id": "A", "timestamp": false, "reading": 20}',
            '{"device_id": "A", "timestamp": 1, "reading": true}',
            '{"device_id": "A", "timestamp": 2, "reading": false}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            [
                "invalid_timestamp",
                "invalid_timestamp",
                "invalid_reading",
                "invalid_reading",
            ],
        )

    def test_invalid_json_rejected(self) -> None:
        raw = [
            "{not valid json",
            '["not", "an", "object"]',
            "123",
            None,
        ]
        result = example.process_messages(raw)  # type: ignore[arg-type]
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_json"] * 4,
        )

    def test_empty_input(self) -> None:
        self.assertEqual(
            example.process_messages([]),
            {"accepted": [], "duplicates": [], "rejected": []},
        )

    def test_deterministic_ordering_when_timestamps_equal(self) -> None:
        raw = [
            '{"device_id": "C", "timestamp": 5, "reading": 10}',
            '{"device_id": "A", "timestamp": 5, "reading": 11}',
            '{"device_id": "B", "timestamp": 5, "reading": 12}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            [msg["device_id"] for msg in result["accepted"]],
            ["A", "B", "C"],
        )

    def test_boundary_non_finite_and_large_integer_readings(self) -> None:
        huge = 10**400
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": NaN}',
            '{"device_id": "A", "timestamp": 2, "reading": Infinity}',
            f'{{"device_id": "A", "timestamp": 3, "reading": {huge}, "unit": "C"}}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [{"device_id": "A", "timestamp": 3, "reading": huge, "unit": "C"}],
        )
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_reading", "invalid_reading"],
        )

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "Input JSON messages:\n"
            '  1. {"device_id": "A", "timestamp": 2, "reading": 25.5}\n'
            '  2. {"device_id": "A", "timestamp": 1, "reading": 24.0}\n'
            '  3. {"device_id": "A", "timestamp": 1, "reading": 26.0}\n'
            '  4. {"device_id": "B", "timestamp": 1, "reading": "hot"}\n'
            "\n"
            "Accepted messages (ordered by timestamp, device_id):\n"
            "  {'device_id': 'A', 'timestamp': 1, 'reading': 24.0}\n"
            "  {'device_id': 'A', 'timestamp': 2, 'reading': 25.5}\n"
            "\n"
            "Duplicate messages (first occurrence retained):\n"
            '  reason=duplicate_device_timestamp | raw={"device_id": "A", "timestamp": 1, "reading": 26.0}\n'
            "\n"
            "Rejected messages:\n"
            '  reason=invalid_reading | raw={"device_id": "B", "timestamp": 1, "reading": "hot"}\n',
        )


if __name__ == "__main__":
    unittest.main()
