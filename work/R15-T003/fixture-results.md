# R15-T003 Fixture Results

- **Python version**: `Python 3.14.8` (`python3 --version`)
- **Command**:
  ```bash
  python3 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003/example.py
  ```
- **Exact fixture inputs**:
  1. `{"device_id": "A", "timestamp": 2, "reading": 22.5}`
  2. `{"device_id": "A", "timestamp": 1, "reading": 21.0}`
  3. `{"device_id": "A", "timestamp": 1, "reading": 21.0}`
  4. `{"device_id": "A", "timestamp": 3, "reading": "42"}`
- **Expected vs. actual**:
  - Accepted (sorted by timestamp): `[{'device_id': 'A', 'timestamp': 1, 'reading': 21.0}, {'device_id': 'A', 'timestamp': 2, 'reading': 22.5}]`
  - Rejected: `duplicate` for the second `("A", 1)` and `invalid_reading` for `"42"`
  - Both Approach 1 (direct implementation) and Approach 2 (manually prepared expected-result table) match (`Both approaches match: True`).
- **Actual output** (exit code `0`):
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
