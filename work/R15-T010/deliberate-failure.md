# R15-T010 Deliberate Failure Check (Isolated)

- **Isolated check**: Asserted wrong timestamp order `[2, 1, 2]` instead of `[1, 2, 2]` on `DEFAULT_FIXTURE`.
- **Command**:
  ```bash
  python3 -B -c '
  import importlib.util, unittest
  spec = importlib.util.spec_from_file_location("ex", "2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t010/example.py")
  ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)
  res = ex.process_messages(ex.DEFAULT_FIXTURE)
  unittest.TestCase().assertEqual([m["timestamp"] for m in res["accepted"]], [2, 1, 2])
  '
  ```
- **Exit code**: `1`
- **Actual failure output**:
  ```text
  Traceback (most recent call last):
    File "<string>", line 6, in <module>
      unittest.TestCase().assertEqual([m["timestamp"] for m in res["accepted"]], [2, 1, 2])
      ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 925, in assertEqual
      assertion_func(first, second, msg=msg)
      ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 1131, in assertListEqual
      self.assertSequenceEqual(list1, list2, msg, seq_type=list)
      ~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    File "/opt/homebrew/Cellar/python@3.14/3.14.8/Frameworks/Python.framework/Versions/3.14/lib/python3.14/unittest/case.py", line 1113, in assertSequenceEqual
      self.fail(msg)
      ~~~~~~~~~^^^^^
  AssertionError: Lists differ: [1, 2, 2] != [2, 1, 2]

  First differing element 0:
  1
  2

  - [1, 2, 2]
  + [2, 1, 2]
  ```
