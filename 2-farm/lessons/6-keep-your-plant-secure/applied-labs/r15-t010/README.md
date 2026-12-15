# R15-T010: Sensor-Message Validation — Scenario Assessment

This applied lab extends [Keep your plant secure](../../README.md) with a local-only JSON sensor-message validator and three applied scenario-assessment questions using the Python 3 standard library.

## Lesson connection and simplifications

- **Lesson context**: Lesson 6 explains why IoT telemetry must be protected against spoofed devices and tampered readings (`DeviceId`, SAS tokens with timestamps, X.509 certificates).
- **Local contract**: Models the payload-validation layer (`device_id`, `timestamp`, numeric `reading`), rejecting string/boolean/malformed readings, detecting duplicate `(device_id, timestamp)` pairs (retaining the first occurrence), ordering accepted messages by `(timestamp, device_id)`, and continuing to process valid messages after invalid ones.
- **Where simplifications stop**: Uses in-memory JSON strings only—no cryptography, X.509 certificates, SAS tokens, NTP servers, Azure IoT Hub, or physical sensors.

## Exact commands and expected output

Run from the repository root:

```bash
python3 2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010/example.py
```

Expected output:

```text
Input JSON messages:
  1. {"device_id": "A", "timestamp": 2, "reading": 512}
  2. {"device_id": "A", "timestamp": 1, "reading": 480}
  3. {"device_id": "A", "timestamp": 1, "reading": 495}
  4. {"device_id": "B", "timestamp": 1, "reading": "dry"}
  5. {"device_id": "B", "timestamp": 2, "reading": 430}

Accepted messages (ordered by timestamp, device_id):
  {'device_id': 'A', 'timestamp': 1, 'reading': 480}
  {'device_id': 'A', 'timestamp': 2, 'reading': 512}
  {'device_id': 'B', 'timestamp': 2, 'reading': 430}

Duplicate messages (first occurrence retained):
  reason=duplicate_device_timestamp | raw={"device_id": "A", "timestamp": 1, "reading": 495}

Rejected messages:
  reason=invalid_reading | raw={"device_id": "B", "timestamp": 1, "reading": "dry"}
```

Run unit tests:

```bash
python3 -m unittest discover -s 2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010 -p "test_*.py"
```

---

## Applied Questions

### Question 1 — Predict an output

Given:
```python
[
    '{"device_id": "A", "timestamp": 2, "reading": 512}',
    '{"device_id": "A", "timestamp": 1, "reading": 480}',
]
```
What does `process_messages` return for `accepted`, `duplicates`, and `rejected`?

- **Answer**: `accepted` is `[{'device_id': 'A', 'timestamp': 1, 'reading': 480}, {'device_id': 'A', 'timestamp': 2, 'reading': 512}]`; `duplicates` and `rejected` are `[]`.
- **Rationale**: Both messages pass schema validation and have distinct `(device_id, timestamp)` pairs, so they are accepted and sorted ascending by `(timestamp, device_id)`.
- **Executable check** (exits `0` if correct, nonzero on failure):
  ```bash
  python3 -B -c '
  import importlib.util
  spec = importlib.util.spec_from_file_location("ex", "2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010/example.py")
  ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
  res = ex.process_messages(["{\"device_id\": \"A\", \"timestamp\": 2, \"reading\": 512}", "{\"device_id\": \"A\", \"timestamp\": 1, \"reading\": 480}"])
  assert [m["timestamp"] for m in res["accepted"]] == [1, 2] and res["duplicates"] == [] and res["rejected"] == []
  '
  ```

### Question 2 — Diagnose a failure

When `'{"device_id": "B", "timestamp": 1, "reading": "dry"}'` and `'{"device_id": "A", "timestamp": 1, "reading": true}'` are passed to `process_messages`, both are placed in `rejected` with `reason == "invalid_reading"`. Why?

- **Answer**: `"dry"` is a `str` (not a numeric `int`/`float`), and `true` (`True`) is a Python `bool` (which is a subclass of `int`), so `validate_message` checks `isinstance(reading, bool)` first and rejects both as `invalid_reading`.
- **Rationale**: Accepting strings or booleans as numeric sensor readings would corrupt downstream thresholds or calculations.
- **Executable check**:
  ```bash
  python3 -B -c '
  import importlib.util
  spec = importlib.util.spec_from_file_location("ex", "2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010/example.py")
  ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
  res = ex.process_messages(["{\"device_id\": \"B\", \"timestamp\": 1, \"reading\": \"dry\"}", "{\"device_id\": \"A\", \"timestamp\": 1, \"reading\": true}"])
  assert [r["reason"] for r in res["rejected"]] == ["invalid_reading", "invalid_reading"]
  '
  ```

### Question 3 — Choose a boundary policy

Two devices `"B"` and `"A"` both send valid readings at `timestamp=1`, followed by a second reading from `"A"` at `timestamp=1`. Which boundary policy should apply?

- **Answer**: Accept both `("B", 1)` and `("A", 1)` (sorted deterministically by `(timestamp, device_id)` as `"A"` then `"B"`), and report the second `("A", 1)` as `duplicate_device_timestamp` while retaining the first `("A", 1)`.
- **Rationale**: Different devices can legitimately sample at the same timestamp, so deduplicating by the `(device_id, timestamp)` pair preserves multi-device data while blocking duplicate/replayed messages from the same device. Sorting by `(timestamp, device_id)` ensures deterministic output regardless of arrival order.
- **Executable check**:
  ```bash
  python3 -B -c '
  import importlib.util
  spec = importlib.util.spec_from_file_location("ex", "2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010/example.py")
  ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
  res = ex.process_messages(["{\"device_id\": \"B\", \"timestamp\": 1, \"reading\": 410}", "{\"device_id\": \"A\", \"timestamp\": 1, \"reading\": 480}", "{\"device_id\": \"A\", \"timestamp\": 1, \"reading\": 495}"])
  assert [m["device_id"] for m in res["accepted"]] == ["A", "B"] and res["accepted"][0]["reading"] == 480
  assert len(res["duplicates"]) == 1 and res["duplicates"][0]["reason"] == "duplicate_device_timestamp"
  '
  ```
