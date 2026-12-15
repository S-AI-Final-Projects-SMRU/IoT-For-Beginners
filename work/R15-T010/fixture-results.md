# R15-T010 Fixture & Applied Question Results

- **Tool versions**:
  - `python3 --version`: `Python 3.14.8`
  - `git --version`: `git version 2.54.0 (Apple Git-157)`
- **Command**:
  ```bash
  python3 2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010/example.py
  ```
- **Exact fixture inputs**:
  1. `{"device_id": "A", "timestamp": 2, "reading": 512}`
  2. `{"device_id": "A", "timestamp": 1, "reading": 480}`
  3. `{"device_id": "A", "timestamp": 1, "reading": 495}`
  4. `{"device_id": "B", "timestamp": 1, "reading": "dry"}`
  5. `{"device_id": "B", "timestamp": 2, "reading": 430}`
- **Expected vs. actual** (exit code `0`):
  - Accepted (ordered by `(timestamp, device_id)`):
    - `{'device_id': 'A', 'timestamp': 1, 'reading': 480}`
    - `{'device_id': 'A', 'timestamp': 2, 'reading': 512}`
    - `{'device_id': 'B', 'timestamp': 2, 'reading': 430}`
  - Duplicate: `duplicate_device_timestamp` for `{"device_id": "A", "timestamp": 1, "reading": 495}`
  - Rejected: `invalid_reading` for `{"device_id": "B", "timestamp": 1, "reading": "dry"}`
  - Applied questions Q1, Q2, Q3 executable checks: all passed (exit code `0`).
- **Actual output**:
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
