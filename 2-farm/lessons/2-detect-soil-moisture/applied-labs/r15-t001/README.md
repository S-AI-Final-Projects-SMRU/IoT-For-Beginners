# R15-T001: Moisture-Control Hysteresis (Local Example)

This applied lab extends [Detect soil moisture](../../README.md) with a bounded, local-only hysteresis controller implemented with the Python 3 standard library.

## How it connects to the lesson

- **Sensor reading (`0..1023`)**: Represents a 10-bit ADC reading from a soil moisture sensor (analogous to `adc.read(0)` in the Raspberry Pi and CounterFit examples).
- **Thresholds and deadband (`< 300` on, `> 600` off, `300..600` hold)**: Prevents rapid relay/watering chatter when moisture readings fluctuate near a single cutoff.
- **Actuator state (`"off"` / `"on"`)**: Simulates a binary watering actuator state retained across readings.

## Scope and limitations

- **Simulated / local-only**: Uses in-memory integer fixtures instead of physical Grove hardware, CounterFit, or a real water pump/relay.
- **Threshold polarity**: This exercise uses the explicit rule `< 300` -> `"on"` and `> 600` -> `"off"` for the 10-bit ADC input range `0..1023`. Thresholds `300` and `600` are illustrative teaching values, not calibrated sensor values, and are not tied to the lesson's capacitive/resistive sensor voltage direction.
- **No timing or cloud integration**: Does not sleep between reads, persist state, or send MQTT/IoT Hub telemetry.

## Exact invocation and expected output

Run from the repository root with Python 3:

```bash
python3 2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t001/example.py
```

Expected output for the default fixture `[700, 250, 400, 650]` starting `"off"`:

```text
Initial state: off
Readings: [700, 250, 400, 650]
Watering states: ['off', 'on', 'on', 'off']
```

## Run unit tests

```bash
python3 -m unittest discover -s 2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t001 -p "test_*.py"
```
