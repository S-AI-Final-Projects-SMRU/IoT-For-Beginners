# R15-T002 Verification Evidence

- **Task**: R15-T002 — Geofence Membership Boundary-Case Lesson Extension (`3-transport/lessons/4-geofences`)
- **Branch**: `R15-T002`
- **Python Version**: `Python 3.14.8` (`python3 --version`)

## 1. CLI Fixture Execution

Command:

```bash
python3 3-transport/lessons/4-geofences/applied-labs/r15-t002/example.py
```

- **Exact fixture inputs**: `[(15, 75), (10, 70), (21, 75), (100, 75)]`
- **Case breakdown and expected vs. actual** (exit code `0`):
  - **Interior valid case**: `(15, 75)` -> expected `inside`, actual `inside`
  - **Smallest valid / inclusive minimum boundary case**: `(10, 70)` -> expected `inside`, actual `inside`
  - **Outside case**: `(21, 75)` -> expected `outside`, actual `outside`
  - **Invalid case**: `(100, 75)` -> expected `rejected` (latitude outside `-90..90`), actual `rejected (latitude 100 is outside valid range -90..90)`

Actual stdout:

```text
Rectangular geofence bounds: lat 10..20, lon 70..80 (inclusive)
(15, 75) -> inside
(10, 70) -> inside
(21, 75) -> outside
(100, 75) -> rejected (latitude 100 is outside valid range -90..90)
```

## 2. Initial Unit Test Run

Command:

```bash
python3 -m unittest discover -s 3-transport/lessons/4-geofences/applied-labs/r15-t002 -p "test_*.py"
```

Actual output (exit code `0`):

```text
...........
----------------------------------------------------------------------
Ran 11 tests in 0.000s

OK
```

## 3. Deliberate Boundary Mutation Test (`<=` changed to `<`)

Temporarily changed the inclusive boundary check in `3-transport/lessons/4-geofences/applied-labs/r15-t002/example.py` from:

```python
if MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON:
```

to the exclusive check:

```python
if MIN_LAT < lat < MAX_LAT and MIN_LON < lon < MAX_LON:
```

Re-ran:

```bash
python3 -m unittest discover -s 3-transport/lessons/4-geofences/applied-labs/r15-t002 -p "test_*.py"
```

Actual failure output (exit code `1`):

```text
......FF...
======================================================================
FAIL: test_maximum_boundary_inclusion (test_example.GeofenceMembershipTests.test_maximum_boundary_inclusion)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/3-transport/lessons/4-geofences/applied-labs/r15-t002/test_example.py", line 28, in test_maximum_boundary_inclusion
    self.assertEqual(example.classify_point(20, 80), "inside")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'outside' != 'inside'
- outside
+ inside


======================================================================
FAIL: test_minimum_boundary_inclusion (test_example.GeofenceMembershipTests.test_minimum_boundary_inclusion)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/mantriprajyot/Developer/SAI-Assignment/IoT-For-Beginners/3-transport/lessons/4-geofences/applied-labs/r15-t002/test_example.py", line 23, in test_minimum_boundary_inclusion
    self.assertEqual(example.classify_point(10, 70), "inside")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'outside' != 'inside'
- outside
+ inside


----------------------------------------------------------------------
Ran 11 tests in 0.001s

FAILED (failures=2)
```

## 4. Restoration Confirmation & Final Test Run

Immediately restored the original inclusive comparison in `example.py`:

```python
if MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON:
```

Re-ran:

```bash
python3 -m unittest discover -s 3-transport/lessons/4-geofences/applied-labs/r15-t002 -p "test_*.py"
```

Actual output (exit code `0`):

```text
...........
----------------------------------------------------------------------
Ran 11 tests in 0.000s

OK
```
