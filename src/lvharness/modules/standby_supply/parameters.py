"""The essential loads and the autonomy are decisions of the project."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

TOPOLOGIES = ("", "dol", "dol_ol", "dol_rcd", "star_delta", "softstarter", "vfd")


@dataclass(frozen=True)
class Essential:
    circuit: str
    topology: str


@dataclass(frozen=True)
class Parameters:
    essential: tuple
    ups_circuits: tuple
    autonomy_min: float


def _essential(reader):
    topology = reader.text("topology", "")
    if topology not in TOPOLOGIES:
        raise ParameterError(f"{reader._where('topology')}: use one of {', '.join(t or 'empty' for t in TOPOLOGIES)}")
    return Essential(reader.text("circuit"), topology)


def parse(raw):
    reader = ParameterReader(raw, "standby-supply")
    items = reader.raw("essential", [])
    ups = reader.raw("ups_circuits", [])
    if not isinstance(items, list) or not isinstance(ups, list):
        raise ParameterError("standby-supply: essential and ups_circuits must be lists")
    essential = tuple(_essential(ParameterReader(i, f"standby-supply.essential[{n}]")) for n, i in enumerate(items))
    if not essential and not ups:
        raise ParameterError("standby-supply: declare at least one essential or UPS circuit")
    return Parameters(essential, tuple(str(u) for u in ups), reader.number("autonomy_min", minimum=0))
