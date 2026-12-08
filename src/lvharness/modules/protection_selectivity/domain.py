"""Pure checks of a protective device."""


def conventional_current_a(in_a, k2):
    """I2 = k2 x In, the current that makes the device operate within the conventional time."""
    return k2 * in_a


def overload(ib, in_a, iz, k2, max_i2_over_iz):
    """Ib <= In <= Iz and I2 <= 1.45 x Iz."""
    return {"ib_le_in": ib <= in_a, "in_le_iz": in_a <= iz, "i2_le_limit": k2 * in_a <= max_i2_over_iz * iz}


def breaking_ok(icu_ka, ik_max_a):
    return icu_ka * 1000.0 >= ik_max_a


def magnetic_trip_ok(ik_min_end_a, in_a, multiple_max):
    """The minimum fault current at the end of the circuit makes the instantaneous trip operate."""
    return ik_min_end_a >= multiple_max * in_a


def thermal_ok(section_mm2, k, i2t_a2s):
    """k^2 x S^2 >= I^2 x t, with the let-through energy of the device."""
    return (k * section_mm2) ** 2 >= i2t_a2s


def selectivity(in_up, in_down, curve_up_no_trip, ratio_min, ik_max_a):
    """Discrimination between a device and the one upstream.

    The thermal part needs ``In_up / In_down >= ratio_min``. The magnetic part holds up to the current that the upstream
    device must not trip below; it is total when that current reaches the maximum fault current.
    """
    limit = curve_up_no_trip * in_up
    return {"ratio": in_up / in_down, "thermal_ok": in_up / in_down >= ratio_min, "limit_a": limit, "total": limit >= ik_max_a}
