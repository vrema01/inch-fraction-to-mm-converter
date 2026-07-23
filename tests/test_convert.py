"""Unit tests for conversion math."""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running without install
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from measurement_converter.convert import (
    imperial_to_mm,
    mm_to_imperial,
    mm_to_inches,
    nearest_sixteenth,
)


def test_one_inch():
    assert abs(mm_to_inches(25.4) - 1.0) < 1e-9
    imp = mm_to_imperial(25.4)
    assert imp.feet == 0
    assert imp.inches == 1
    assert imp.fraction == ""


def test_half_inch():
    imp = mm_to_imperial(12.7)
    assert imp.inches == 0
    assert imp.fraction == "1/2"


def test_foot():
    imp = mm_to_imperial(304.8)  # 12 in
    assert imp.feet == 1
    assert imp.inches == 0


def test_round_trip_sixteenths():
    for label, part in [
        ("1/16", 1),
        ("1/8", 2),
        ("1/4", 4),
        ("1/2", 8),
        ("3/4", 12),
        ("15/16", 15),
    ]:
        mm = imperial_to_mm(inches=0, fraction=label)
        imp = mm_to_imperial(mm)
        assert imp.fraction == label, (label, imp)
        assert imp.inches == 0


def test_imperial_to_mm_feet():
    mm = imperial_to_mm(feet=1, inches=0, fraction="")
    assert abs(mm - 304.8) < 1e-9


def test_nearest_sixteenth_carry():
    whole, frac = nearest_sixteenth(1.999)
    assert whole == 2
    assert frac == ""


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"  ok  {name}")
    print("All tests passed.")
