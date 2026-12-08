"""Pure calculation of circuit currents, board demand and phase balance."""
import math

SQRT3 = math.sqrt(3.0)
LETTERS = ("R", "S", "T")


def circuit_current_a(power_w, phases, voltage_v, power_factor):
    """Design current of a circuit. ``voltage_v`` is the phase voltage (one phase) or the line voltage (three phases)."""
    if phases == 3:
        return power_w / (SQRT3 * voltage_v * power_factor)
    return power_w / (voltage_v * power_factor)


def apparent_kva(power_w, power_factor):
    return power_w / power_factor / 1000.0


def board_demand(loads, simultaneity, line_voltage_v):
    """Demand of a board: ``loads`` is a list of ``(power_w, power_factor, utilization)``.

    Active and reactive power are added, never the apparent powers, because loads of different power factor do not
    add arithmetically.
    """
    installed = sum(p for p, _, _ in loads)
    active = sum(u * p for p, _, u in loads)
    reactive = sum(u * p * math.sqrt(1.0 - pf * pf) / pf for p, pf, u in loads)
    p_dem, q_dem = simultaneity * active, simultaneity * reactive
    s_dem = math.hypot(p_dem, q_dem)
    return {"installed_w": installed, "demand_w": p_dem, "reactive_var": q_dem, "demand_va": s_dem,
            "power_factor": p_dem / s_dem if s_dem else 1.0, "current_a": s_dem / (SQRT3 * line_voltage_v)}


def assign_phases(circuits):
    """Spread the load of a board on the three phases.

    ``circuits``: ``(tag, kva, phases, assigned)``. A three-phase circuit loads a third on each phase; a single-phase
    circuit with an assigned phase keeps it, and the others go biggest first on the least loaded phase.
    Returns ``{tag: [kva_R, kva_S, kva_T]}``.
    """
    split = {tag: [kva / 3.0] * 3 for tag, kva, phases, _ in circuits if phases == 3}
    load = [sum(kva for _, kva, phases, _ in circuits if phases == 3) / 3.0] * 3
    singles = [c for c in circuits if c[2] != 3]

    def place(tag, kva, phase):
        split[tag] = [kva if index == phase else 0.0 for index in range(3)]
        load[phase] += kva

    for tag, kva, _, assigned in (c for c in singles if c[3] in LETTERS):
        place(tag, kva, LETTERS.index(assigned))
    for tag, kva, _, _ in sorted((c for c in singles if c[3] not in LETTERS), key=lambda c: (-c[1], c[0])):
        place(tag, kva, load.index(min(load)))
    return split


def unbalance_pct(phase_loads):
    """(maximum - minimum) / maximum between the phases, in percent."""
    biggest = max(phase_loads)
    return 0.0 if biggest == 0 else 100.0 * (biggest - min(phase_loads)) / biggest


def required_kva(demand_kva, spare_pct):
    return demand_kva * (1.0 + spare_pct / 100.0)
