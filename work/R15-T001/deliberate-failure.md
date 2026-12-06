# R15-T001 Deliberate Test Failure

- **Temporary mutation**: Changed the expected output in `test_default_sequence_from_off` (`2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t001/test_example.py`) from `["off", "on", "on", "off"]` to `["off", "on", "off", "off"]`.
- **Command**:
  ```bash
  python3 -m unittest discover -s 2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t001 -p "test_*.py"
  ```
- **Exit code**: `1`
- **Actual failure output**:
  ```text
  ..F......
  ======================================================================
  FAIL: test_default_sequence_from_off (test_example.MoistureHysteresisTests.test_default_sequence_from_off)
  ----------------------------------------------------------------------
  Traceback (most recent call last):
    File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t001/test_example.py", line 23, in test_default_sequence_from_off
      self.assertEqual(
      ~~~~~~~~~~~~~~~~^
          example.evaluate_readings(readings, initial_state="off"),
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
          ["off", "on", "off", "off"],
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      )
      ^
  AssertionError: Lists differ: ['off', 'on', 'on', 'off'] != ['off', 'on', 'off', 'off']

  First differing element 2:
  'on'
  'off'

  - ['off', 'on', 'on', 'off']
  ?                 ^

  + ['off', 'on', 'off', 'off']
  ?                 ^^


  ----------------------------------------------------------------------
  Ran 9 tests in 0.001s

  FAILED (failures=1)
  ```
- **Restoration**: Immediately restored `["off", "on", "on", "off"]` in `test_default_sequence_from_off` and confirmed all 9 tests pass with exit code `0`.
