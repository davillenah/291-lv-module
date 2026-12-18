"""What the documents of every board need besides the calculation: the project, its standards and, per board, the
busbar system, how the incomer is built, the references and the observations. All of it is written by the designer."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

MAX_TEXT = 300


@dataclass(frozen=True)
class Board:
    id: str
    busbar: str
    incomer_cores: int  # 1: single-core cables; more: cores of one multicore cable, the PE counted when it is inside
    single_line: str
    additional: str
    observations: tuple
    calculation_code: str = ""  # document code of the calculation report; empty: the file name
    summary_code: str = ""  # document code of the summary; empty: the file name


@dataclass(frozen=True)
class Parameters:
    project: str
    standards: tuple
    cable_rated_voltage: str
    boards: tuple
    revision: str = ""  # revision and state of the issue, as the client writes it
    issue_date: str = ""


def _texts(reader, key, minimum=0):
    items = reader.raw(key, [])
    if not isinstance(items, list) or len(items) < minimum:
        raise ParameterError(f"{reader._where(key)}: a list of at least {minimum} texts")
    for item in items:
        if not isinstance(item, str) or not item.strip() or len(item) > MAX_TEXT or "@@" in item:
            raise ParameterError(f"{reader._where(key)}: each one is a text of 1 to {MAX_TEXT} characters")
    return tuple(i.strip() for i in items)


def _board(reader):
    return Board(reader.text("id"), reader.text("busbar"), reader.integer("incomer_cores", minimum=1, maximum=7),
                 reader.text("single_line", ""), reader.text("additional", ""), _texts(reader, "observations"),
                 reader.text("calculation_code", ""), reader.text("summary_code", ""))


def parse(raw):
    reader = ParameterReader(raw, "board-documents")
    items = reader.raw("boards")
    if not isinstance(items, list) or not items:
        raise ParameterError("board-documents.boards: expected a non-empty list")
    boards = tuple(_board(ParameterReader(item, f"board-documents.boards[{i}]")) for i, item in enumerate(items))
    if len({b.id for b in boards}) != len(boards):
        raise ParameterError("board-documents.boards: a board appears twice")
    return Parameters(reader.text("project"), _texts(reader, "standards", 1), reader.text("cable_rated_voltage"), boards,
                      reader.text("revision", ""), reader.text("issue_date", ""))
