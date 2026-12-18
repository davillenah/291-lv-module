"""Reading of how a circuit is installed, shared by the modules that size cables. The section is never an input: it is the result."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.shared.conductors import FILLED, PARALLEL_LAYOUTS

SECTION_TYPES = ("main_line", "sectional", "final_lighting", "socket_outlets", "lighting_with_sockets", "special_use",
                 "specific_use", "specific_use_elv", "return_effect")
MAX_SEGMENTS = 20
SEGMENT_KINDS = ("tray_perforated", "tray_ladder", "tray_solid", "conduit_air", "chamber", "buried_direct", "buried_duct", "road_crossing")  # the method of each comes from the norm
PROTECTION_TYPES = ("mcb", "mccb", "fusible_gg")
MATERIALS = ("copper", "aluminium")
INSULATIONS = ("XLPE", "PVC")
CLASSES = (2, 5)


@dataclass(frozen=True)
class Segment:
    kind: str
    length_m: float
    circuits: int
    ambient_c: object  # None: the ambient temperature of the design basis
    soil_c: object
    rho_kmw: object


@dataclass(frozen=True)
class Feeder:
    circuit: str
    section_type: str
    length_m: float
    method: str
    grouped_circuits: int
    parallel: int
    conductor_class: int
    neutral: bool
    protection_in_a: float  # 0: the protection is not known yet
    protection_type: str
    spacing: str
    d2_column: str
    third_harmonic_pct: float = 0.0
    route: tuple = ()
    parallel_layout: str = ""  # only with cables in parallel: how they are laid (771.12.3.13.1)
    sun_exposed: bool = False
    pe_separate: bool = False  # the protective conductor runs as a separate single-core cable (CHG-045)
    spacing_diameters: float = 0.0
    material: str = ""  # conductor material of this feeder alone; empty: its group or the project one (CHG-038)
    insulation: str = ""  # clear spacing between the cables in air, in cable diameters (CHG-043); 0: touching


def _choice(reader, key, options, default=None):
    value = reader.text(key) if default is None else reader.text(key, default)
    if value not in options:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(map(str, options))}")
    return value


def _optional(reader, key, low, high):
    value = reader.raw(key, None)
    return None if value is None else reader.number(key, minimum=low, maximum=high)


def _segment(reader):
    kind = _choice(reader, "kind", SEGMENT_KINDS)
    return Segment(kind, reader.number("length_m", minimum=0.1, maximum=5000), reader.integer("circuits", minimum=1, maximum=20, default=1),
                   _optional(reader, "ambient_c", 0, 80), _optional(reader, "soil_c", 0, 60), _optional(reader, "rho_kmw", 0.3, 5))


def _route(reader):
    items = reader.raw("route", [])
    if not isinstance(items, list) or len(items) > MAX_SEGMENTS:
        raise ParameterError(f"{reader._where('route')}: a list of at most {MAX_SEGMENTS} segments")
    return tuple(_segment(ParameterReader(item, f"{reader._where('route')}[{i}]")) for i, item in enumerate(items))


def read_feeder(reader):
    neutral = reader.raw("neutral")
    if not isinstance(neutral, bool):
        raise ParameterError(f"{reader._where('neutral')}: use true or false")
    route = _route(reader)
    method = reader.text("method", "") if route else _choice(reader, "method", FILLED)
    protection = reader.number("protection_in_a", minimum=0, default=0)
    kind = reader.text("protection_type", "")
    if protection and kind not in PROTECTION_TYPES:
        raise ParameterError(f"{reader._where('protection_type')}: use one of {', '.join(PROTECTION_TYPES)}")
    conductor_class = reader.integer("conductor_class")
    if conductor_class not in CLASSES:
        raise ParameterError(f"{reader._where('conductor_class')}: use one of {', '.join(map(str, CLASSES))}")
    parallel = reader.integer("parallel", minimum=1)
    layout = _choice(reader, "parallel_layout", PARALLEL_LAYOUTS) if parallel > 1 else ""
    sun, pe_separate = (reader.raw(k, False) for k in ("sun_exposed", "pe_separate"))
    for key, value in (("sun_exposed", sun), ("pe_separate", pe_separate)):
        if not isinstance(value, bool):
            raise ParameterError(f"{reader._where(key)}: use true or false")
    return Feeder(reader.text("circuit"), _choice(reader, "section_type", SECTION_TYPES), 0.0 if route else reader.number("length_m", minimum=0.1), method,
                  reader.integer("grouped_circuits", minimum=1), parallel, conductor_class, neutral,
                  protection, kind, reader.text("spacing", ""), reader.text("d2_column", ""),
                  reader.number("third_harmonic_pct", minimum=0, maximum=100, default=0), route, layout, sun, pe_separate,
                  reader.number("spacing_diameters", minimum=0, maximum=100, default=0),
                  _choice(reader, "material", ("", *MATERIALS), ""), _choice(reader, "insulation", ("", *INSULATIONS), ""))
