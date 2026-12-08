"""The premises type and area are facts of the project."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

PREMISES = ("dwelling", "office", "premises")


@dataclass(frozen=True)
class Parameters:
    premises: str
    area_m2: float


def parse(raw):
    reader = ParameterReader(raw, "electrification")
    premises = reader.text("premises")
    if premises not in PREMISES:
        raise ParameterError(f"electrification.premises: use one of {', '.join(PREMISES)}")
    return Parameters(premises, reader.number("area_m2", minimum=1))
