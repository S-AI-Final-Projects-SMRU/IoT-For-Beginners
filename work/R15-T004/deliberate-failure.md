# R15-T004 Deliberate Test Failure

- **Temporary mutation**: Temporarily removed `max(0.0, ...)` clamping in `daily_gdd` (`2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t004/example.py`), changing `return float(max(0.0, average - base_temp))` to `return float(average - base_temp)`.
- **Command**:
  ```bash
  python3 -m unittest discover -s 2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t004 -p "test_*.py"
  ```
- **Exit code**: `1`
- **Actual failure output** (`FAILED (failures=4)`):
  ```text
  FF..F.F
  ======================================================================
  FAIL: test_boundary_cases (test_example.GrowingDegreeTests.test_boundary_cases)
  ...
  AssertionError: -10.0 != 0.0

  ======================================================================
  FAIL: test_default_fixture_daily_contributions_running_totals_and_total (test_example.GrowingDegreeTests.test_default_fixture_daily_contributions_running_totals_and_total)
  ...
  AssertionError: Lists differ: [2.0, 6.0, -5.0] != [2.0, 6.0, 0.0]

  FAIL: test_main_cli_output (test_example.GrowingDegreeTests.test_main_cli_output)
  ...
  AssertionError: 'Base[155 chars]max=8 | Daily GDD: -5.0 | Running Total: 3.0\nTotal GDD: 3.0\n' != 'Base[155 chars]max=8 | Daily GDD: 0.0 | Running Total: 8.0\nTotal GDD: 8.0\n'

  FAIL: test_state_trace_invariants (test_example.GrowingDegreeTests.test_state_trace_invariants)
  ...
  AssertionError: -5.0 not greater than or equal to 0.0

  ----------------------------------------------------------------------
  Ran 7 tests in 0.001s

  FAILED (failures=4)
  ```
- **Restoration**: Immediately restored `return float(max(0.0, average - base_temp))` in `example.py` and confirmed all 7 tests pass with exit code `0`.
