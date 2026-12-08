"""Routes of the project: the raceway dimensions and the cables each one carries, by outer diameter."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.modules.raceway_fill.domain import SHAPES

ROLES = ("main_sectional", "final")


@dataclass(frozen=True)
class Cable:
    circuit: str
    outer_diameter_mm: float
    count: int


@dataclass(frozen=True)
class Route:
    id: str
    shape: str
    role: str
    internal_diameter_mm: float
    width_mm: float
    height_mm: float
    cables: tuple


@dataclass(frozen=True)
class Parameters:
    routes: tuple


def _route(reader):
    shape = reader.text("shape")
    if shape not in SHAPES:
        raise ParameterError(f"{reader._where('shape')}: use one of {', '.join(SHAPES)}")
    role = reader.text("role")
    if role not in ROLES:
        raise ParameterError(f"{reader._where('role')}: use one of {', '.join(ROLES)}")
    if shape == "conduit":
        diameter, width, height = reader.number("internal_diameter_mm", minimum=1), 0, 0
    else:
        diameter, width, height = 0, reader.number("width_mm", minimum=1), reader.number("height_mm", minimum=1)
    items = reader.raw("cables")
    if not isinstance(items, list) or not items:
        raise ParameterError(f"{reader._where('cables')}: expected a non-empty list")
    cables = tuple(Cable(c.text("circuit"), c.number("outer_diameter_mm", minimum=1), c.integer("count", minimum=1))
                   for c in (ParameterReader(item, f"{reader._where('cables')}[{i}]") for i, item in enumerate(items)))
    return Route(reader.text("id"), shape, role, diameter, width, height, cables)


def parse(raw):
    reader = ParameterReader(raw, "raceway-fill")
    items = reader.raw("routes")
    if not isinstance(items, list) or not items:
        raise ParameterError("raceway-fill.routes: expected a non-empty list")
    routes = tuple(_route(ParameterReader(item, f"raceway-fill.routes[{i}]")) for i, item in enumerate(items))
    if len({r.id for r in routes}) != len(routes):
        raise ParameterError("raceway-fill.routes: route identifiers must be unique")
    return Parameters(routes)
