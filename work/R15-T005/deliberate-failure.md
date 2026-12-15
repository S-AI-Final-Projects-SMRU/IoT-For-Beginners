# R15-T005 Deliberate Test Failure

- **Temporary failing assertion**: Changed expected list in `test_default_sequence_with_local_adapter` (`2-farm/lessons/3-automated-plant-watering/applied-labs/r15-t005/test_example.py`) from `["off", "on", "on", "off"]` to `["off", "on", "off", "off"]` without mutating `example.py`.
- **Command**:
  ```bash
  python3 -m unittest discover -s 2-farm/lessons/3-automated-plant-watering/applied-labs/r15-t005 -p "test_*.py"
  ```
- **Exit code**: `1`
- **Actual failure output**:
  ```text
  ...F.....
  ======================================================================
  FAIL: test_default_sequence_with_local_adapter (test_example.AutomatedWateringTests.test_default_sequence_with_local_adapter)
  ----------------------------------------------------------------------
  Traceback (most recent call last):
    File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/2-farm/lessons/3-automated-plant-watering/applied-labs/r15-t005/test_example.py", line 24, in test_default_sequence_with_local_adapter
      self.assertEqual(
      ~~~~~~~~~~~~~~~~^
          example.run_watering_controller(
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      ...<2 lines>...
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
  Ran 9 tests in 0.003s

  FAILED (failures=1)
  ```
- **Restoration**: Immediately restored `["off", "on", "on", "off"]` and re-ran all 9 tests, passing with exit code `0`.
