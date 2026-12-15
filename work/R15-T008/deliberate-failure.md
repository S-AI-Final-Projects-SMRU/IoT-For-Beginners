# R15-T008 Deliberate Failure Check (Isolated)

- **Isolated check**: Asserted `"allow"` instead of `"deny"` for `{"role": "editor", "action": "read", "resource": "internal"}` (where explicit deny overrides a matching allow).
- **Command**:
  ```bash
  python3 -B -c '
  import importlib.util, unittest
  spec = importlib.util.spec_from_file_location("ex", "6-consumer/lessons/2-language-understanding/applied-labs/r15-t008/example.py")
  ex = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(ex)
  result = ex.evaluate_request({"role": "editor", "action": "read", "resource": "internal"})
  unittest.TestCase().assertEqual(result["decision"], "allow")
  '
  ```
- **Exit code**: `1`
- **Actual failure output**:
  ```text
  Traceback (most recent call last):
    File "<string>", line 7, in <module>
      unittest.TestCase().assertEqual(result["decision"], "allow")
      ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 925, in assertEqual
      assertion_func(first, second, msg=msg)
      ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 1291, in assertMultiLineEqual
      self.fail(self._formatMessage(msg, standardMsg))
      ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 750, in fail
      raise self.failureException(msg)
  AssertionError: 'deny' != 'allow'
  - deny
  + allow
  ```
