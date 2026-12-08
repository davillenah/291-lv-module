"""Loads declared by the project, board by board."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.modules.load_schedule.domain import LETTERS

KINDS = ("lighting", "sockets", "power", "motor", "hvac", "other")
PHASES = (1, 3)


@dataclass(frozen=True)
class Circuit:
    id: str
    description: str
    kind: str
    phases: int
    phase: str
    power_w: float
    power_factor: float
    utilization: float


@dataclass(frozen=True)
class Board:
    id: str
    name: str
    simultaneity: float
    circuits: tuple


@dataclass(frozen=True)
class Parameters:
    main_simultaneity: float
    boards: tuple


def _circuit(reader):
    phases = reader.integer("phases")
    if phases not in PHASES:
        raise ParameterError(f"{reader._path}.phases: use one of {', '.join(map(str, PHASES))}")
    kind = reader.text("kind")
    if kind not in KINDS:
        raise ParameterError(f"{reader._path}.kind: use one of {', '.join(KINDS)}")
    phase = reader.text("phase", "")
    if phase and (phase not in LETTERS or phases == 3):
        raise ParameterError(f"{reader._path}.phase: leave empty or use one of {', '.join(LETTERS)} on a one-phase circuit")
    return Circuit(reader.text("id"), reader.text("description"), kind, phases, phase,
                   reader.number("power_w", minimum=0), reader.number("power_factor", minimum=0.01, maximum=1),
                   reader.number("utilization", minimum=0, maximum=1))


def _board(reader):
    items = reader.raw("circuits")
    if not isinstance(items, list) or not items:
        raise ParameterError(f"{reader._path}.circuits: expected a non-empty list")
    circuits = tuple(_circuit(ParameterReader(item, f"{reader._path}.circuits[{index}]")) for index, item in enumerate(items))
    ids = [c.id for c in circuits]
    if len(set(ids)) != len(ids):
        raise ParameterError(f"{reader._path}.circuits: circuit identifiers must be unique")
    return Board(reader.text("id"), reader.text("name"), reader.number("simultaneity", minimum=0.01, maximum=1), circuits)


def parse(raw):
    reader = ParameterReader(raw, "load-schedule")
    items = reader.raw("boards")
    if not isinstance(items, list) or not items:
        raise ParameterError("load-schedule.boards: expected a non-empty list")
    boards = tuple(_board(ParameterReader(item, f"load-schedule.boards[{index}]")) for index, item in enumerate(items))
    ids = [b.id for b in boards]
    if len(set(ids)) != len(ids):
        raise ParameterError("load-schedule.boards: board identifiers must be unique")
    return Parameters(reader.number("main_simultaneity", minimum=0.01, maximum=1), boards)
