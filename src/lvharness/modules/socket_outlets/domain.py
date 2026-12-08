"""Pure count of outlets by use."""
import math


def effective_rule(rule, narrow, area_m2):
    """The rule that applies: a narrow corridor only when the project says so, and a small room by its area."""
    if narrow and rule["narrow_per_m"] is not None:
        rule = {**rule, "basis": "perimeter", "per_unit": rule["narrow_per_m"]}
    if rule["small_room_below_m2"] is not None and area_m2 < rule["small_room_below_m2"]:
        rule = {**rule, "minimum": rule["small_room_minimum"]}
    return rule


def required_outlets(rule, length_m, width_m):
    """Outlets the use asks for the area, the perimeter or the length of the room, never fewer than the minimum."""
    basis, unit = rule["basis"], rule["per_unit"]
    if basis == "area":
        wanted = math.ceil(length_m * width_m / unit)
    elif basis == "perimeter":
        wanted = math.ceil(2 * (length_m + width_m) / unit)
    elif basis == "length":
        wanted = math.ceil(max(length_m, width_m) / unit)
    else:
        wanted = 0
    return max(wanted, rule["minimum"])


def height_complies(height_m, minimum, maximum):
    return height_m >= minimum and (maximum is None or height_m <= maximum)
