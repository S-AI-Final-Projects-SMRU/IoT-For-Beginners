# R15-T005 Fixture Results

- **Python version**: `Python 3.14.8` (`python3 --version`)
- **Command**:
  ```bash
  python3 2-farm/lessons/3-automated-plant-watering/applied-labs/r15-t005/example.py
  ```
- **Exact fixture inputs**: `initial_state="off"`, `readings=[700, 250, 400, 650]` via `LocalMoistureAdapter`
- **Expected output**: `['off', 'on', 'on', 'off']`
- **Actual output** (exit code `0`):
  ```text
  Initial state: off
  Readings: [700, 250, 400, 650]
  Watering states: ['off', 'on', 'on', 'off']
  ```

## Comparison

Expected and actual results match: `700` (> 600) stays `"off"`, `250` (< 300) switches `"on"`, `400` (between 300 and 600) retains `"on"`, and `650` (> 600) switches `"off"`.
