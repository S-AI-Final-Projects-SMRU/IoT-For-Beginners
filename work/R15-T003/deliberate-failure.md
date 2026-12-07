# R15-T003 Deliberate Test Failure

- **Temporary mutation**: Temporarily changed `accepted.sort(key=lambda msg: msg["timestamp"])` to `accepted.sort(key=lambda msg: msg["timestamp"], reverse=True)` in `1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003/example.py`.
- **Command**:
  ```bash
  python3 -m unittest discover -s 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003 -p "test_*.py"
  ```
- **Exit code**: `1`
- **Actual failure output**:
  ```text
  ...F...FF.
  ======================================================================
  FAIL: test_direct_implementation_matches_expected_table (test_example.SensorMessageValidationTests.test_direct_implementation_matches_expected_table)
  ----------------------------------------------------------------------
  Traceback (most recent call last):
    File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003/test_example.py", line 130, in test_direct_implementation_matches_expected_table
      self.assertEqual(actual, example.EXPECTED_FIXTURE_RESULT)
      ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  AssertionError: {'acc[36 chars]mp': 2, 'reading': 22.5}, {'device_id': 'A', '[222 chars]g'}]} != {'acc[36 chars]mp': 1, 'reading': 21.0}, {'device_id': 'A', '[222 chars]g'}]}
  Diff is 797 characters long. Set self.maxDiff to None to see it.

  ======================================================================
  FAIL: test_main_cli_output (test_example.SensorMessageValidationTests.test_main_cli_output)
  ----------------------------------------------------------------------
  Traceback (most recent call last):
    File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003/test_example.py", line 136, in test_main_cli_output
      self.assertEqual(exit_code, 0)
      ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^
  AssertionError: 1 != 0

  ======================================================================
  FAIL: test_out_of_order_messages_sorted_by_timestamp (test_example.SensorMessageValidationTests.test_out_of_order_messages_sorted_by_timestamp)
  ----------------------------------------------------------------------
  Traceback (most recent call last):
    File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t003/test_example.py", line 27, in test_out_of_order_messages_sorted_by_timestamp
      self.assertEqual(
      ~~~~~~~~~~~~~~~~^
          result["accepted"],
          ^^^^^^^^^^^^^^^^^^^
      ...<3 lines>...
          ],
          ^^
      )
      ^
  AssertionError: Lists differ: [{'de[23 chars]mp': 2, 'reading': 22.5}, {'device_id': 'A', '[27 chars]1.0}] != [{'de[23 chars]mp': 1, 'reading': 21.0}, {'device_id': 'A', '[27 chars]2.5}]

  First differing element 0:
  {'device_id': 'A', 'timestamp': 2, 'reading': 22.5}
  {'device_id': 'A', 'timestamp': 1, 'reading': 21.0}

  - [{'device_id': 'A', 'reading': 22.5, 'timestamp': 2},
  -  {'device_id': 'A', 'reading': 21.0, 'timestamp': 1}]
  ? ^                                                   ^

  + [{'device_id': 'A', 'reading': 21.0, 'timestamp': 1},
  ? ^                                                   ^

  +  {'device_id': 'A', 'reading': 22.5, 'timestamp': 2}]

  ----------------------------------------------------------------------
  Ran 10 tests in 0.001s

  FAILED (failures=3)
  ```
- **Restoration**: Immediately removed `reverse=True` in `example.py` and re-ran all 10 tests, passing with exit code `0`.
