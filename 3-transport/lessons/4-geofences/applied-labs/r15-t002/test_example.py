"""Unit tests for the R15-T002 geofence membership boundary example."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

_MODULE_PATH = Path(__file__).with_name("example.py")
_SPEC = importlib.util.spec_from_file_location("r15_t002_example", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
example = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(example)


class GeofenceMembershipTests(unittest.TestCase):
    """Verify inclusive rectangular geofence classification and validation."""

    def test_normal_inside_coordinate(self) -> None:
        self.assertEqual(example.classify_point(15, 75), "inside")

    def test_minimum_boundary_inclusion(self) -> None:
        self.assertEqual(example.classify_point(10, 70), "inside")
        self.assertEqual(example.classify_point(10, 75), "inside")
        self.assertEqual(example.classify_point(15, 70), "inside")

    def test_maximum_boundary_inclusion(self) -> None:
        self.assertEqual(example.classify_point(20, 80), "inside")
        self.assertEqual(example.classify_point(20, 75), "inside")
        self.assertEqual(example.classify_point(15, 80), "inside")

    def test_outside_latitude(self) -> None:
        self.assertEqual(example.classify_point(21, 75), "outside")
        self.assertEqual(example.classify_point(9, 75), "outside")

    def test_outside_longitude(self) -> None:
        self.assertEqual(example.classify_point(15, 69), "outside")
        self.assertEqual(example.classify_point(15, 81), "outside")

    def test_invalid_latitude_100_rejected(self) -> None:
        with self.assertRaises(ValueError):
            example.classify_point(100, 75)

    def test_invalid_latitude_below_minus_90_rejected(self) -> None:
        with self.assertRaises(ValueError):
            example.classify_point(-91, 75)

    def test_invalid_longitude_outside_range_rejected(self) -> None:
        for invalid_lon in (-181, 181):
            with self.subTest(longitude=invalid_lon):
                with self.assertRaises(ValueError):
                    example.classify_point(15, invalid_lon)

    def test_invalid_string_inputs_rejected(self) -> None:
        for lat, lon in (("15", 75), (15, "75")):
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValueError):
                    example.classify_point(lat, lon)  # type: ignore[arg-type]

    def test_boolean_inputs_rejected(self) -> None:
        for lat, lon in ((True, 75), (15, False)):
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValueError):
                    example.classify_point(lat, lon)

    def test_coordinate_order_is_latitude_first_longitude_second(self) -> None:
        self.assertEqual(example.classify_point(15, 75), "inside")
        # Swapping (75, 15) places 75 as latitude (outside 10..20) and 15 as longitude.
        self.assertEqual(example.classify_point(75, 15), "outside")


if __name__ == "__main__":
    unittest.main()
