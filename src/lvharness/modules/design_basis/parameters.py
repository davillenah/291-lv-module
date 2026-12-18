"""Design parameters of the design basis. Every value is declared by the project: nothing has a default."""
from dataclasses import dataclass

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.modules.design_basis import domain

EARTHING_SYSTEMS = ("TT", "TN-S", "TN-C-S", "TN-C", "IT")
MATERIALS = ("copper", "aluminium")
INSULATIONS = ("XLPE", "PVC")
PHASES = (1, 3)
LOAD_KINDS = ("lighting", "sockets", "power", "motor", "hvac", "other")  # the kinds of the load schedule
RCD_TYPES = ("AC", "A", "F", "B")  # each one detects what the ones before it do, and more
VOLTAGE_TOLERANCE = 0.02  # a phase and a line voltage that disagree by more than this are a typing error
MAX_TEXT = 200


@dataclass(frozen=True)
class Supply:
    nominal_voltage_v: float
    phase_voltage_v: float
    frequency_hz: float
    phases: int
    earthing_system: str
    short_circuit_ka: float
    short_circuit_origin: str
    short_circuit_assumed: bool = False  # the level is not known yet: the study uses the assumed one and cannot issue (CHG-023)


@dataclass(frozen=True)
class Conditions:
    ambient_temp_c: float
    soil_temp_c: float
    soil_resistivity_km_w: float


@dataclass(frozen=True)
class Criteria:
    vd_sectional_pct: float
    vd_lighting_sockets_pct: float
    vd_motors_pct: float
    conductor_material: str
    insulation: str
    min_section_lighting_mm2: float
    min_section_sockets_mm2: float
    rcd_sensitivity_ma: float
    board_spare_pct: float
    raceway_fill_max_pct: float
    # residual-current device per load kind: {kind: {"sensitivity_ma", "type"}}; a kind left out is not checked (CHG-027)
    rcd_by_kind: dict = None
    cable_by_group: dict = None  # material and insulation of a group of cables: the incomers or a kind of load (CHG-038)
    min_section_any_mm2: float = 0.0  # least section of every circuit the project sets (CHG-044); 0: none


@dataclass(frozen=True)
class Parameters:
    identity: dict
    supply: Supply
    conditions: Conditions
    criteria: Criteria


def _choice(reader, key, options):
    value = reader.text(key)
    if value not in options:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(options)}")
    return value


def _origin(reader, key):
    value = reader.text(key).strip()
    if not value or len(value) > MAX_TEXT or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write the origin of the value in 1 to {MAX_TEXT} characters")
    return value


def _level(shortcut):
    """``(level, assumed)``: the declared level, or, while the supplier has not given it (``level_ka: null``), the
    ``assumed_level_ka`` the designer adopts so that the study can go on."""
    if shortcut.raw("level_ka", None) is not None:
        return shortcut.number("level_ka", minimum=0.001), False
    if shortcut.raw("assumed_level_ka", None) is None:
        raise ParameterError(f"{shortcut._where('level_ka')}: unknown level: give assumed_level_ka until the supplier declares it")
    return shortcut.number("assumed_level_ka", minimum=0.001), True


def supply(root):
    reader = root.section("supply")
    shortcut = reader.section("short_circuit")
    phases = reader.integer("phases")
    if phases not in PHASES:
        raise ParameterError(f"design-basis.supply.phases: use one of {', '.join(map(str, PHASES))}")
    level, assumed = _level(shortcut)
    found = Supply(reader.number("nominal_voltage_v", minimum=1), reader.number("phase_voltage_v", minimum=1),
                   reader.number("frequency_hz", minimum=1), phases, _choice(reader, "earthing_system", EARTHING_SYSTEMS),
                   level, _origin(shortcut, "origin"), assumed)
    if domain.phase_voltage_mismatch(found.nominal_voltage_v, found.phase_voltage_v, phases) > VOLTAGE_TOLERANCE:
        raise ParameterError("design-basis.supply: the phase voltage does not agree with the three-phase line voltage")
    return found


def conditions(root):
    reader = root.section("conditions")
    return Conditions(reader.number("ambient_temp_c", minimum=-60, maximum=100),
                      reader.number("soil_temp_c", minimum=-60, maximum=100),
                      reader.number("soil_resistivity_km_w", minimum=0.01))


def criteria(root):
    reader = root.section("criteria")
    percent = lambda key: reader.number(key, minimum=0.001, maximum=100)  # noqa: E731
    return Criteria(percent("vd_sectional_pct"), percent("vd_lighting_sockets_pct"), percent("vd_motors_pct"),
                    _choice(reader, "conductor_material", MATERIALS), _choice(reader, "insulation", INSULATIONS),
                    reader.number("min_section_lighting_mm2", minimum=0.001), reader.number("min_section_sockets_mm2", minimum=0.001),
                    reader.number("rcd_sensitivity_ma", minimum=0.001), percent("board_spare_pct"), percent("raceway_fill_max_pct"),
                    _rcd_by_kind(reader), _cable_by_group(reader), reader.number("min_section_any_mm2", minimum=0, default=0))


def _rcd_by_kind(reader):
    """The residual-current device each kind of load needs: sensitivity and type (for example 300 mA type B on drives)."""
    raw = reader.raw("rcd_by_kind", {})
    if not isinstance(raw, dict) or set(raw) - set(LOAD_KINDS):
        raise ParameterError(f"{reader._where('rcd_by_kind')}: an object whose keys are load kinds ({', '.join(LOAD_KINDS)})")
    rules = {}
    for kind, item in raw.items():
        rule = ParameterReader(item, reader._where(f"rcd_by_kind.{kind}"))
        rules[kind] = {"sensitivity_ma": rule.number("sensitivity_ma", minimum=1), "type": _choice(rule, "type", RCD_TYPES)}
    return rules


def _cable_by_group(reader):
    """Material and insulation of the incomers or of a kind of load, where they differ from the project ones."""
    raw = reader.raw("cable_by_group", {})
    groups = ("incomer", *LOAD_KINDS)
    if not isinstance(raw, dict) or set(raw) - set(groups):
        raise ParameterError(f"{reader._where('cable_by_group')}: an object whose keys are {', '.join(groups)}")
    rules = {}
    for group, item in raw.items():
        rule = ParameterReader(item, reader._where(f"cable_by_group.{group}"))
        rules[group] = {k: _choice(rule, k, options) for k, options in (("conductor_material", MATERIALS), ("insulation", INSULATIONS))
                        if rule.raw(k, None) is not None}
    return rules


def identity(root):
    """The client, site and locality are optional text: the reports show a dash when they are not given."""
    if root.raw("project", None) is None:
        return {}
    reader = root.section("project")
    return {key: reader.text(key) for key in ("client", "site", "locality") if reader.raw(key, None) is not None}


def parse(raw):
    root = ParameterReader(raw, "design-basis")
    return Parameters(identity(root), supply(root), conditions(root), criteria(root))
