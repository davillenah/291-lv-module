"""Pure geometry of raceway occupancy."""
import math

SHAPES = ("conduit", "trunking", "tray")


def circle_area_mm2(diameter_mm):
    return math.pi * diameter_mm ** 2 / 4.0


def free_area_mm2(shape, internal_diameter_mm, width_mm, height_mm):
    """Cross-section of the raceway: round for a conduit, rectangular for trunking and trays."""
    return circle_area_mm2(internal_diameter_mm) if shape == "conduit" else width_mm * height_mm


def cables_area_mm2(cables):
    """``cables``: ``(outer_diameter_mm, count)``."""
    return sum(circle_area_mm2(d) * n for d, n in cables)


def fill_pct(cables, area_mm2):
    return 100.0 * cables_area_mm2(cables) / area_mm2
