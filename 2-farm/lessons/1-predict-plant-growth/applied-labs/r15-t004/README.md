# R15-T004: Growing-Degree Calculation (Invariant & State Trace)

This applied lab extends [Predict plant growth with IoT](../../README.md) with a local-only Growing Degree Days (GDD) calculator implemented with the Python 3 standard library.

## How it connects to the lesson

- **Temperature units (°C)**: Uses daily `(minimum, maximum)` temperatures and a `base` threshold in degrees Celsius (matching the lesson's °C GDD formula).
- **Daily GDD formula**: Computes `max(0, (minimum + maximum) / 2 - base)` so days with an average temperature at or below `base` contribute `0` GDD.
- **State trace & invariant**: Records `Day`, `Daily GDD`, and `Running Total` after each day, and verifies that the running total increases monotonically by each day's contribution and equals the final `Total GDD`.

### State invariant

After processing day $n$:

`running_total = sum(daily_gdd for all processed days)`

For the default fixture `[(8, 16), (12, 20), (2, 8)]` with `base = 10`:

- After day 1: `2`
- After day 2: `2 + 6 = 8`
- After day 3: `2 + 6 + 0 = 8`

Therefore, the final running total equals the sum of all daily contributions: `8`.

## Scope and limitations

- **Simulated / local-only**: Uses in-memory daily `(minimum, maximum)` fixtures instead of physical temperature sensors, CounterFit, MQTT brokers, or CSV server logs.
- **Simplified model**: Does not model real-world crop growth stages, soil moisture, sunlight, or any trained machine-learning model.

## Exact invocation and expected output

Run from the repository root with Python 3:

```bash
python3 2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t004/example.py
```

Expected output for `base = 10` and days `[(8, 16), (12, 20), (2, 8)]`:

```text
Base temperature: 10 C
Day 1: min=8, max=16 | Daily GDD: 2.0 | Running Total: 2.0
Day 2: min=12, max=20 | Daily GDD: 6.0 | Running Total: 8.0
Day 3: min=2, max=8 | Daily GDD: 0.0 | Running Total: 8.0
Total GDD: 8.0
```

## Run unit tests

```bash
python3 -m unittest discover -s 2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t004 -p "test_*.py"
```
