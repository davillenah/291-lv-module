"""Rooms and the mounting height are facts of the project; the number of outlets is the result."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

SECTIONS = ("771", "770")


@dataclass(frozen=True)
class Room:
    id: str
    name: str
    use: str
    length_m: float
    width_m: float
    narrow: bool
    wet: object  # None: what the use says
    count: int  # 0: the number the use asks for
    special_use: bool


@dataclass(frozen=True)
class Parameters:
    section: str
    mounting_height_m: float
    rooms: tuple


def _flag(reader, key, default=False):
    value = reader.raw(key, default)
    if not isinstance(value, bool):
        raise ParameterError(f"{reader._where(key)}: use true or false")
    return value


def _room(reader):
    wet = reader.raw("wet", None)
    if wet is not None and not isinstance(wet, bool):
        raise ParameterError(f"{reader._where('wet')}: use true or false")
    return Room(reader.text("id"), reader.text("name", ""), reader.text("use"), reader.number("length_m", minimum=0.1), reader.number("width_m", minimum=0.1),
                _flag(reader, "narrow"), wet, reader.integer("count", minimum=0, default=0), _flag(reader, "special_use"))


def parse(raw):
    reader = ParameterReader(raw, "socket-outlets")
    section = reader.text("norm_section")
    if section not in SECTIONS:
        raise ParameterError(f"socket-outlets.norm_section: use one of {', '.join(SECTIONS)}")
    items = reader.raw("rooms")
    if not isinstance(items, list) or not items:
        raise ParameterError("socket-outlets.rooms: expected a non-empty list")
    rooms = tuple(_room(ParameterReader(item, f"socket-outlets.rooms[{i}]")) for i, item in enumerate(items))
    if len({r.id for r in rooms}) != len(rooms):
        raise ParameterError("socket-outlets.rooms: a room appears twice")
    return Parameters(section, reader.number("mounting_height_m", minimum=0), rooms)
