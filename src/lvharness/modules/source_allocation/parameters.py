"""The sources, their capacity and existing load, and the source of each board are decisions of the project."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

KINDS = ("busway", "board", "transformer", "other")


@dataclass(frozen=True)
class Source:
    id: str
    kind: str
    capacity_a: float
    existing_ib_a: float  # design current of the load already connected
    existing_in_a: float  # rated currents of the protections already connected; 0: not known
    description: str = ""


@dataclass(frozen=True)
class Parameters:
    sources: tuple
    allocation: tuple  # (board, source) pairs


def _source(reader):
    kind = reader.text("kind")
    if kind not in KINDS:
        raise ParameterError(f"{reader._where('kind')}: use one of {', '.join(KINDS)}")
    return Source(reader.text("id"), kind, reader.number("capacity_a", minimum=1), reader.number("existing_ib_a", minimum=0, default=0),
                  reader.number("existing_in_a", minimum=0, default=0), reader.text("description", ""))


def parse(raw):
    reader = ParameterReader(raw, "source-allocation")
    sources = tuple(_source(r) for r in reader.items("sources"))
    ids = [s.id for s in sources]
    if len(set(ids)) != len(ids):
        raise ParameterError("source-allocation.sources: a source appears twice")
    allocation = tuple((r.text("board"), r.text("source")) for r in reader.items("allocation"))
    boards = [b for b, _ in allocation]
    if len(set(boards)) != len(boards):
        raise ParameterError("source-allocation.allocation: a board is allocated twice")
    unknown = sorted({s for _, s in allocation} - set(ids))
    if unknown:
        raise ParameterError(f"source-allocation.allocation: no source {', '.join(unknown)}")
    return Parameters(sources, allocation)
