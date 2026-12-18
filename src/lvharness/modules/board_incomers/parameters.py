"""How the incomer of each board is installed: the same facts as any feeder, with the board in place of the circuit."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.shared.feeder_inputs import read_feeder


@dataclass(frozen=True)
class Parameters:
    incomers: tuple
    shares: tuple  # incomers that feed each board together: each carries this fraction of the board current
    fed_from: tuple = ()  # board each incomer leaves from; empty: the origin of the installation (CHG-034)


def parse(raw):
    reader = ParameterReader(raw, "board-incomers")
    items = reader.raw("incomers")
    if not isinstance(items, list) or not items:
        raise ParameterError("board-incomers.incomers: expected a non-empty list")
    incomers = tuple(read_feeder(ParameterReader(item, f"board-incomers.incomers[{i}]")) for i, item in enumerate(items))
    if len({f.circuit for f in incomers}) != len(incomers):
        raise ParameterError("board-incomers.incomers: a board appears twice")
    shares = tuple(int(ParameterReader(item, f"board-incomers.incomers[{i}]").number("fed_together", minimum=1, maximum=10, default=1)) for i, item in enumerate(items))
    fed_from = tuple(ParameterReader(item, f"board-incomers.incomers[{i}]").text("fed_from", "") for i, item in enumerate(items))
    boards = {f.circuit for f in incomers}
    for f, source in zip(incomers, fed_from):
        if source and source not in boards:
            raise ParameterError(f"board-incomers: board {f.circuit} is fed from {source}, which has no incomer")
    parents = dict(zip((f.circuit for f in incomers), fed_from))
    for board in parents:
        seen, current = set(), board
        while current:
            if current in seen:
                raise ParameterError(f"board-incomers: the boards fed from one another form a loop at {board}")
            seen.add(current)
            current = parents[current]
    return Parameters(incomers, shares, fed_from)
