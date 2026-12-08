"""Short-circuit data the supplier or the project declares. The minimum level of the network is declared with its origin."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

TOLERANCES = (6, 10)
MAX_TEXT = 200


@dataclass(frozen=True)
class Motor:
    circuit: str
    power_va: float
    locked_rotor_ratio: float


@dataclass(frozen=True)
class Parameters:
    tolerance_pct: int
    minimum_level_ka: float
    minimum_origin: str
    network_x_r: float  # 0: use the standard ratio of the norm data
    motors: tuple


def _origin(reader, key):
    value = reader.text(key).strip()
    if not value or len(value) > MAX_TEXT or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write the origin of the value in 1 to {MAX_TEXT} characters")
    return value


def parse(raw):
    reader = ParameterReader(raw, "short-circuit")
    tolerance = reader.integer("voltage_tolerance_pct")
    if tolerance not in TOLERANCES:
        raise ParameterError(f"short-circuit.voltage_tolerance_pct: use one of {', '.join(map(str, TOLERANCES))}")
    items = reader.raw("motors", [])
    if not isinstance(items, list):
        raise ParameterError("short-circuit.motors: expected a list")
    motors = []
    for index, item in enumerate(items):
        m = ParameterReader(item, f"short-circuit.motors[{index}]")
        motors.append(Motor(m.text("circuit"), m.number("power_va", minimum=1), m.number("locked_rotor_ratio", minimum=1)))
    return Parameters(tolerance, reader.number("minimum_level_ka", minimum=0.001), _origin(reader, "minimum_origin"),
                      reader.number("network_x_r", minimum=0, default=0), tuple(motors))
