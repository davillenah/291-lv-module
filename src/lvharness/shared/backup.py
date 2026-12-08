"""Standby generator, UPS and motor starting. Pure code over the values of the norm tables."""
import math

SQRT3 = math.sqrt(3.0)


def first_at_least(series, value):
    """The smallest value of the series that is at least ``value`` (the largest if none is)."""
    ordered = sorted(series)
    return next((x for x in ordered if x >= value - 1e-9), ordered[-1])


def generator(loads, multiples, max_load, starting_multiple, series, voltage_v):
    """Generator for essential loads. ``loads``: ``(tag, kva, topology)``.

    Running: sum of the loads over the maximum continuous load. Starting: the worst motor start over the transient multiple.
    """
    running = sum(kva for _, kva, _ in loads)
    if running <= 0:
        return dict(running_kva=0.0, starting_kva=0.0, motor="", generator_kva=0.0, current_a=0.0)
    peak, motor = running, ""
    for tag, kva, topology in loads:
        k = multiples.get(topology, 1.0)
        if k > 1.0 and running - kva + k * kva > peak + 1e-9:
            peak, motor = running - kva + k * kva, tag
    chosen = first_at_least(series, max(running / max_load, peak / starting_multiple))
    return dict(running_kva=running, starting_kva=peak, motor=motor, generator_kva=chosen, current_a=chosen * 1000.0 / (SQRT3 * voltage_v))


def ups(kva, kw, autonomy_min, reserve, efficiency, depth_of_discharge, series):
    if kva <= 0:
        return dict(ups_kva=0.0, battery_kwh=0.0)
    return dict(ups_kva=first_at_least(series, kva * (1.0 + reserve)),
                battery_kwh=kw * (autonomy_min / 60.0) / (efficiency * depth_of_discharge))


def transfer_current_a(current_a, margin):
    return current_a * margin


def motor_protection(rated_a, service_factor, ranges, trip_class, magnetic_times, starting_a):
    """Thermal relay setting, the commercial range that holds it, trip class and the minimum magnetic setting."""
    setting = rated_a * service_factor
    found = next((tuple(r) for r in ranges if r[0] <= setting <= r[1]), None)
    return dict(thermal_setting_a=setting, relay_range_a=found, trip_class=trip_class, magnetic_min_a=magnetic_times * starting_a)


def starting_drop_pct(starting_a, length_m, section_mm2, gdc, voltage_v):
    """dU = GDC x I x L / S, in percent of the nominal voltage, with the GDC of the starting power factor."""
    return 100.0 * gdc * starting_a * length_m / section_mm2 / voltage_v


def reactive_to_compensate_kvar(p_kw, q_kvar, target_pf):
    """Reactive power to remove so the board reaches the target power factor (0 if it already does)."""
    if p_kw <= 0 or p_kw / math.hypot(p_kw, q_kvar) >= target_pf:
        return 0.0
    return q_kvar - p_kw * math.tan(math.acos(target_pf))


def capacitor_bank(q_kvar, steps, minimum_steps, current_factor, voltage_v):
    """Largest commercial step that still gives at least ``minimum_steps`` steps, and the bank built with it."""
    if q_kvar <= 0:
        return dict(step_kvar=0.0, steps=0, installed_kvar=0.0, current_a=0.0, design_current_a=0.0)
    ordered = sorted(steps)
    step = max([s for s in ordered if s <= q_kvar / minimum_steps], default=ordered[0])
    count = math.ceil(q_kvar / step - 1e-9)
    installed = count * step
    current = installed * 1000.0 / (SQRT3 * voltage_v)
    return dict(step_kvar=step, steps=count, installed_kvar=installed, current_a=current, design_current_a=current_factor * current)


def circuits_factor(count, table):
    """K of the board by number of circuits. ``table``: ``(minimum circuits, K)``; the one-circuit board has K = 1."""
    return next((k for n, k in sorted(table, reverse=True) if count >= n), 1.0)


def per_pole_w(rated_a, table):
    """Dissipated power per pole of a device. ``table``: ``(maximum In, W per pole)``; ``None`` above the table."""
    return next((w for limit, w in sorted(table) if rated_a <= limit), None)


def board_dissipation_w(main_pole_w, main_poles, outputs, ke, k, wiring_increase, auxiliary_w):
    """P_tot = P_dp + wiring increase x P_dp + P_au, with P_dp = Ke^2 x P_main + K^2 x sum(P_outputs).

    ``outputs``: ``(W per pole, poles)`` of every output device.
    """
    p_dp = ke ** 2 * main_pole_w * main_poles + k ** 2 * sum(w * n for w, n in outputs)
    return p_dp, p_dp * (1.0 + wiring_increase) + auxiliary_w


def degree_by_area(rows, premises, area_m2):
    """Electrification degree and reference demand for the premises type. ``rows``: ``(premises, area limit or None, degree, kva or None)``."""
    candidates = [r for r in rows if r[0] == premises]
    for _, limit, degree, kva in candidates:
        if limit is not None and area_m2 <= limit:
            return degree, kva
    _, _, degree, kva = next(r for r in candidates if r[1] is None)
    return degree, kva


def count_coefficient(count, table):
    """Coefficient by number of circuits. ``table``: ``(minimum circuits, coefficient)``; one circuit has no simultaneity."""
    return next((c for n, c in sorted(table, reverse=True) if count >= n), 1.0)


def transformer_impedance_ohm(rating_va, voltage_v, uk_pct, copper_loss_w):
    """``(R, X)`` of a transformer referred to its secondary. Without copper losses the whole impedance is reactive."""
    z = uk_pct / 100.0 * voltage_v ** 2 / rating_va
    if not copper_loss_w:
        return 0.0, z
    r = copper_loss_w * voltage_v ** 2 / rating_va ** 2
    if r >= z:
        raise ValueError("the copper losses give a resistance not below the short-circuit impedance")
    return r, math.sqrt(z * z - r * r)


def transformer_correction_factor(x_pu, c, k, x_coeff):
    """K_T = k x c / (1 + x_coeff x x_T): corrects the impedance of a network transformer."""
    return k * c / (1.0 + x_coeff * x_pu)


def kappa_exact(r_ohm, x_ohm, steps=20000):
    """kappa from the exact expression, the maximum over the first cycle of sin(wt - g) + exp(-(R/X) wt) sin(g)."""
    gamma = math.atan2(x_ohm, r_ohm)
    ratio = r_ohm / x_ohm
    return max(math.sin(w - gamma) + math.exp(-ratio * w) * math.sin(gamma)
               for w in (2.0 * math.pi * k / steps for k in range(1, steps + 1)))


def heat_factor_m(kappa, frequency_hz, duration_s):
    """Factor m of the heat of the d.c. component (1 < kappa < 2)."""
    a = 2.0 * frequency_hz * duration_s * math.log(kappa - 1.0)
    return (math.exp(2.0 * a) - 1.0) / a


def thermal_equivalent_a(ik_a, m, n=1.0):
    """Thermally equivalent short-circuit current, Ik'' x sqrt(m + n); n = 1 far from generators (no decay of the a.c. component)."""
    return ik_a * math.sqrt(m + n)


MU0 = 4.0e-7 * math.pi  # permeability of vacuum: a physical constant


def induction_t(current_a, distance_m):
    """Magnetic induction of a straight conductor, B = mu0 x I / (2 pi R)."""
    return MU0 * current_a / (2.0 * math.pi * distance_m)


def zone_2_radius_m(base_radius_m, partition_width_m):
    return max(0.0, base_radius_m - partition_width_m)


def multi_socket_checks(sockets, circuit_a, outlet_max_a, max_sockets, min_current_a, outlet_fraction):
    """Multiple-outlet circuit of a charging point: number of sockets, half of the outlets at full current, and a minimum current."""
    return dict(sockets_ok=sockets <= max_sockets, half_outlets_ok=circuit_a >= outlet_fraction * sockets * outlet_max_a,
                minimum_current_ok=circuit_a >= min_current_a)


def generator_correction_factor(un_v, rated_v, c_max, x_d2_pu, sin_phi):
    """K_G = Un / U_rG x c_max / (1 + x''d x sin(phi_rG)) of AEA IT 90909-1."""
    return un_v / rated_v * c_max / (1.0 + x_d2_pu * sin_phi)


def generator_initial_current_a(un_v, c, rated_kva, rated_v, x_d2_pu, r_pu, k_g):
    """I''kG = c x Un / (sqrt(3) x |Z_G| x K_G), with Z_G = R_G + j x''d in ohm on the generator base."""
    z_base = rated_v ** 2 / (rated_kva * 1000.0)
    return c * un_v / (SQRT3 * math.hypot(r_pu * z_base, x_d2_pu * z_base) * k_g)


def generator_sustained_current_a(rated_kva, rated_v, x_d_pu):
    """Steady-state short-circuit current of an unregulated machine, I_rG / x_d (the lambda curves are not reproduced)."""
    return rated_kva * 1000.0 / (SQRT3 * rated_v) / x_d_pu
