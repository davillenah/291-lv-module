"""The allowance for cutting and routing is a decision of the project."""
from dataclasses import dataclass

from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    allowance_pct: float


def parse(raw):
    return Parameters(ParameterReader(raw, "cable-list").number("length_allowance_pct", minimum=0, maximum=50))
