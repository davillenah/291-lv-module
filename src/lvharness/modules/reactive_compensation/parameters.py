"""The target power factor is optional: the norm data give the starting value."""
from dataclasses import dataclass
from typing import Optional

from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    target_power_factor: Optional[float]


def parse(raw):
    reader = ParameterReader(raw, "reactive-compensation")
    target = reader.number("target_power_factor", minimum=0, maximum=1, default=0)
    return Parameters(target or None)
