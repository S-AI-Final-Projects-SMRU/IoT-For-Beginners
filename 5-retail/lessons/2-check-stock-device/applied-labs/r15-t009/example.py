"""Local stock/sensor-message validation and evaluation experiment for Lesson 2 (R15-T009).

Validates JSON messages with device_id, timestamp, and numeric reading;
orders accepted messages by (timestamp, device_id); reports duplicates and
invalid payloads; and compares three controlled batch sizes using the Python 3
standard library only.
"""

from __future__ import annotations

import json
import math
import time
from typing import Any, Iterable

REQUIRED_FIELDS = ("device_id", "timestamp", "reading")

DEFAULT_FIXTURE: list[str] = [
    '{"device_id": "A", "timestamp": 2, "reading": 7}',
    '{"device_id": "A", "timestamp": 1, "reading": 8}',
    '{"device_id": "A", "timestamp": 1, "reading": 6}',
    '{"device_id": "B", "timestamp": 1, "reading": "seven"}',
]

COMPARISON_SIZES: tuple[tuple[str, int], ...] = (
    ("small", 10),
    ("medium", 100),
    ("large", 1000),
)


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
    """Validate, deduplicate by (device_id, timestamp), and sort accepted messages."""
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


def build_controlled_batch(size: int) -> list[str]:
    """Generate a deterministic batch of size (multiple of 10) JSON messages."""
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0 or size % 10 != 0:
        raise ValueError(f"size must be a positive multiple of 10, got {size!r}")

    batch: list[str] = []
    blocks = size // 10
    for block in range(blocks):
        device = f"D{block}"
        # 8 valid out-of-order messages (timestamps 8 down to 1)
        for ts in range(8, 0, -1):
            batch.append(
                json.dumps({"device_id": device, "timestamp": ts, "reading": ts + 10})
            )
        # 1 duplicate of (device, 1)
        batch.append(json.dumps({"device_id": device, "timestamp": 1, "reading": 99}))
        # 1 invalid string reading
        batch.append(
            json.dumps({"device_id": device, "timestamp": 9, "reading": "invalid"})
        )
    return batch


def run_comparison() -> list[dict[str, Any]]:
    """Measure validation-and-ordering runtime and counts across three batch sizes."""
    rows: list[dict[str, Any]] = []
    for label, size in COMPARISON_SIZES:
        batch = build_controlled_batch(size)
        start = time.perf_counter()
        result = process_messages(batch)
        elapsed_ms = (time.perf_counter() - start) * 1000.0

        expected_accepted = (size // 10) * 8
        expected_duplicates = size // 10
        expected_rejected = size // 10
        correct = (
            len(result["accepted"]) == expected_accepted
            and len(result["duplicates"]) == expected_duplicates
            and len(result["rejected"]) == expected_rejected
        )
        rows.append(
            {
                "label": label,
                "total": size,
                "accepted": len(result["accepted"]),
                "duplicates": len(result["duplicates"]),
                "rejected": len(result["rejected"]),
                "elapsed_ms": elapsed_ms,
                "correct": correct,
            }
        )
    return rows


def main() -> int:
    """Run DEFAULT_FIXTURE and the three-configuration controlled comparison."""
    result = process_messages(DEFAULT_FIXTURE)
    print("Default fixture inputs:")
    for index, raw in enumerate(DEFAULT_FIXTURE, start=1):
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

    print("\nControlled comparison (validation + deduplication + sorting):")
    for row in run_comparison():
        print(
            f"  {row['label']} (n={row['total']}): "
            f"accepted={row['accepted']}, duplicates={row['duplicates']}, "
            f"rejected={row['rejected']}, time_ms={row['elapsed_ms']:.3f}, "
            f"correct={row['correct']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
