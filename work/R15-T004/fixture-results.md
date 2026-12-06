# R15-T004 Fixture Results

- **Python version**: `Python 3.14.8` (`python3 --version`)
- **Command**:
  ```bash
  python3 2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t004/example.py
  ```
- **Exact fixture inputs**: `base = 10`, `days = [(8, 16), (12, 20), (2, 8)]`
- **Expected**:
  - Daily GDD contributions: `[2.0, 6.0, 0.0]`
  - Running totals: `[2.0, 8.0, 8.0]`
  - Final total: `8.0`
- **Actual output** (exit code `0`):
  ```text
  Base temperature: 10 C
  Day 1: min=8, max=16 | Daily GDD: 2.0 | Running Total: 2.0
  Day 2: min=12, max=20 | Daily GDD: 6.0 | Running Total: 8.0
  Day 3: min=2, max=8 | Daily GDD: 0.0 | Running Total: 8.0
  Total GDD: 8.0
  ```

## Comparison

Expected and actual results match: Day 1 adds `2.0` (`running_total = 2.0`), Day 2 adds `6.0` (`running_total = 8.0`), Day 3 clamps `(2 + 8) / 2 - 10 = -5.0` to `0.0` (`running_total = 8.0`), and `Total GDD` equals `8.0`.
