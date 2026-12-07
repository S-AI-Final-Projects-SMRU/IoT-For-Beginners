# R15-T003: Sensor-Message Validation (Compare Two Approaches)

This applied lab extends [Introduction to IoT](../../README.md) with a local-only JSON sensor-message validator implemented using the Python 3 standard library.

## How it connects to the lesson

- **Sensor telemetry schema**: Each simulated JSON payload represents a sensor reading with `device_id` (non-empty string), `timestamp` (integer, excluding booleans), and `reading` (finite integer or float, excluding booleans). Additional JSON fields are allowed.
- **Ordering and identity**: Accepted messages are ordered by `timestamp` ascending, and duplicate `(device_id, timestamp)` pairs are rejected (`duplicate`) so repeated deliveries are not processed twice.
- **Malformed payloads**: Invalid JSON (`invalid_json`), missing required fields (`missing_fields`), invalid device IDs (`invalid_device_id`), non-integer timestamps (`invalid_timestamp`), and non-numeric readings such as strings (`invalid_reading`) are rejected with clear reasons.
- **Two-approach comparison**: Compares **Approach 1** (the direct validation, deduplication, and sorting implementation) against **Approach 2** (a manually prepared expected-result table for the exact same input fixture).

## Scope and limitations

- **Simulated / local-only**: Uses in-memory JSON strings instead of physical sensors, MQTT brokers, or Azure IoT Hub.
- **No persistence or networking**: Duplicate detection only tracks `(device_id, timestamp)` pairs within a single local run.

## Exact invocation and expected output

Run from the repository root with Python 3:

```bash
python3 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003/example.py
```

Expected output:

```text
Input JSON messages:
  1. {"device_id": "A", "timestamp": 2, "reading": 22.5}
  2. {"device_id": "A", "timestamp": 1, "reading": 21.0}
  3. {"device_id": "A", "timestamp": 1, "reading": 21.0}
  4. {"device_id": "A", "timestamp": 3, "reading": "42"}

Approach 1 (Direct implementation) - Accepted (sorted by timestamp):
  {'device_id': 'A', 'timestamp': 1, 'reading': 21.0}
  {'device_id': 'A', 'timestamp': 2, 'reading': 22.5}

Approach 1 (Direct implementation) - Rejected:
  reason=duplicate | raw={"device_id": "A", "timestamp": 1, "reading": 21.0}
  reason=invalid_reading | raw={"device_id": "A", "timestamp": 3, "reading": "42"}

Approach 2 (Expected-result table) - Accepted:
  {'device_id': 'A', 'timestamp': 1, 'reading': 21.0}
  {'device_id': 'A', 'timestamp': 2, 'reading': 22.5}

Approach 2 (Expected-result table) - Rejected:
  reason=duplicate | raw={"device_id": "A", "timestamp": 1, "reading": 21.0}
  reason=invalid_reading | raw={"device_id": "A", "timestamp": 3, "reading": "42"}

Both approaches match: True
```

## Run unit tests

```bash
python3 -m unittest discover -s 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003 -p "test_*.py"
```
