"""Unit tests for the R15-T009 sensor-message validation and evaluation."""

from __future__ import annotations

import contextlib
import importlib.util
import io
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t009_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class StockSensorMessageTests(unittest.TestCase):
    """Verify message validation, duplicate handling, ordering, and comparison."""

    def test_default_fixture_regression(self) -> None:
        result = example.process_messages(example.DEFAULT_FIXTURE)
        self.assertEqual(
            result,
            {
                "accepted": [
                    {"device_id": "A", "timestamp": 1, "reading": 8},
                    {"device_id": "A", "timestamp": 2, "reading": 7},
                ],
                "duplicates": [
                    {
                        "raw": '{"device_id": "A", "timestamp": 1, "reading": 6}',
                        "device_id": "A",
                        "timestamp": 1,
                        "reason": "duplicate_device_timestamp",
                    }
                ],
                "rejected": [
                    {
                        "raw": '{"device_id": "B", "timestamp": 1, "reading": "seven"}',
                        "reason": "invalid_reading",
                    }
                ],
            },
        )

    def test_out_of_order_timestamps_sorted(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 2, "reading": 5}',
            '{"device_id": "A", "timestamp": 1, "reading": 4}',
        ]
        result = example.process_messages(raw)
        self.assertEqual([m["timestamp"] for m in result["accepted"]], [1, 2])

    def test_duplicate_device_timestamp_reported(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": 8}',
            '{"device_id": "A", "timestamp": 1, "reading": 9}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(
            result["duplicates"][0]["reason"], "duplicate_device_timestamp"
        )

    def test_equal_timestamps_different_devices_accepted_deterministically(self) -> None:
        raw = [
            '{"device_id": "B", "timestamp": 1, "reading": 3}',
            '{"device_id": "A", "timestamp": 1, "reading": 5}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(
            [m["device_id"] for m in result["accepted"]], ["A", "B"]
        )

    def test_string_boolean_and_malformed_inputs_rejected(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": "seven"}',
            '{"device_id": "A", "timestamp": 2, "reading": true}',
            '{"device_id": "A", "timestamp": true, "reading": 5}',
            '{"device_id": "A", "timestamp": 3}',
            '{"device_id": "", "timestamp": 4, "reading": 5}',
            "{broken-json",
        ]
        result = example.process_messages(raw)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(
            [item["reason"] for item in result["rejected"]],
            [
                "invalid_reading",
                "invalid_reading",
                "invalid_timestamp",
                "missing_fields",
                "invalid_device_id",
                "invalid_json",
            ],
        )

    def test_recovery_after_invalid_message(self) -> None:
        raw = [
            '{"device_id": "A", "timestamp": 1, "reading": "bad"}',
            '{"device_id": "A", "timestamp": 1, "reading": 10}',
        ]
        result = example.process_messages(raw)
        self.assertEqual(len(result["rejected"]), 1)
        self.assertEqual(
            result["accepted"],
            [{"device_id": "A", "timestamp": 1, "reading": 10}],
        )

    def test_three_controlled_comparison_configurations(self) -> None:
        rows = example.run_comparison()
        self.assertEqual(len(rows), 3)
        self.assertEqual([(r["label"], r["total"]) for r in rows], [("small", 10), ("medium", 100), ("large", 1000)])
        for row in rows:
            with self.subTest(label=row["label"]):
                self.assertTrue(row["correct"])
                self.assertEqual(
                    row["accepted"] + row["duplicates"] + row["rejected"],
                    row["total"],
                )
                self.assertGreaterEqual(row["elapsed_ms"], 0.0)

    def test_main_cli_output(self) -> None:
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        output = stdout.getvalue()
        self.assertIn("{'device_id': 'A', 'timestamp': 1, 'reading': 8}", output)
        self.assertIn("reason=duplicate_device_timestamp", output)
        self.assertIn("reason=invalid_reading", output)
        self.assertIn("small (n=10): accepted=8, duplicates=1, rejected=1", output)
        self.assertIn("medium (n=100): accepted=80, duplicates=10, rejected=10", output)
        self.assertIn("large (n=1000): accepted=800, duplicates=100, rejected=100", output)


if __name__ == "__main__":
    unittest.main()
