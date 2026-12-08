"""Enclosure data: the manufacturer states what each enclosure can dissipate."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Enclosure:
    board: str
    main_device: str
    admissible_w: float
    auxiliary_w: float


@dataclass(frozen=True)
class Parameters:
    enclosures: tuple


def parse(raw):
    reader = ParameterReader(raw, "board-thermal")
    items = reader.raw("enclosures")
    if not isinstance(items, list) or not items:
        raise ParameterError("board-thermal.enclosures: expected a non-empty list")
    rows = []
    for i, item in enumerate(items):
        e = ParameterReader(item, f"board-thermal.enclosures[{i}]")
        rows.append(Enclosure(e.text("board"), e.text("main_device"), e.number("admissible_w", minimum=1),
                              e.number("auxiliary_w", minimum=0, default=0)))
    if len({r.board for r in rows}) != len(rows):
        raise ParameterError("board-thermal.enclosures: a board appears twice")
    return Parameters(tuple(rows))
