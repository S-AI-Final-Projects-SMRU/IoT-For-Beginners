# R15-T001 Fixture Results

- **Python version**: `Python 3.14.8` (`python3 --version`)
- **Command**:
  ```bash
  python3 2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t001/example.py
  ```
- **Exact fixture inputs**: `[700, 250, 400, 650]` (starting from `initial_state="off"`)
- **Expected output**: `["off", "on", "on", "off"]`
- **Actual output** (exit code `0`):
  ```text
  Initial state: off
  Readings: [700, 250, 400, 650]
  Watering states: ['off', 'on', 'on', 'off']
  ```

## Comparison

Expected and actual results match exactly: `700` (> 600) stays `"off"`, `250` (< 300) switches watering `"on"`, `400` (between 300 and 600) retains `"on"`, and `650` (> 600) switches watering `"off"`, yielding `['off', 'on', 'on', 'off']`.
