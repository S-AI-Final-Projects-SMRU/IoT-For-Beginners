"""Unit tests for R15-T010 sensor-message validation and applied questions."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t010_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class PlantSecurityMessageValidationTests(unittest.TestCase):
    """Verify message validation, ordering, deduplication, recovery, and Q1-Q3."""

    def test_default_fixture_regression(self) -> None:
        result = example.process_messages(example.DEFAULT_FIXTURE)
        self.assertEqual(
            result,
            {
                "accepted": [
                    {"device_id": "A", "timestamp": 1, "reading": 480},
                    {"device_id": "A", "timestamp": 2, "reading": 512},
                    {"device_id": "B", "timestamp": 2, "reading": 430},
                ],
                "duplicates": [
                    {
                        "raw": '{"device_id": "A", "timestamp": 1, "reading": 495}',
                        "device_id": "A",
                        "timestamp": 1,
                        "reason": "duplicate_device_timestamp",
                    }
                ],
                "rejected": [
                    {
                        "raw": '{"device_id": "B", "timestamp": 1, "reading": "dry"}',
                        "reason": "invalid_reading",
                    }
                ],
            },
        )

    def test_out_of_order_timestamps_sorted(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 2, "reading": 512}',
            '{"device_id": "A", "timestamp": 1, "reading": 480}',
        ]
        result = example.process_messages(raw)
        self.assertEqual([m["timestamp"] for m in result["accepted"]], [1, 2])

    def test_duplicate_device_timestamp_reported(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": 480}',
            '{"device_id": "A", "timestamp": 1, "reading": 495}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(
            result["duplicates"][0]["reason"], "duplicate_device_timestamp"
        )

    def test_string_and_boolean_readings_rejected(self) -> None:
        raw = [
            '{"device_id": "B", "timestamp": 1, "reading": "dry"}',
            '{"device_id": "A", "timestamp": 1, "reading": true}',
            '{"device_id": "A", "timestamp": 2, "reading": false}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_reading", "invalid_reading", "invalid_reading"],
        )

    def test_missing_fields_and_malformed_inputs_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1}',
            '{"device_id": "", "timestamp": 1, "reading": 400}',
            '{"device_id": "A", "timestamp": true, "reading": 400}',
            "{invalid-json",
            '["not", "an", "object"]',
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            [
                "missing_fields",
                "invalid_device_id",
                "invalid_timestamp",
                "invalid_json",
                "invalid_json",
            ],
        )

    def test_equal_timestamps_for_different_devices(self) -> None:
        raw = [
            '{"device_id": "B", "timestamp": 1, "reading": 410}',
            '{"device_id": "A", "timestamp": 1, "reading": 480}',
        ]
        result = example.process_messages(raw)
        self.assertEqual([m["device_id"] for m in result["accepted"]], ["A", "B"])

    def test_recovery_after_invalid_input(self) -> None:
        raw = [
            '{"device_id": "B", "timestamp": 1, "reading": "dry"}',
            '{"device_id": "B", "timestamp": 2, "reading": 430}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["rejected"]), 1)
        self.assertEqual(
            result["accepted"],
            [{"device_id": "B", "timestamp": 2, "reading": 430}],
        )

    def test_question_1_predict_output(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 2, "reading": 512}',
            '{"device_id": "A", "timestamp": 1, "reading": 480}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [
                {"device_id": "A", "timestamp": 1, "reading": 480},
                {"device_id": "A", "timestamp": 2, "reading": 512},
            ],
        )
        self.assertEqual(result["duplicates"], [])
        self.assertEqual(result["rejected"], [])

    def test_question_2_diagnose_failure(self) -> None:
        raw = [
            '{"device_id": "B", "timestamp": 1, "reading": "dry"}',
            '{"device_id": "A", "timestamp": 1, "reading": true}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            ["invalid_reading", "invalid_reading"],
        )

    def test_question_3_boundary_policy(self) -> None:
        raw = [
            '{"device_id": "B", "timestamp": 1, "reading": 410}',
            '{"device_id": "A", "timestamp": 1, "reading": 480}',
            '{"device_id": "A", "timestamp": 1, "reading": 495}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            result["accepted"],
            [
                {"device_id": "A", "timestamp": 1, "reading": 480},
                {"device_id": "B", "timestamp": 1, "reading": 410},
            ],
        )
        self.assertEqual(
            result["duplicates"],
            [
                {
                    "raw": raw[2],
                    "device_id": "A",
                    "timestamp": 1,
                    "reason": "duplicate_device_timestamp",
                }
            ],
        )

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue(),
            "Input JSON messages:\n"
            '  1. {"device_id": "A", "timestamp": 2, "reading": 512}\n'
            '  2. {"device_id": "A", "timestamp": 1, "reading": 480}\n'
            '  3. {"device_id": "A", "timestamp": 1, "reading": 495}\n'
            '  4. {"device_id": "B", "timestamp": 1, "reading": "dry"}\n'
            '  5. {"device_id": "B", "timestamp": 2, "reading": 430}\n'
            "\n"
            "Accepted messages (ordered by timestamp, device_id):\n"
            "  {'device_id': 'A', 'timestamp': 1, 'reading': 480}\n"
            "  {'device_id': 'A', 'timestamp': 2, 'reading': 512}\n"
            "  {'device_id': 'B', 'timestamp': 2, 'reading': 430}\n"
            "\n"
            "Duplicate messages (first occurrence retained):\n"
            '  reason=duplicate_device_timestamp | raw={"device_id": "A", "timestamp": 1, "reading": 495}\n'
            "\n"
            "Rejected messages:\n"
            '  reason=invalid_reading | raw={"device_id": "B", "timestamp": 1, "reading": "dry"}\n',
        )


if __name__ == "__main__":
    unittest.main()
