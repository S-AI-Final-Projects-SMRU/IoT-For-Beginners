# R15-T005: Automated Plant Watering (Offline Service Adapter)

This applied lab extends [Automated plant watering](../../README.md) with a local-only hysteresis controller that isolates the external sensor dependency behind a callable interface using the Python 3 standard library.

## Callable interface and local adapter

- **Callable interface (`MoistureReader`)**: `run_watering_controller(read_moisture, steps, initial_state="off")` depends only on a zero-argument callable `Callable[[], int]` returning an integer reading in `0..1023`.
- **Deterministic local adapter (`LocalMoistureAdapter`)**: Implements `__call__() -> int` over an in-memory sequence of readings (`[700, 250, 400, 650]` by default) so the controller can be tested without Grove hardware or CounterFit.
- **Hysteresis contract**: Switches watering `"on"` below `300`, switches `"off"` above `600`, and retains the previous state at `300..600` (including `300` and `600`). Note that this applied-lab contract is distinct from the main lesson's MQTT snippet (`soil_moisture > 450`).

## What this mock does NOT establish

- Does **not** verify real sensor or ADC accuracy, calibration, or electrical noise.
- Does **not** verify actual relay switching, pump power draw, or soil-water soak-through timing.
- Does **not** verify MQTT broker connectivity, threading, or cloud/IoT Hub authentication.

## Exact invocation and expected output

Run from the repository root with Python 3:

```bash
python3 2-farm/lessons/3-automated-plant-watering/applied-labs/r15-t005/example.py
```

Expected output:

```text
Initial state: off
Readings: [700, 250, 400, 650]
Watering states: ['off', 'on', 'on', 'off']
```

## Run unit tests

```bash
python3 -m unittest discover -s 2-farm/lessons/3-automated-plant-watering/applied-labs/r15-t005 -p "test_*.py"
```
