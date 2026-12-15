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


WALLS = ("south", "east", "north", "west")  # walking order from the corner (0, 0), x along the length


def wall_point(length_m, width_m, s):
    """(wall, offset along it, its length) of the point ``s`` metres along the perimeter."""
    for wall, size in zip(WALLS, (length_m, width_m, length_m, width_m)):
        if s < size or wall == "west":
            return wall, s, size
        s -= size


def clear_of_corners(offset, wall_m, clearance_m):
    """The offset kept ``clearance_m`` away from both corners (the middle of a wall too short for that)."""
    if wall_m <= 2 * clearance_m:
        return wall_m / 2
    return min(max(offset, clearance_m), wall_m - clearance_m)


def clear_of_openings(offset, wall_m, corner_m, openings, clearance_m):
    """The offset moved out of every opening of the wall, by its own clearance, to the nearest free point that
    also keeps clear of the corners. ``openings`` are (start, end) along the wall. None: the wall has no free point."""
    blocked = [(start - clearance_m, end + clearance_m) for start, end in openings]
    low, high = (wall_m / 2, wall_m / 2) if wall_m <= 2 * corner_m else (corner_m, wall_m - corner_m)

    def free(point):
        return low - 1e-9 <= point <= high + 1e-9 and not any(a < point < b for a, b in blocked)

    if free(offset):
        return offset
    candidates = [p for a, b in blocked for p in (a, b)] + [low, high]
    found = sorted((abs(p - offset), p) for p in candidates if free(p))
    return found[0][1] if found else None


def on_wall(wall, length_m, width_m, offset):
    """Plan coordinates of a point ``offset`` along a wall walked in the order south, east, north, west."""
    return {"south": (offset, 0.0), "east": (length_m, offset), "north": (length_m - offset, width_m),
            "west": (0.0, width_m - offset)}[wall]


def positions(length_m, width_m, count, height_m, corner_m, openings=(), opening_m=0.0, prefix="T"):
    """``count`` outlets spread evenly along the walls: each one at the middle of an equal share of the perimeter,
    then moved out of the corners and of the openings of its wall. ``openings`` are (wall, offset, width)."""
    perimeter = 2 * (length_m + width_m)
    spans = {wall: [(o, o + w) for name, o, w in openings if name == wall] for wall in WALLS}
    found = []
    for i in range(count):
        wall, offset, wall_m = wall_point(length_m, width_m, (i + 0.5) * perimeter / count)
        cleared = clear_of_corners(offset, wall_m, corner_m)
        placed = clear_of_openings(cleared, wall_m, corner_m, spans[wall], opening_m)
        x, y = on_wall(wall, length_m, width_m, cleared if placed is None else placed)
        found.append(dict(tag=f"{prefix}{i + 1}", x_m=round(x, 4), y_m=round(y, 4), z_m=height_m, wall=wall,
                          offset_m=round(cleared if placed is None else placed, 4), free=placed is not None))
    return found
