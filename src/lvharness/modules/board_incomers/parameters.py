"""How the incomer of each board is installed: the same facts as any feeder, with the board in place of the circuit."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.shared.feeder_inputs import read_feeder


@dataclass(frozen=True)
class Parameters:
    incomers: tuple


def parse(raw):
    reader = ParameterReader(raw, "board-incomers")
    items = reader.raw("incomers")
    if not isinstance(items, list) or not items:
        raise ParameterError("board-incomers.incomers: expected a non-empty list")
    incomers = tuple(read_feeder(ParameterReader(item, f"board-incomers.incomers[{i}]")) for i, item in enumerate(items))
    if len({f.circuit for f in incomers}) != len(incomers):
        raise ParameterError("board-incomers.incomers: a board appears twice")
    return Parameters(incomers)
