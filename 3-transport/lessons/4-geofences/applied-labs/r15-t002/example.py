"""Local inclusive rectangular geofence example for Lesson 4 (R15-T002).

This is a simplified rectangular teaching fixture using (latitude, longitude)
coordinates and the Python 3 standard library only. It is NOT a
spherical-distance model and does not represent a real GPS tracking service.
"""

from __future__ import annotations

import math

MIN_LAT = 10
MAX_LAT = 20
MIN_LON = 70
MAX_LON = 80

VALID_LAT_MIN = -90
VALID_LAT_MAX = 90
VALID_LON_MIN = -180
VALID_LON_MAX = 180

DEFAULT_FIXTURE: list[tuple[int | float, int | float]] = [
    (15, 75),
    (10, 70),
    (21, 75),
    (100, 75),
]


def validate_coordinate(
    value: int | float, name: str, minimum: float, maximum: float
) -> int | float:
    """Validate that a coordinate is a finite number within [minimum, maximum]."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"{name} must be a number in {minimum}..{maximum}, "
            f"got {type(value).__name__}: {value!r}"
        )
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    if value < minimum or value > maximum:
        raise ValueError(
            f"{name} {value} is outside valid range {minimum}..{maximum}"
        )
    return value


def classify_point(latitude: int | float, longitude: int | float) -> str:
    """Classify (latitude, longitude) as 'inside' or 'outside' the rectangle."""
    lat = validate_coordinate(latitude, "latitude", VALID_LAT_MIN, VALID_LAT_MAX)
    lon = validate_coordinate(longitude, "longitude", VALID_LON_MIN, VALID_LON_MAX)

    if MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON:
        return "inside"
    return "outside"


def main() -> int:
    """Run the local geofence fixture and print readable classifications."""
    print(
        f"Rectangular geofence bounds: lat {MIN_LAT}..{MAX_LAT}, "
        f"lon {MIN_LON}..{MAX_LON} (inclusive)"
    )
    for lat, lon in DEFAULT_FIXTURE:
        try:
            result = classify_point(lat, lon)
            print(f"({lat}, {lon}) -> {result}")
        except ValueError as exc:
            print(f"({lat}, {lon}) -> rejected ({exc})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
