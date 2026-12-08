"""The schedule has no inputs of its own: it counts what the other modules sized."""
from dataclasses import dataclass

from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    spare_pct: float


def parse(raw):
    return Parameters(ParameterReader(raw, "equipment-list").number("spare_devices_pct", minimum=0, maximum=100))
