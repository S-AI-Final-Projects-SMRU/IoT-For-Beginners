# R15-T007 Verification Summary

- **Branch**: `R15-T007` (created from `main` `6ae558ee`)
- **CLI regression**: `example.py` exited `0` and matched expected accepted (`[1, 2]`), duplicate (`A/1`), and rejected (`"hot"`) classifications.
- **Unit test suite**: `python3 -m unittest discover -s 1-getting-started/lessons/1-introduction-to-iot/applied-labs/r15-t007 -p "test_*.py"` ran **14** tests and passed (`OK`, exit code `0`).
- **Deliberate failure**: Asserting wrong order `[2, 1]` in an isolated Python process exited `1` with `AssertionError: Lists differ: [1, 2] != [2, 1]`.
- **Scope**: Python 3 standard library only; no physical hardware, MQTT brokers, or cloud services.
