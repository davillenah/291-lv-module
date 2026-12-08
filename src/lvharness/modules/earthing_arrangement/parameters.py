"""Earthing data the project declares: the resistance of the earth electrode where the scheme needs it."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    earth_resistance_ohm: float  # 0: not declared (not needed in a TN scheme)
    neutral_distributed: bool


def parse(raw):
    reader = ParameterReader(raw, "earthing-arrangement")
    distributed = reader.raw("neutral_distributed", False)
    if not isinstance(distributed, bool):
        raise ParameterError("earthing-arrangement.neutral_distributed: use true or false")
    return Parameters(reader.number("earth_resistance_ohm", minimum=0, default=0), distributed)
