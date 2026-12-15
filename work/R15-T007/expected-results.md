# R15-T007 Expected Results

- **Accepted (ordered by `(timestamp, device_id)`)**:
  1. `{"device_id": "A", "timestamp": 1, "reading": 24.0}`
  2. `{"device_id": "A", "timestamp": 2, "reading": 25.5}`
- **Duplicates (first occurrence retained)**:
  - `{"device_id": "A", "timestamp": 1, "reading": 26.0}` -> `duplicate_device_timestamp`
- **Rejected**:
  - `{"device_id": "B", "timestamp": 1, "reading": "hot"}` -> `invalid_reading`
