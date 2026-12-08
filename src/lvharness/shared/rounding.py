"""Conservative two-decimal rounding of an earth resistance.

A maximum allowed value rounds down, so the rounded limit never exceeds the exact one; a measured or computed value
compared with the limit rounds up, so it is never optimistic. Decimal arithmetic avoids float errors, and the float noise
of a quotient (40.00000000000001) is removed first, at nine decimals.
"""
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal

CENT = Decimal("0.01")
NOISE = Decimal("0.000000001")


def _round(value, mode):
    return float(Decimal(repr(float(value))).quantize(NOISE).quantize(CENT, rounding=mode))


def round_down_2(value):
    return _round(value, ROUND_FLOOR)


def round_up_2(value):
    return _round(value, ROUND_CEILING)
