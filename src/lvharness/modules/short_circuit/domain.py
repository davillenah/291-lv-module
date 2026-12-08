"""Pure short-circuit calculation (IEC 60909, simplified for a radial low-voltage network)."""
import math

SQRT3 = math.sqrt(3.0)


def network_impedance(un_v, c, ik_a, x_r):
    """``(R, X)`` in ohm of the network behind the origin, from its short-circuit current."""
    z = c * un_v / (SQRT3 * ik_a)
    r = z / math.sqrt(1.0 + x_r ** 2)
    return r, x_r * r


def cable_impedance(r_ohm_km, x_ohm_km, length_m, parallel=1):
    k = length_m / 1000.0 / parallel
    return r_ohm_km * k, x_ohm_km * k


def ik_a(un_v, c, r_ohm, x_ohm):
    """Initial symmetrical three-phase current, c x Un / (sqrt(3) x |Z|)."""
    return c * un_v / (SQRT3 * math.hypot(r_ohm, x_ohm))


def motor_contribution_a(power_va, un_v, locked_rotor_ratio, c):
    """Initial contribution of an induction motor, c x (ILR / Ir) x Ir."""
    return c * locked_rotor_ratio * power_va / (SQRT3 * un_v)


def kappa(r_ohm, x_ohm, base, gain, exp_coeff):
    if x_ohm == 0:
        return base
    return base + gain * math.exp(exp_coeff * r_ohm / x_ohm)


def peak_a(ik, k):
    return k * math.sqrt(2.0) * ik


def hot_resistance_ohm_km(r20_ohm_km, alpha, temperature_c):
    return r20_ohm_km * (1.0 + alpha * (temperature_c - 20.0))
