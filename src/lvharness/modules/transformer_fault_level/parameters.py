"""Nameplate data of the transformer and the fault power of the upstream network."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

TOLERANCES = (6, 10)


@dataclass(frozen=True)
class Parameters:
    uk_pct: float
    copper_loss_w: float  # 0: not known, the impedance is taken as reactive
    upstream_sk_mva: float
    tolerance_pct: int


def parse(raw):
    reader = ParameterReader(raw, "transformer-fault-level")
    tolerance = reader.integer("voltage_tolerance_pct")
    if tolerance not in TOLERANCES:
        raise ParameterError(f"transformer-fault-level.voltage_tolerance_pct: use one of {', '.join(map(str, TOLERANCES))}")
    return Parameters(reader.number("uk_pct", minimum=0.1, maximum=30), reader.number("copper_loss_w", minimum=0, default=0),
                      reader.number("upstream_sk_mva", minimum=0.1), tolerance)
