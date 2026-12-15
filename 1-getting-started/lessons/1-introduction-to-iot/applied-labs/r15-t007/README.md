# R15-T007: Sensor-Message Validation — Worked Example with Checks

This applied lab extends [Introduction to IoT](../../README.md) with a local-only JSON sensor-message validator and worked input-to-output walkthrough using the Python 3 standard library.

## Purpose and lesson connection

- **IoT telemetry data**: Lesson 1 introduces how IoT sensors gather measurements and send them to services for processing.
- **Message schema & device identity**: Each simulated JSON payload includes `device_id`, `timestamp`, and numeric `reading` so a receiving service knows which device sent the measurement and when.
- **Ordering, duplicates, and malformed payloads**: Demonstrates sorting out-of-order messages by timestamp, catching duplicate `(device_id, timestamp)` deliveries, and rejecting invalid payloads.

## Message schema and validation rules

Each input item must be a JSON object string containing:

- `device_id`: non-empty `str` (whitespace-only or non-string values are rejected as `invalid_device_id`).
- `timestamp`: `int`, excluding `bool` (floats, strings, `None`, and booleans are rejected as `invalid_timestamp`).
- `reading`: finite `int` or `float`, excluding `bool` (strings, booleans, `NaN`, and `Infinity` are rejected as `invalid_reading`).
- Additional JSON fields (such as `"unit": "C"`) are permitted.
- Malformed JSON or non-object JSON values are rejected as `invalid_json`; missing required keys are rejected as `missing_fields`.

## Duplicate policy and timestamp ordering

- **Duplicate policy**: The **first** valid occurrence of each `(device_id, timestamp)` pair is retained in `accepted`. Any later valid message with the same `(device_id, timestamp)` is recorded in `duplicates` with reason `duplicate_device_timestamp` rather than silently discarded. Different devices may share the same `timestamp`.
- **Timestamp ordering**: Accepted messages are sorted deterministically by `(timestamp, device_id)` ascending.

## Worked input-to-output explanation

### Mandatory input messages

1. `{"device_id": "A", "timestamp": 2, "reading": 25.5}`
2. `{"device_id": "A", "timestamp": 1, "reading": 24.0}`
3. `{"device_id": "A", "timestamp": 1, "reading": 26.0}`
4. `{"device_id": "B", "timestamp": 1, "reading": "hot"}`

### Step-by-step classification

1. **Input 1 (`A`, `timestamp=2`, `reading=25.5`)**: Valid schema; pair `("A", 2)` is new → **accepted**.
2. **Input 2 (`A`, `timestamp=1`, `reading=24.0`)**: Valid schema; pair `("A", 1)` is new → **accepted**.
3. **Input 3 (`A`, `timestamp=1`, `reading=26.0`)**: Valid schema, but `("A", 1)` was already accepted in Input 2 → classified as **duplicate** (`duplicate_device_timestamp`).
4. **Input 4 (`B`, `timestamp=1`, `reading="hot"`)**: `reading` is a string (`"hot"`), not an `int` or `float` → **rejected** (`invalid_reading`).

### Final ordering

Accepted messages `[Input 1 (t=2), Input 2 (t=1)]` are sorted by `(timestamp, device_id)`, producing timestamp `1` (`24.0`) followed by timestamp `2` (`25.5`).

## Exact commands and expected output

Run the example from the repository root:

```bash
python3 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t007/example.py
```

Expected output:

```text
Input JSON messages:
  1. {"device_id": "A", "timestamp": 2, "reading": 25.5}
  2. {"device_id": "A", "timestamp": 1, "reading": 24.0}
  3. {"device_id": "A", "timestamp": 1, "reading": 26.0}
  4. {"device_id": "B", "timestamp": 1, "reading": "hot"}

Accepted messages (ordered by timestamp, device_id):
  {'device_id': 'A', 'timestamp': 1, 'reading': 24.0}
  {'device_id': 'A', 'timestamp': 2, 'reading': 25.5}

Duplicate messages (first occurrence retained):
  reason=duplicate_device_timestamp | raw={"device_id": "A", "timestamp": 1, "reading": 26.0}

Rejected messages:
  reason=invalid_reading | raw={"device_id": "B", "timestamp": 1, "reading": "hot"}
```

Run the unit tests from the repository root:

```bash
python3 -m unittest discover -s 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t007 -p "test_*.py"
```

## Scope and limitations

- **Local simulation only**: Uses fictional in-memory JSON strings and Python 3's standard library (`json`, `math`, `unittest`).
- **No external infrastructure**: Does not connect to physical IoT sensors, MQTT brokers, cloud IoT hubs, or persistent databases. Duplicate detection only applies within a single run.
