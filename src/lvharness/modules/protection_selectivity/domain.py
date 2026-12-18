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


RCD_ORDER = ("AC", "A", "F", "B")  # each type detects what the ones before it do, and more


def residual_ok(sensitivity_ma, rcd_type, rule):
    """A residual-current device meets the rule of its load kind when it is at least as sensitive and of a type that
    detects at least the same currents (CHG-027). An undeclared type does not meet a rule."""
    if not sensitivity_ma:
        return False
    return sensitivity_ma <= rule["sensitivity_ma"] and rcd_type in RCD_ORDER and RCD_ORDER.index(rcd_type) >= RCD_ORDER.index(rule["type"])


def rccb_rating_ok(in_a, below_in_a, upstream_in_a):
    """A residual-current device without overcurrent release is not overloaded: the breakers it feeds add up to no more
    than its rating, or the overcurrent device above it is not larger than it."""
    return sum(below_in_a) <= in_a or (upstream_in_a is not None and upstream_in_a <= in_a)


def rcd_delay_ms(delay, s_type_ms):
    """The time a residual-current device waits before it trips: none when instantaneous, the minimum non-actuating
    time of the standard for type S, or the adjustable delay the project declares."""
    if delay == "":
        return 0.0
    return s_type_ms if delay == "S" else float(delay)


def rcd_discrimination(up_ma, up_delay_ms, down_ma, down_delay_ms, min_ratio):
    """Two residual-current devices in series discriminate when the upper one is at least ``min_ratio`` times less
    sensitive and waits longer than the lower one (CHG-037)."""
    ratio_ok = up_ma >= min_ratio * down_ma
    delay_ok = up_delay_ms > down_delay_ms
    return dict(ratio_ok=ratio_ok, delay_ok=delay_ok, ok=ratio_ok and delay_ok)
