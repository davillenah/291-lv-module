"""The starter of every motor is a decision of the project."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

TOPOLOGIES = ("dol", "dol_ol", "dol_rcd", "star_delta", "softstarter", "vfd")


@dataclass(frozen=True)
class Motor:
    circuit: str
    topology: str


@dataclass(frozen=True)
class Parameters:
    motors: tuple


def parse(raw):
    reader = ParameterReader(raw, "motor-circuits")
    items = reader.raw("motors")
    if not isinstance(items, list) or not items:
        raise ParameterError("motor-circuits.motors: expected a non-empty list")
    motors = []
    for index, item in enumerate(items):
        m = ParameterReader(item, f"motor-circuits.motors[{index}]")
        topology = m.text("topology")
        if topology not in TOPOLOGIES:
            raise ParameterError(f"{m._where('topology')}: use one of {', '.join(TOPOLOGIES)}")
        motors.append(Motor(m.text("circuit"), topology))
    if len({m.circuit for m in motors}) != len(motors):
        raise ParameterError("motor-circuits.motors: a circuit appears twice")
    return Parameters(tuple(motors))
