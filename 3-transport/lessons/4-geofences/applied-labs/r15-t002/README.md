# R15-T002: Geofence Membership Boundary-Case Example

This applied lab extends [Geofences](../../README.md) with a local-only, inclusive rectangular geofence classifier implemented using the Python 3 standard library.

## What this example demonstrates

- **Coordinate order**: Points are passed as `(latitude, longitude)`.
- **Geofence bounds**:
  - Minimum latitude: `10`
  - Maximum latitude: `20`
  - Minimum longitude: `70`
  - Maximum longitude: `80`
- **Inclusive boundaries (`>=` and `<=`)**: A point lying directly on any edge or corner is classified as `inside`. In Python, `MIN_LAT <= lat <= MAX_LAT and MIN_LON <= lon <= MAX_LON` checks `lat >= 10` and `lat <= 20`, and `lon >= 70` and `lon <= 80`. Because `10 >= 10` and `70 >= 70`, `(10, 70)` equals both inclusive minimum boundaries and is classified as `inside` rather than `outside`.
- **Input validation**: Valid geographic coordinates must have latitude in `-90..90` and longitude in `-180..180`. Non-numeric values, booleans (`True`/`False`), non-finite numbers, and out-of-range coordinates raise `ValueError` instead of being silently classified as `outside`.

## Fixture cases

The default fixture `[(15, 75), (10, 70), (21, 75), (100, 75)]` covers:

- **Interior valid case**: `(15, 75)` -> `inside`
- **Minimum-boundary case within this geofence**: `(10, 70)` -> `inside` (both coordinates equal the inclusive minimum boundaries `10` and `70`)
- **Outside case**: `(21, 75)` -> `outside` (valid latitude `21` exceeds `MAX_LAT = 20`)
- **Invalid case**: `(100, 75)` -> `rejected` (latitude `100` is outside `-90..90`)

## Prerequisites and scope limitations

- **Prerequisite**: Python 3 standard library only (no external packages, Azure Maps keys, or physical GPS hardware).
- **Teaching scope**: This rectangular fixture is a simplified teaching example, **not** a spherical-distance model. It does not compute real-world geodesic distances, search buffers, or represent an actual GPS tracking service.

## Exact run command and expected output

Run from the repository root:

```bash
python3 3-transport/lessons/4-geofences/applied-labs/r15-t002/example.py
```

Expected output:

```text
Rectangular geofence bounds: lat 10..20, lon 70..80 (inclusive)
(15, 75) -> inside
(10, 70) -> inside
(21, 75) -> outside
(100, 75) -> rejected (latitude 100 is outside valid range -90..90)
```

## Exact test command

```bash
python3 -m unittest discover -s 3-transport/lessons/4-geofences/applied-labs/r15-t002 -p "test_*.py"
```
