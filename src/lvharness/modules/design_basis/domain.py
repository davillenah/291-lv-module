"""Pure checks of the design basis: they say what is inconsistent, never what to design."""
import math

PHASE_TO_LINE = math.sqrt(3)


def phase_voltage_mismatch(nominal_voltage_v, phase_voltage_v, phases):
    """Relative gap between the declared phase voltage and the one a three-phase line voltage implies."""
    if phases != 3:
        return 0.0
    return abs(nominal_voltage_v / PHASE_TO_LINE - phase_voltage_v) / phase_voltage_v
