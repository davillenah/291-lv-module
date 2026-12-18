"""Voltage drop of a circuit. Pure code."""
import math

SQRT3 = math.sqrt(3.0)


def drop_v(ib_a, length_m, r_ohm_km, x_ohm_km, power_factor, phases, parallel=1):
    """Drop between the phases (three-phase) or along the loop (single-phase), in volts.

    dU = k x Ib x L x (R cos(phi) + X sin(phi)) with k = sqrt(3) (three-phase) or 2 (single-phase).
    """
    sin_phi = math.sqrt(1.0 - power_factor ** 2)
    k = SQRT3 if phases == 3 else 2.0
    return k * ib_a * length_m / 1000.0 * (r_ohm_km * power_factor + x_ohm_km * sin_phi) / parallel


def drop_pct(drop, phases, line_voltage_v, phase_voltage_v):
    return 100.0 * drop / (line_voltage_v if phases == 3 else phase_voltage_v)


def limit_pct(kind, section_type, criteria):
    """The limit of a circuit: motor circuits, then lighting and sockets, then sectional lines."""
    if kind == "motor":
        return criteria["vd_motors_pct"]
    if section_type in ("main_line", "sectional"):
        return criteria["vd_sectional_pct"]
    return criteria["vd_lighting_sockets_pct"]


def busbar_drops(incomers, power_factors, system):
    """Drop of the incomer of every board and accumulated from the origin to its busbar, in percent:
    ``{board: (own_pct, accumulated_pct, fed_from)}``. The incomers chain through ``fed_from`` (empty: the origin)."""
    own = {}
    for f in incomers:
        drop = drop_v(f["ib_a"], f["length_m"], f["r_ohm_km"], f["x_ohm_km"], power_factors.get(f["circuit"], 1.0), system["phases"], f["parallel"])
        own[f["circuit"]] = drop_pct(drop, system["phases"], system["nominal_voltage_v"], system["phase_voltage_v"])
    sources = {f["circuit"]: f.get("fed_from", "") for f in incomers}
    result = {}
    for board, pct in own.items():
        total, current, seen = 0.0, board, set()
        while current and current in own and current not in seen:
            seen.add(current)
            total, current = total + own[current], sources.get(current, "")
        result[board] = (pct, total, sources[board])
    return result
