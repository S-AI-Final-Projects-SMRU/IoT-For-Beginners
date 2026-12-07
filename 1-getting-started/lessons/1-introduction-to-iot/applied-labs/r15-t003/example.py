"""Local sensor-message validation example for Lesson 1 (R15-T003).

Validates JSON sensor messages with device_id, timestamp, and numeric reading;
orders accepted messages by timestamp; rejects duplicates and malformed payloads;
and compares the direct implementation against a manually prepared expected-result
table using identical inputs.
"""

from __future__ import annotations

import json
import math
from typing import Any

REQUIRED_FIELDS = ("device_id", "timestamp", "reading")

DEFAULT_FIXTURE: list[str] = [
    '{"device_id": "A", "timestamp": 2, "reading": 22.5}',
    '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
    '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
    '{"device_id": "A", "timestamp": 3, "reading": "42"}',
]

# Approach 2: Manually prepared expected-result table for DEFAULT_FIXTURE.
EXPECTED_FIXTURE_RESULT: dict[str, list[dict[str, Any]]] = {
    "accepted": [
        {"device_id": "A", "timestamp": 1, "reading": 21.0},
        {"device_id": "A", "timestamp": 2, "reading": 22.5},
    ],
    "rejected": [
        {"raw": DEFAULT_FIXTURE[2], "reason": "duplicate"},
        {"raw": DEFAULT_FIXTURE[3], "reason": "invalid_reading"},
    ],
}


def validate_message(raw_json: str) -> tuple[dict[str, Any] | None, str | None]:
    """Parse and validate a single JSON sensor message."""
    try:
        payload = json.loads(raw_json)
    except (json.JSONDecodeError, TypeError):
        return None, "invalid_json"

    if not isinstance(payload, dict):
        return None, "invalid_json"

    if any(field not in payload for field in REQUIRED_FIELDS):
        return None, "missing_fields"

    device_id = payload["device_id"]
    if not isinstance(device_id, str) or device_id.strip() == "":
        return None, "invalid_device_id"

    timestamp = payload["timestamp"]
    if isinstance(timestamp, bool) or not isinstance(timestamp, int):
        return None, "invalid_timestamp"

    reading = payload["reading"]
    if isinstance(reading, bool) or not isinstance(reading, (int, float)):
        return None, "invalid_reading"
    if isinstance(reading, float) and not math.isfinite(reading):
        return None, "invalid_reading"

    return payload, None


def process_messages(raw_messages: list[str]) -> dict[str, list[dict[str, Any]]]:
    """Validate, deduplicate by (device_id, timestamp), and sort by timestamp."""
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, int]] = set()

    for raw in raw_messages:
        payload, reason = validate_message(raw)
        if reason is not None or payload is None:
            rejected.append({"raw": raw, "reason": reason})
            continue

        pair = (payload["device_id"], payload["timestamp"])
        if pair in seen_pairs:
            rejected.append({"raw": raw, "reason": "duplicate"})
            continue

        seen_pairs.add(pair)
        accepted.append(payload)

    accepted.sort(key=lambda msg: msg["timestamp"])
    return {"accepted": accepted, "rejected": rejected}


def main() -> int:
    """Run Approach 1 and compare against Approach 2 (expected-result table)."""
    actual = process_messages(DEFAULT_FIXTURE)
    matches = actual == EXPECTED_FIXTURE_RESULT

    print("Input JSON messages:")
    for index, raw in enumerate(DEFAULT_FIXTURE, start=1):
        print(f"  {index}. {raw}")

    print("\nApproach 1 (Direct implementation) - Accepted (sorted by timestamp):")
    for msg in actual["accepted"]:
        print(f"  {msg}")

    print("\nApproach 1 (Direct implementation) - Rejected:")
    for item in actual["rejected"]:
        print(f"  reason={item['reason']} | raw={item['raw']}")

    print("\nApproach 2 (Expected-result table) - Accepted:")
    for msg in EXPECTED_FIXTURE_RESULT["accepted"]:
        print(f"  {msg}")

    print("\nApproach 2 (Expected-result table) - Rejected:")
    for item in EXPECTED_FIXTURE_RESULT["rejected"]:
        print(f"  reason={item['reason']} | raw={item['raw']}")

    print(f"\nBoth approaches match: {matches}")
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
