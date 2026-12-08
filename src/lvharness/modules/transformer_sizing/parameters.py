"""Transformer sizing parameters. The growth is a project decision: it has no default."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    growth_pct: float
    series_kva: tuple  # empty: the standard series of the norm data


def parse(raw):
    reader = ParameterReader(raw, "transformer-sizing")
    series = tuple(raw.get("series_kva", ()))
    if series and (not all(isinstance(x, (int, float)) and not isinstance(x, bool) and x > 0 for x in series)):
        raise ParameterError("transformer-sizing.series_kva: use positive numbers")
    return Parameters(reader.number("growth_pct", minimum=0), series)
