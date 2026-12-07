"""Local automated plant-watering hysteresis example for Lesson 3 (R15-T005).

Places the external moisture-sensor dependency behind a callable interface
(MoistureReader) and provides a deterministic local adapter (LocalMoistureAdapter)
using only the Python 3 standard library.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

MIN_READING = 0
MAX_READING = 1023
ON_THRESHOLD = 300
OFF_THRESHOLD = 600
VALID_STATES = ("off", "on")
DEFAULT_FIXTURE = [700, 250, 400, 650]

MoistureReader = Callable[[], int]


class LocalMoistureAdapter:
    """Deterministic local adapter supplying predefined moisture readings."""

    def __init__(self, readings: Sequence[int]) -> None:
        self._readings = list(readings)
        self._index = 0

    def __call__(self) -> int:
        if self._index >= len(self._readings):
            raise IndexError("No more local fixture readings available.")
        value = self._readings[self._index]
        self._index += 1
        return value


def validate_reading(reading: int) -> int:
    """Validate that a moisture reading is an integer in 0..1023."""
    if isinstance(reading, bool) or not isinstance(reading, int):
        raise ValueError(
            f"Moisture reading must be an integer in {MIN_READING}..{MAX_READING}, "
            f"got {type(reading).__name__}: {reading!r}"
        )
    if reading < MIN_READING or reading > MAX_READING:
        raise ValueError(
            f"Moisture reading {reading} is outside valid 10-bit ADC range "
            f"{MIN_READING}..{MAX_READING}."
        )
    return reading


def validate_initial_state(initial_state: str) -> str:
    """Validate that initial_state is 'off' or 'on'."""
    if not isinstance(initial_state, str) or initial_state not in VALID_STATES:
        raise ValueError(
            f"initial_state must be one of {VALID_STATES}, got {initial_state!r}"
        )
    return initial_state


def validate_steps(steps: int) -> int:
    """Validate that steps is a non-negative integer."""
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError(f"steps must be a non-negative integer, got {steps!r}")
    return steps


def step_watering(current_state: str, reading: int) -> str:
    """Compute the next watering state using hysteresis thresholds."""
    state = validate_initial_state(current_state)
    value = validate_reading(reading)
    if value < ON_THRESHOLD:
        return "on"
    if value > OFF_THRESHOLD:
        return "off"
    return state


def run_watering_controller(
    read_moisture: MoistureReader,
    steps: int,
    initial_state: str = "off",
) -> list[str]:
    """Run the watering controller for a fixed number of steps via a callable reader."""
    state = validate_initial_state(initial_state)
    total_steps = validate_steps(steps)
    states: list[str] = []

    for _ in range(total_steps):
        reading = read_moisture()
        state = step_watering(state, reading)
        states.append(state)

    return states


def main() -> int:
    """Run the deterministic local adapter on DEFAULT_FIXTURE and print states."""
    adapter = LocalMoistureAdapter(DEFAULT_FIXTURE)
    states = run_watering_controller(
        adapter, steps=len(DEFAULT_FIXTURE), initial_state="off"
    )
    print("Initial state: off")
    print(f"Readings: {DEFAULT_FIXTURE}")
    print(f"Watering states: {states}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
