"""Unit conversion helpers for woodworking / 3D printing (1/16\" precision)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Optional

MM_PER_INCH = 25.4

# Sixteenths of an inch, empty string = 0
FRACTIONS_16: dict[str, float] = {
    "": 0.0,
    "1/16": 1 / 16,
    "1/8": 2 / 16,
    "3/16": 3 / 16,
    "1/4": 4 / 16,
    "5/16": 5 / 16,
    "3/8": 6 / 16,
    "7/16": 7 / 16,
    "1/2": 8 / 16,
    "9/16": 9 / 16,
    "5/8": 10 / 16,
    "11/16": 11 / 16,
    "3/4": 12 / 16,
    "13/16": 13 / 16,
    "7/8": 14 / 16,
    "15/16": 15 / 16,
}

FRACTION_CHOICES: list[str] = list(FRACTIONS_16.keys())


@dataclass(frozen=True)
class Imperial:
    feet: int
    inches: int
    fraction: str  # key in FRACTIONS_16, e.g. "3/8" or ""

    def total_inches(self) -> float:
        return self.feet * 12 + self.inches + FRACTIONS_16.get(self.fraction, 0.0)

    def format(self) -> str:
        parts: list[str] = []
        if self.feet:
            parts.append(f"{self.feet}'")
        inch_bit = f"{self.inches}"
        if self.fraction:
            inch_bit = f"{self.inches} {self.fraction}" if self.inches else self.fraction
        if self.inches or self.fraction or not parts:
            parts.append(f'{inch_bit}"')
        return " ".join(parts)


def mm_to_inches(mm: float) -> float:
    return mm / MM_PER_INCH


def inches_to_mm(inches: float) -> float:
    return inches * MM_PER_INCH


def nearest_sixteenth(decimal_inch: float) -> tuple[int, str]:
    """
    Split a non-negative inch remainder into whole inches + nearest 1/16 fraction label.
    Rounds to nearest sixteenth; carries over when fraction rounds to 1.
    """
    if decimal_inch < 0:
        raise ValueError("decimal_inch must be >= 0")

    whole = int(decimal_inch)
    frac_part = decimal_inch - whole
    sixteenths = int(round(frac_part * 16))

    if sixteenths == 16:
        whole += 1
        sixteenths = 0
    if sixteenths == 0:
        return whole, ""

    frac = Fraction(sixteenths, 16)
    return whole, f"{frac.numerator}/{frac.denominator}"


def mm_to_imperial(mm: float) -> Imperial:
    total_in = mm_to_inches(mm)
    if total_in < 0:
        total_in = 0.0
    feet = int(total_in // 12)
    rem = total_in - feet * 12
    inches, fraction = nearest_sixteenth(rem)
    if inches >= 12:
        feet += inches // 12
        inches = inches % 12
    return Imperial(feet=feet, inches=inches, fraction=fraction)


def imperial_to_mm(feet: float = 0, inches: float = 0, fraction: str = "") -> float:
    frac = FRACTIONS_16.get(fraction, 0.0)
    total_in = feet * 12 + inches + frac
    return inches_to_mm(total_in)


def format_mm(mm: float, decimals: int = 3) -> str:
    if abs(mm - round(mm)) < 1e-9:
        return str(int(round(mm)))
    return f"{mm:.{decimals}f}".rstrip("0").rstrip(".")


def parse_float(text: str) -> Optional[float]:
    text = (text or "").strip().replace(",", ".")
    if text in ("", "+", "-", ".", "-."):
        return None
    try:
        return float(text)
    except ValueError:
        return None
