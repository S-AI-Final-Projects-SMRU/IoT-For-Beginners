# R15-T006 Deliberate Failure Check (Isolated)

- **Isolated check**: Without modifying `example.py` or `test_example.py`, asserted that `DEFAULT_SCENARIOS[1]` (`missing_asset_scenario`) returns `status == "pass"`.
- **Command**:
  ```bash
  python3 -B -c '
  import importlib.util, unittest
  spec = importlib.util.spec_from_file_location("ex", "4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t006/example.py")
  ex = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(ex)
  result = ex.evaluate_scenario(ex.DEFAULT_SCENARIOS[1])
  unittest.TestCase().assertEqual(result["status"], "pass")
  '
  ```
- **Exit code**: `1`
- **Actual failure output**:
  ```text
  Traceback (most recent call last):
    File "<string>", line 7, in <module>
      unittest.TestCase().assertEqual(result["status"], "pass")
      ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 925, in assertEqual
      assertion_func(first, second, msg=msg)
      ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 1291, in assertMultiLineEqual
      self.fail(self._formatMessage(msg, standardMsg))
      ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 750, in fail
      raise self.failureException(msg)
  AssertionError: 'fail' != 'pass'
  - fail
  + pass
  ```
