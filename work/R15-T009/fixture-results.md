# R15-T009 Fixture & Comparison Results

- **Tool versions**:
  - `python3 --version`: `Python 3.14.8`
  - `git --version`: `git version 2.54.0 (Apple Git-157)`
- **Command**:
  ```bash
  python3 5-retail/lessons/2-check-stock-device/applied-labs/r15-t009/example.py
  ```
- **Exact fixture inputs**:
  1. `{"device_id": "A", "timestamp": 2, "reading": 7}`
  2. `{"device_id": "A", "timestamp": 1, "reading": 8}`
  3. `{"device_id": "A", "timestamp": 1, "reading": 6}`
  4. `{"device_id": "B", "timestamp": 1, "reading": "seven"}`
- **Expected vs. actual** (exit code `0`):
  - Accepted (ordered): `[{'device_id': 'A', 'timestamp': 1, 'reading': 8}, {'device_id': 'A', 'timestamp': 2, 'reading': 7}]`
  - Duplicate: `duplicate_device_timestamp` for `{"device_id": "A", "timestamp": 1, "reading": 6}`
  - Rejected: `invalid_reading` for `{"device_id": "B", "timestamp": 1, "reading": "seven"}`
  - Controlled comparison:
    - `small (n=10)`: `accepted=8, duplicates=1, rejected=1, time_ms=0.015, correct=True`
    - `medium (n=100)`: `accepted=80, duplicates=10, rejected=10, time_ms=0.117, correct=True`
    - `large (n=1000)`: `accepted=800, duplicates=100, rejected=100, time_ms=1.142, correct=True`
- **Actual output**:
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
    small (n=10): accepted=8, duplicates=1, rejected=1, time_ms=0.015, correct=True
    medium (n=100): accepted=80, duplicates=10, rejected=10, time_ms=0.117, correct=True
    large (n=1000): accepted=800, duplicates=100, rejected=100, time_ms=1.142, correct=True
  ```
