"""The duration of the fault is the time the protection takes to clear it: a decision of the project."""
from dataclasses import dataclass

from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    duration_s: float


def parse(raw):
    return Parameters(ParameterReader(raw, "fault-thermal").number("fault_duration_s", minimum=0.01, maximum=5))
