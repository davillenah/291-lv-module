"""Nameplate data of the generator, from the manufacturer."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

TOLERANCES = (6, 10)


@dataclass(frozen=True)
class Parameters:
    rated_voltage_v: float
    subtransient_reactance_pu: float
    synchronous_reactance_pu: float
    resistance_pu: float
    power_factor: float
    tolerance_pct: int


def parse(raw):
    reader = ParameterReader(raw, "generator-fault-level")
    tolerance = reader.integer("voltage_tolerance_pct")
    if tolerance not in TOLERANCES:
        raise ParameterError(f"generator-fault-level.voltage_tolerance_pct: use one of {', '.join(map(str, TOLERANCES))}")
    x2, x = reader.number("subtransient_reactance_pu", minimum=0.01, maximum=1), reader.number("synchronous_reactance_pu", minimum=0.01, maximum=5)
    if x < x2:
        raise ParameterError("generator-fault-level: the synchronous reactance cannot be below the subtransient one")
    return Parameters(reader.number("rated_voltage_v", minimum=1), x2, x, reader.number("resistance_pu", minimum=0, maximum=1),
                      reader.number("power_factor", minimum=0.1, maximum=1), tolerance)
