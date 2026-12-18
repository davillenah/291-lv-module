"""Devices the project installs. Their ratings and let-through energy come from the manufacturer data the project declares."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader

TYPES = ("mcb", "mccb", "fusible_gg", "rccb")  # rccb: residual-current device without overcurrent release (CHG-027)
RCD_TYPES = ("AC", "A", "F", "B")
CURVES = ("B", "C", "D", "MCCB")


@dataclass(frozen=True)
class Device:
    id: str
    circuit: str  # empty for a device that does not protect one circuit (the main device)
    type: str
    curve: str
    in_a: float
    icu_ka: float
    let_through_i2t_a2s: float
    rcd_ma: float  # 0: no residual-current device
    trip_current_a: float  # 0: derived from the curve
    upstream: str
    rcd_type: str = ""  # AC, A, F or B; empty: not declared
    board: str = ""  # the board this device protects as a whole (its main device), for a device with no circuit (CHG-036)
    rcd_delay: object = ""  # "" instantaneous, "S" (selective type) or an adjustable delay in ms (CHG-037)


@dataclass(frozen=True)
class Parameters:
    devices: tuple


def _device(reader):
    kind = reader.text("type")
    if kind not in TYPES:
        raise ParameterError(f"{reader._where('type')}: use one of {', '.join(TYPES)}")
    curve = reader.text("curve", "")
    if kind not in ("fusible_gg", "rccb") and curve not in CURVES:
        raise ParameterError(f"{reader._where('curve')}: use one of {', '.join(CURVES)}")
    trip = reader.number("trip_current_a", minimum=0, default=0)
    if kind == "fusible_gg" and not trip:
        raise ParameterError(f"{reader._where('trip_current_a')}: a fuse needs the current that blows it in the required time")
    return Device(reader.text("id"), reader.text("circuit", ""), kind, curve, reader.number("in_a", minimum=0.1),
                  reader.number("icu_ka", minimum=0.1), reader.number("let_through_i2t_a2s", minimum=0),
                  reader.number("rcd_ma", minimum=0, default=0), trip, reader.text("upstream", ""), _rcd_type(reader, kind), _board(reader),
                  _rcd_delay(reader))


def _rcd_delay(reader):
    """The time delay of a residual-current device: instantaneous (left out), "S", or an adjustable delay in ms."""
    raw = reader.raw("rcd_delay", "")
    if raw in ("", "S"):
        delay = raw
    elif isinstance(raw, (int, float)) and not isinstance(raw, bool) and 0 <= raw <= 10000:
        delay = float(raw)
    else:
        raise ParameterError(f"{reader._where('rcd_delay')}: leave it out (instantaneous), write \"S\" or a delay in ms")
    if delay != "" and not reader.number("rcd_ma", minimum=0, default=0):
        raise ParameterError(f"{reader._where('rcd_delay')}: only a residual-current device has a residual-current delay")
    return delay


def _rcd_type(reader, kind):
    rcd_type = reader.text("rcd_type", "")
    if rcd_type and rcd_type not in RCD_TYPES:
        raise ParameterError(f"{reader._where('rcd_type')}: use one of {', '.join(RCD_TYPES)}")
    if kind == "rccb" and not reader.number("rcd_ma", minimum=0, default=0):
        raise ParameterError(f"{reader._where('rcd_ma')}: a residual-current device needs its sensitivity")
    return rcd_type


def _board(reader):
    board = reader.text("board", "")
    if board and reader.text("circuit", ""):
        raise ParameterError(f"{reader._where('board')}: only a device with no circuit is the main device of a board")
    return board


def parse(raw):
    reader = ParameterReader(raw, "protection-selectivity")
    items = reader.raw("devices")
    if not isinstance(items, list) or not items:
        raise ParameterError("protection-selectivity.devices: expected a non-empty list")
    devices = tuple(_device(ParameterReader(item, f"protection-selectivity.devices[{i}]")) for i, item in enumerate(items))
    ids = [d.id for d in devices]
    if len(set(ids)) != len(ids):
        raise ParameterError("protection-selectivity.devices: device identifiers must be unique")
    missing = [d.upstream for d in devices if d.upstream and d.upstream not in ids]
    if missing:
        raise ParameterError(f"protection-selectivity.devices: unknown upstream device {', '.join(missing)}")
    return Parameters(devices)
