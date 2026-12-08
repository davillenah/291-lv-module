"""Pure checks of the automatic disconnection of the supply."""
import math

from lvharness.shared.rounding import round_down_2, round_up_2

SCHEMES = {"TN-S": "TN", "TN-C-S": "TN", "TN-C": "TN", "TT": "TT", "IT": "IT"}


def scheme_family(earthing_system):
    return SCHEMES[earthing_system]


def source_impedance_ohm(u0_v, c_max, ik_a):
    return c_max * u0_v / ik_a


def loop_impedance_ohm(source_ohm, r_phase_ohm_km, r_pe_ohm_km, x_ohm_km, length_m):
    """Fault loop phase-PE at the end of a circuit: the source plus the phase and protective conductors."""
    r = (r_phase_ohm_km + r_pe_ohm_km) * length_m / 1000.0
    x = x_ohm_km * length_m / 1000.0
    return math.hypot(source_ohm + r, x)


def zs_max_ohm(c_min, u0_v, ia_a):
    """Largest loop impedance that still makes the device trip: c_min x U0 / Ia."""
    return c_min * u0_v / ia_a


def ra_max_ohm(factor, ul_v, i_dn_a, permanent_max_ohm):
    """Adopted earth resistance for a TT scheme: min(factor x UL / IDn, permanent maximum), rounded down."""
    return round_down_2(min(factor * ul_v / i_dn_a, permanent_max_ohm))


def ra_ok(ra_ohm, ra_max):
    return round_up_2(ra_ohm) <= ra_max


def it_second_fault_ok(ia_a, zs_ohm, limit_v):
    """Second fault on an IT scheme with interconnected exposed parts: 2 x Ia x Zs <= U (or U0 with a distributed neutral)."""
    return 2.0 * ia_a * zs_ohm <= limit_v


def main_bonding_mm2(pe_max_mm2, factor, minimum, maximum):
    return min(max(pe_max_mm2 * factor, minimum), maximum)


def max_time_s(rows, u0_v):
    """Maximum disconnection time of a final circuit: the first row whose voltage is not below U0."""
    return next((t for limit, t, _ in rows if u0_v <= limit), None)
