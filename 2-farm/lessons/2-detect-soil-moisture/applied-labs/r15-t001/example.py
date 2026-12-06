"""Local moisture-control hysteresis example for Lesson 2 (R15-T001).

Simulates a watering actuator controller using 10-bit ADC soil moisture
readings (0..1023) without physical hardware or CounterFit.
"""

from __future__ import annotations

import argparse
from typing import Iterable

MIN_READING = 0
MAX_READING = 1023
ON_THRESHOLD = 300
OFF_THRESHOLD = 600
VALID_STATES = ("off", "on")
DEFAULT_FIXTURE = [700, 250, 400, 650]


def validate_reading(reading: int) -> int:
    """Validate that a moisture reading is an integer within 0..1023."""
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


class MoistureHysteresisController:
    """Stateful hysteresis controller for watering actuator state ('on' / 'off')."""

    def __init__(self, initial_state: str = "off") -> None:
        if initial_state not in VALID_STATES:
            raise ValueError(
                f"initial_state must be one of {VALID_STATES}, got {initial_state!r}"
            )
        self.state = initial_state

    def step(self, reading: int) -> str:
        """Process one moisture reading and return the resulting actuator state."""
        value = validate_reading(reading)
        if value < ON_THRESHOLD:
            self.state = "on"
        elif value > OFF_THRESHOLD:
            self.state = "off"
        return self.state


def evaluate_readings(
    readings: Iterable[int], initial_state: str = "off"
) -> list[str]:
    """Evaluate a sequence of moisture readings and return actuator states."""
    controller = MoistureHysteresisController(initial_state=initial_state)
    return [controller.step(reading) for reading in readings]


def main(argv: list[str] | None = None) -> int:
    """Run the local hysteresis fixture and print inputs and outputs."""
    parser = argparse.ArgumentParser(
        description="Simulate moisture-control hysteresis on 10-bit ADC readings."
    )
    parser.add_argument(
        "--readings",
        type=int,
        nargs="+",
        default=DEFAULT_FIXTURE,
        help="Integer moisture readings in 0..1023 (default: 700 250 400 650).",
    )
    parser.add_argument(
        "--initial-state",
        choices=VALID_STATES,
        default="off",
        help="Starting watering state before the first reading (default: off).",
    )
    args = parser.parse_args(argv)

    try:
        states = evaluate_readings(args.readings, initial_state=args.initial_state)
    except ValueError as exc:
        parser.error(str(exc))

    print(f"Initial state: {args.initial_state}")
    print(f"Readings: {args.readings}")
    print(f"Watering states: {states}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
