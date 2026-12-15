"""Local sensor-message validation worked example for Lesson 1 (R15-T007).

Validates JSON sensor messages with device_id, timestamp, and numeric reading;
orders accepted messages by (timestamp, device_id); reports duplicate
(device_id, timestamp) pairs (retaining the first occurrence); and rejects
malformed payloads using the Python 3 standard library only.
"""

from __future__ import annotations

import json
import math
from typing import Any, Iterable

REQUIRED_FIELDS = ("device_id", "timestamp", "reading")

MANDATORY_FIXTURE: list[str] = [
    '{"device_id": "A", "timestamp": 2, "reading": 25.5}',
    '{"device_id": "A", "timestamp": 1, "reading": 24.0}',
    '{"device_id": "A", "timestamp": 1, "reading": 26.0}',
    '{"device_id": "B", "timestamp": 1, "reading": "hot"}',
]


def validate_message(raw_json: str) -> tuple[dict[str, Any] | None, str | None]:
    """Parse and validate a single JSON sensor message."""
    if not isinstance(raw_json, str):
        return None, "invalid_json"

    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError:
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


def process_messages(raw_messages: Iterable[str]) -> dict[str, list[dict[str, Any]]]:
    """Validate, deduplicate, and deterministically order sensor messages.

    Duplicate policy: the first valid occurrence of each (device_id, timestamp)
    pair is retained; subsequent occurrences are recorded in 'duplicates'.
    Accepted messages are sorted deterministically by (timestamp, device_id).
    """
    accepted: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, int]] = set()

    for raw in raw_messages:
        payload, reason = validate_message(raw)
        if reason is not None or payload is None:
            rejected.append({"raw": raw, "reason": reason})
            continue

        pair = (payload["device_id"], payload["timestamp"])
        if pair in seen_pairs:
            duplicates.append(
                {
                    "raw": raw,
                    "device_id": payload["device_id"],
                    "timestamp": payload["timestamp"],
                    "reason": "duplicate_device_timestamp",
                }
            )
            continue

        seen_pairs.add(pair)
        accepted.append(payload)

    accepted.sort(key=lambda msg: (msg["timestamp"], msg["device_id"]))
    return {
        "accepted": accepted,
        "duplicates": duplicates,
        "rejected": rejected,
    }


def main() -> int:
    """Run MANDATORY_FIXTURE and print accepted, duplicate, and rejected results."""
    result = process_messages(MANDATORY_FIXTURE)

    print("Input JSON messages:")
    for index, raw in enumerate(MANDATORY_FIXTURE, start=1):
        print(f"  {index}. {raw}")

    print("\nAccepted messages (ordered by timestamp, device_id):")
    for msg in result["accepted"]:
        print(f"  {msg}")

    print("\nDuplicate messages (first occurrence retained):")
    for item in result["duplicates"]:
        print(f"  reason={item['reason']} | raw={item['raw']}")

    print("\nRejected messages:")
    for item in result["rejected"]:
        print(f"  reason={item['reason']} | raw={item['raw']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
