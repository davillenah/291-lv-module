"""What the specification needs besides the design: the standards the project adopts, the rated voltage of its cables
and, optionally, what the specification already written by the project states, so that it can be checked."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.modules.technical_specification.domain import INSTALLATIONS

MAX_TEXT = 300
MATERIALS = ("copper", "aluminium")
INSULATIONS = ("XLPE", "PVC")


@dataclass(frozen=True)
class Declared:
    """What the written specification states. An empty value is not checked."""
    raceways: tuple
    cable_material: str
    cable_insulation: str


@dataclass(frozen=True)
class Parameters:
    project: str
    standards: tuple
    cable_rated_voltage: str
    declared: Declared  # None: no written specification to check


def _texts(reader, key):
    items = reader.raw(key, [])
    if not isinstance(items, list) or not items:
        raise ParameterError(f"{reader._where(key)}: a list of at least one text")
    for item in items:
        if not isinstance(item, str) or not item.strip() or len(item) > MAX_TEXT or "@@" in item:
            raise ParameterError(f"{reader._where(key)}: each one is a text of 1 to {MAX_TEXT} characters")
    return tuple(i.strip() for i in items)


def _optional_choice(reader, key, options):
    value = reader.text(key, "")
    if value and value not in options:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(options)}")
    return value


def _declared(root):
    if root.raw("declared", None) is None:
        return None
    reader = root.section("declared")
    raceways = reader.raw("raceways", [])
    if not isinstance(raceways, list) or any(r not in INSTALLATIONS for r in raceways) or len(set(raceways)) != len(raceways):
        raise ParameterError(f"{reader._where('raceways')}: a list without repetition of {', '.join(INSTALLATIONS)}")
    return Declared(tuple(raceways), _optional_choice(reader, "cable_material", MATERIALS), _optional_choice(reader, "cable_insulation", INSULATIONS))


def parse(raw):
    root = ParameterReader(raw, "technical-specification")
    return Parameters(root.text("project"), _texts(root, "standards"), root.text("cable_rated_voltage"), _declared(root))
