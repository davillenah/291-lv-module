"""How every circuit is installed. The section is never an input: it is the result."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.shared.feeder_inputs import read_feeder


@dataclass(frozen=True)
class Parameters:
    feeders: tuple


def parse(raw):
    reader = ParameterReader(raw, "feeder-sizing")
    items = reader.raw("feeders")
    if not isinstance(items, list) or not items:
        raise ParameterError("feeder-sizing.feeders: expected a non-empty list")
    feeders = tuple(read_feeder(ParameterReader(item, f"feeder-sizing.feeders[{i}]")) for i, item in enumerate(items))
    ids = [f.circuit for f in feeders]
    if len(set(ids)) != len(ids):
        raise ParameterError("feeder-sizing.feeders: a circuit appears twice")
    return Parameters(feeders)
