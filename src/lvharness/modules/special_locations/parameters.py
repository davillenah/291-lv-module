"""Bathrooms and charging points of the project."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Bathroom:
    id: str
    current_a: float
    distance_m: float
    partition_width_m: float


@dataclass(frozen=True)
class ChargingPoint:
    id: str
    sockets: int
    circuit_a: float
    outlet_max_a: float
    residual_ma: float
    dc_detection_ma: float


@dataclass(frozen=True)
class Parameters:
    bathrooms: tuple
    charging_points: tuple


def _items(reader, key, build):
    items = reader.raw(key, [])
    if not isinstance(items, list):
        raise ParameterError(f"{reader._where(key)}: expected a list")
    return tuple(build(ParameterReader(item, f"{reader._where(key)}[{i}]")) for i, item in enumerate(items))


def parse(raw):
    reader = ParameterReader(raw, "special-locations")
    bathrooms = _items(reader, "bathrooms", lambda r: Bathroom(r.text("id"), r.number("current_a", minimum=0), r.number("distance_m", minimum=0.01),
                                                               r.number("partition_width_m", minimum=0, default=0)))
    points = _items(reader, "charging_points", lambda r: ChargingPoint(r.text("id"), r.integer("sockets", minimum=1), r.number("circuit_a", minimum=0),
                                                                       r.number("outlet_max_a", minimum=0), r.number("residual_ma", minimum=0),
                                                                       r.number("dc_detection_ma", minimum=0)))
    if not bathrooms and not points:
        raise ParameterError("special-locations: declare at least one bathroom or charging point")
    return Parameters(bathrooms, points)
