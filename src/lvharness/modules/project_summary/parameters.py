"""The observations are written by the designer: at most three, each one short."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

MAX_OBSERVATIONS = 3
MAX_TEXT = 200


@dataclass(frozen=True)
class Parameters:
    observations: tuple


def parse(raw):
    reader = ParameterReader(raw, "project-summary")
    items = reader.raw("observations", [])
    if not isinstance(items, list) or len(items) > MAX_OBSERVATIONS:
        raise ParameterError(f"project-summary.observations: a list of at most {MAX_OBSERVATIONS} texts")
    for item in items:
        if not isinstance(item, str) or not item.strip() or len(item) > MAX_TEXT or "@@" in item:
            raise ParameterError(f"project-summary.observations: each one is a text of 1 to {MAX_TEXT} characters")
    return Parameters(tuple(i.strip() for i in items))
