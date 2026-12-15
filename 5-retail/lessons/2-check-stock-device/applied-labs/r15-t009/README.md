# R15-T009: Sensor-Message Validation — Evaluation Experiment

This applied lab extends [Check stock from an IoT device](../../README.md) with a local-only JSON message validator and a controlled three-configuration evaluation experiment using the Python 3 standard library.

## Lesson connection and scope

- **Lesson context**: Lesson 2 covers an IoT device calling an object detector to count stock on shelves and filtering invalid detections.
- **Contract**: Validates JSON messages with `device_id` (non-empty `str`), `timestamp` (`int`, excluding `bool`), and `reading` (finite `int` or `float`, excluding `bool` and `str`); deduplicates `(device_id, timestamp)` pairs (retaining the first occurrence and reporting later ones as `duplicate_device_timestamp`); and sorts accepted messages by `(timestamp, device_id)`.
- **Limitations**: Uses in-memory JSON strings only—no camera, Custom Vision object detector, bounding boxes, or cloud service.

## Controlled comparison methodology

`run_comparison()` generates three deterministic batches via `build_controlled_batch(size)`:

- **small (`n=10`)**: `8` valid, `1` duplicate, `1` invalid string reading
- **medium (`n=100`)**: `80` valid, `10` duplicates, `10` invalid string readings
- **large (`n=1000`)**: `800` valid, `100` duplicates, `100` invalid string readings

It measures validation, deduplication, and sorting runtime (`time.perf_counter() * 1000` in ms) and verifies exact output counts for each configuration. Micro-benchmarks on small local batches reflect local CPU overhead only and do not represent production ingestion throughput.

## Exact commands and expected output

Run from the repository root:

```bash
python3 5-retail/lessons/2-check-stock-device/applied-labs/r15-t009/example.py
```

Expected output (timings vary per run):

```text
Default fixture inputs:
  1. {"device_id": "A", "timestamp": 2, "reading": 7}
  2. {"device_id": "A", "timestamp": 1, "reading": 8}
  3. {"device_id": "A", "timestamp": 1, "reading": 6}
  4. {"device_id": "B", "timestamp": 1, "reading": "seven"}

Accepted messages (ordered by timestamp, device_id):
  {'device_id': 'A', 'timestamp': 1, 'reading': 8}
  {'device_id': 'A', 'timestamp': 2, 'reading': 7}

Duplicate messages (first occurrence retained):
  reason=duplicate_device_timestamp | raw={"device_id": "A", "timestamp": 1, "reading": 6}

Rejected messages:
  reason=invalid_reading | raw={"device_id": "B", "timestamp": 1, "reading": "seven"}

Controlled comparison (validation + deduplication + sorting):
  small (n=10): accepted=8, duplicates=1, rejected=1, time_ms=..., correct=True
  medium (n=100): accepted=80, duplicates=10, rejected=10, time_ms=..., correct=True
  large (n=1000): accepted=800, duplicates=100, rejected=100, time_ms=..., correct=True
```

Run unit tests:

```bash
python3 -m unittest discover -s 5-retail/lessons/2-check-stock-device/applied-labs/r15-t009 -p "test_*.py"
```
