"""Conductor calculations of AEA 90364-7-771 over the extracted norm tables.

Pure code: every function receives a ``NormTables`` object and never reads a file. Tables and constants are the ones
extracted from the standard, all of them pending review until a person approves them.
"""
import math

RULES = "771-16-method-rules"
SECTIONS = "771-13-minimum-sections"
CONDUCTOR_RULES = "rules-conductors"
PROTECTION = "771-18-disconnection-times"
RESISTANCE = "conductor-resistance"
FILLED = ("B1", "B2", "C", "E", "F", "G", "D1", "D2")
BURIED = ("D1", "D2")
MATERIAL_KEYS = {"copper": "copper", "aluminium": "aluminium"}


class NormDataError(ValueError):
    """The calculation cannot go on: a datum is outside the norm tables or was not given."""


def loaded_conductors(phases):
    """Loaded conductors of a circuit: three for a three-phase circuit, two for a single-phase one."""
    return 3 if phases == 3 else 2


def _interpolate(points, x, what):
    points = [(a, b) for a, b in points if b is not None]
    if x < points[0][0] or x > points[-1][0]:
        raise NormDataError(f"{what}: {x:g} is outside the table range {points[0][0]:g} to {points[-1][0]:g}")
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def _rule(norm, grid, method):
    rows = {row["method"]: row for row in norm.rows(RULES, grid)}
    return rows.get(method) or rows["default"]


def _grid_name(spec, insulation, material):
    return "_".join(x for x in (insulation.lower(), (spec["group"] or "").lower(), MATERIAL_KEYS[material]) if x)


def ampacity_column(norm, method, insulation, material, loaded, d2_column=None):
    """``(grid, column)`` of the ampacity table that applies to a method and a number of loaded conductors."""
    spec = _rule(norm, "table_by_method", method)
    if spec["only_insulation"] and insulation.lower() != spec["only_insulation"]:
        raise NormDataError(f"method {method} has an ampacity table only for {spec['only_insulation'].upper()}")
    table = spec["table"].replace(".", "-") + "-admissible-current"
    grid = norm.grid(table, _grid_name(spec, insulation, material))
    if method in ("D2",):
        if d2_column not in grid["columns"][1:]:
            raise NormDataError(f"method D2 needs the column of the ampacity table: use one of {', '.join(grid['columns'][1:])}")
        return grid, d2_column
    column = spec["column_for_two_loaded"] if loaded == 2 and spec["column_for_two_loaded"] else spec["column"].format(n=loaded)
    return grid, column


def ampacity_by_section(norm, method, insulation, material, loaded, d2_column=None):
    """``{section_mm2: admissible current}`` of the sections the table gives a value for."""
    grid, column = ampacity_column(norm, method, insulation, material, loaded, d2_column)
    index = grid["columns"].index(column)
    return {row[0]: row[index] for row in grid["rows"] if row[index] is not None}


def _factor_rows(norm, table, grid):
    return norm.grid(table, grid)["rows"]


def ambient_factor(norm, insulation, temperature_c):
    return _interpolate([tuple(r) for r in _factor_rows(norm, "771-16-II-a-ambient-temperature", insulation.lower())],
                        temperature_c, "ambient temperature")


def soil_temperature_factor(norm, insulation, temperature_c):
    return _interpolate([tuple(r) for r in _factor_rows(norm, "771-16-VII-a-soil-temperature", insulation.lower())],
                        temperature_c, "soil temperature")


def resistivity_factor(norm, method, resistivity):
    column = 1 if method == "D1" else 2
    return _interpolate([(r[0], r[column]) for r in _factor_rows(norm, "771-16-VII-b-soil-resistivity", "resistivity")],
                        resistivity, "soil thermal resistivity")


def _grouped(norm, table, circuits, spacing):
    grid = norm.grid(table, "grouping")
    if spacing not in grid["columns"][1:]:
        raise NormDataError(f"grouping of buried circuits needs the spacing: use one of {', '.join(grid['columns'][1:])}")
    row = next((r for r in grid["rows"] if r[0] == circuits), None)
    if row is None:
        raise NormDataError(f"{table}: {circuits} circuits are not tabulated")
    return row[grid["columns"].index(spacing)]


SINGLE_LAYER_ITEMS = ("2", "3", "4", "5")  # items of Table 771.16.IV laid in one layer


def beyond_single_layer_table(norm, method, circuits, air_item=None):
    """True when ``circuits`` exceed the last count tabulated for a single-layer arrangement: the factor holds, but the
    tray must take every cable in one layer, or be split."""
    if circuits <= 1 or method == "G":
        return False
    spec = _rule(norm, "grouping_by_method", method)
    if spec["buried_table"] or (spec["conduit_up_to_circuits"] and circuits <= spec["conduit_up_to_circuits"]):
        return False
    row = next(r for r in norm.grid("771-16-IV-grouping-air", "grouping")["rows"] if r[0] == (air_item or spec["air_item"]))
    return row[0] in SINGLE_LAYER_ITEMS and circuits > row[3][-1]


def spaced_apart(norm, method, spacing_diameters):
    """Cables in air laid more than two diameters apart take no grouping factor (note of Table 771.16.IV, CHG-043)."""
    if method in BURIED or not spacing_diameters:
        return False
    return spacing_diameters > norm.value(RULES, "grouping_spacing", "diameters_without_reduction")


def grouping_factor(norm, method, circuits, three_phase, spacing=None, air_item=None):
    """Reduction factor for ``circuits`` circuits grouped on one route. Another number than the tabulated is rejected."""
    if circuits <= 1 or method == "G":
        return 1.0
    spec = _rule(norm, "grouping_by_method", method)
    if spec["buried_table"]:
        return _grouped(norm, {"c": "771-16-VII-c-buried-direct-grouping", "d1": "771-16-VII-d1-buried-ducts-multicore",
                               "d2": "771-16-VII-d2-buried-ducts-single-core"}[spec["buried_table"]], circuits, spacing)
    if spec["conduit_up_to_circuits"] and circuits <= spec["conduit_up_to_circuits"]:
        label = f"{circuits} " + ("three-phase" if three_phase else "single-phase")
        row = next((r for r in norm.grid("771-16-II-b-grouping-conduit", "grouping")["rows"] if r[0] == label), None)
        if row is None:
            raise NormDataError(f"771.16.II.b: {label} circuits are not tabulated")
        return row[2]
    # a segment kind may group by another item than its method: a ladder tray is item 5 (CHG-039)
    row = next(r for r in norm.grid("771-16-IV-grouping-air", "grouping")["rows"] if r[0] == (air_item or spec["air_item"]))
    if circuits > row[3][-1] and row[0] in SINGLE_LAYER_ITEMS:
        return row[4][-1]  # note of Table 771.16.IV: past nine circuits in one layer no further reduction is required (CHG-024)
    if circuits not in row[3]:
        raise NormDataError(f"771.16.IV: {circuits} circuits are not tabulated for item {spec['air_item']}")
    return row[4][row[3].index(circuits)]


def class_5_factor(norm):
    return norm.value(RULES, "class_5_factor", "factor")


def correction_factors(norm, method, insulation, conductor_class, ambient_c, soil_c, resistivity, circuits, three_phase, spacing=None, air_item=None):
    buried = method in BURIED
    return {"class": class_5_factor(norm) if conductor_class == 5 else 1.0,
            "temperature": 1.0 if buried else ambient_factor(norm, insulation, ambient_c),
            "grouping": grouping_factor(norm, method, circuits, three_phase, spacing, air_item),
            "soil": soil_temperature_factor(norm, insulation, soil_c) * resistivity_factor(norm, method, resistivity) if buried else 1.0}


PARALLEL_LAYOUTS = ("single_core_symmetric", "single_core_other", "multicore")


def parallel_and_sun_factors(norm, parallel, layout, sun_exposed):
    """771.16.2.3.2: symmetry factor fs of cables in parallel and the factor of cables in direct sunlight.

    fs = 1 for one cable, and for 2 or 4 single-core cables per phase laid as 771.12.3.13.1 shows; otherwise fs is the
    reduced value. Only the factors that apply are returned, so a single cable in the shade keeps its factors.
    """
    rules = norm.mapping(RULES, "parallel_cables")
    factors = {}
    if parallel > 1:
        if layout not in PARALLEL_LAYOUTS:
            raise NormDataError(f"cables in parallel need their layout: one of {', '.join(PARALLEL_LAYOUTS)}")
        symmetric = layout == "single_core_symmetric" and parallel in rules["single_core_without_reduction_per_phase"]
        factors["symmetry"] = rules["one_cable"] if symmetric else rules["others"]
    if sun_exposed:
        factors["solar"] = rules["solar_radiation"]
    return factors


def corrected_ampacity(base_a, parallel, factors):
    """Iz = N x Iz0 x f_class x f_temperature x f_grouping x f_soil."""
    return parallel * base_a * math.prod(factors.values())


# ---- sections, resistance and secondary conductors

def minimum_sections(norm):
    return norm.mapping(SECTIONS, "minimum_section_mm2")


ALUMINIUM_RULE = "conductors.sections-minimum-table-52-24"


def aluminium_minimum_mm2(norm):
    """Least section of an aluminium conductor in a fixed installation: Table 52.24 of AEA 90364-5-52 (10 mm²).

    The 16 mm² the source project used had no page behind it and is the least PEN section of aluminium (771.13), not
    the least section of a phase conductor (CHG-022)."""
    rule = next(r for r in norm.rows(CONDUCTOR_RULES, "rules") if r["id"] == ALUMINIUM_RULE)
    return float(rule["parameters"]["aluminium_mm2"])


def resistance_ohm_km(norm, material, insulation, section):
    """R at the service temperature of the insulation: R20 x (1 + alpha x (T - 20))."""
    grid = "copper_r20_ohm_per_km" if material == "copper" else "aluminium_class2_r20_ohm_per_km"
    r20 = {row[0]: row[1] for row in norm.grid(RESISTANCE, grid)["rows"]}
    if section not in r20:
        raise NormDataError(f"no resistance for {section:g} mm2 {material}")
    alpha = norm.value(RULES, "conductor_resistance", "alpha_copper" if material == "copper" else "alpha_aluminium")
    temperature = norm.value(RULES, "conductor_temperature_c", insulation.lower())
    return r20[section] * (1.0 + alpha * (temperature - 20.0))


def reactance_ohm_km(norm):
    return norm.value(RESISTANCE, "loop_factors", "reactance_ohm_per_km")


def _series_at_least(series, value):
    return next((s for s in sorted(series) if s >= value - 1e-9), max(series))


def protective_section_mm2(norm, phase_section, series):
    """Protective conductor of the same material as the phase conductors (771.18.3)."""
    steps = norm.mapping(PROTECTION, "protective_conductor_steps")
    half = phase_section > steps["fixed_up_to_mm2"]
    if phase_section <= steps["equal_to_phase_up_to_mm2"]:
        value = phase_section
    else:
        value = phase_section / steps["upper_divisor"] if half else steps["fixed_mm2"]
    if half:
        value = _series_at_least(series, value)
    return max(minimum_sections(norm)["pe"], value)


def neutral_section_mm2(norm, phase_section, series):
    limit = norm.value(PROTECTION, "neutral_equal_to_phase_up_to_mm2", "copper")
    return phase_section if phase_section <= limit else _series_at_least(series, phase_section / 2.0)


def harmonic_factor(norm, third_harmonic_pct):
    """Factor of the third-harmonic content and where it applies (``line`` or ``neutral``), from the harmonic table."""
    for row in norm.rows(RULES, "harmonic_factors"):
        if row["max_third_harmonic_thd_pct"] is None or third_harmonic_pct <= row["max_third_harmonic_thd_pct"]:
            return row["factor"], row["applied_to"]
    raise NormDataError("the harmonic table has no open last row")


def harmonic_free_limit_pct(norm):
    """Third-harmonic content up to which the neutral may follow its usual rule."""
    return norm.rows(RULES, "harmonic_factors")[0]["max_third_harmonic_thd_pct"]


def neutral_harmonic_current_a(phase_current_a, third_harmonic_pct):
    """I_N = 3 x I_phase x h3 / 100: the third harmonics of the phases add in the neutral."""
    return 3.0 * phase_current_a * third_harmonic_pct / 100.0


def adiabatic_k(norm, insulation, material, section):
    """Adiabatic factor k of Table 771.19.II (PVC is split at 300 mm2)."""
    key = {"XLPE": "epr_xlpe", "PVC": "pvc_up_to_300_mm2" if section <= 300 else "pvc_over_300_mm2"}[insulation.upper()]
    row = next((r for r in norm.grid("771-19-II-adiabatic-k", "k")["rows"] if r[0] == key and r[1] == material), None)
    if row is None:
        raise NormDataError(f"no adiabatic factor for {insulation} {material}")
    return row[2]


def overload_checks(ib, in_a, iz, k2, max_i2_over_iz):
    """Ib <= In <= Iz and I2 = k2 x In <= max_i2_over_iz x Iz (I2 is the conventional operating current of the device)."""
    return {"ib_le_in": ib <= in_a, "in_le_iz": in_a <= iz, "i2_le_limit": k2 * in_a <= max_i2_over_iz * iz}


def resistance_sections(norm, material):
    """Sections that have a tabulated resistance, smallest first."""
    grid = "copper_r20_ohm_per_km" if material == "copper" else "aluminium_class2_r20_ohm_per_km"
    return sorted(row[0] for row in norm.grid(RESISTANCE, grid)["rows"])


def _non_fundamental(harmonics):
    if 1 not in harmonics:
        raise ValueError("the harmonic spectrum has no fundamental (n = 1)")
    return math.sqrt(sum(h ** 2 for n, h in harmonics.items() if n >= 2))


def thd_pct(harmonics):
    """THD in % of the rms value; ``harmonics`` maps the order n (1 = fundamental) to its magnitude."""
    rms = math.sqrt(sum(h ** 2 for h in harmonics.values()))
    if rms <= 0:
        raise ValueError("the harmonic spectrum is empty")
    return 100.0 * _non_fundamental(harmonics) / rms


def distortion_d_pct(harmonics):
    """D in % of the fundamental."""
    if harmonics.get(1, 0) <= 0:
        raise ValueError("the fundamental must be positive")
    return 100.0 * _non_fundamental(harmonics) / harmonics[1]


def thd_from_d(d_pu):
    """THD = D / sqrt(1 + D^2), per unit."""
    return d_pu / math.sqrt(1.0 + d_pu ** 2)


def d_from_thd(thd_pu):
    """D = THD / sqrt(1 - THD^2), per unit; THD must be below 1."""
    if not 0 <= thd_pu < 1:
        raise ValueError("the THD must be in [0, 1) per unit")
    return thd_pu / math.sqrt(1.0 - thd_pu ** 2)


def combustible_volume_dm3_per_m(outer_diameter_mm, conductor_sections_mm2):
    """Volume of insulation and sheath of a cable, V = pi x De^2 / 4000 - sum(S) / 1000, in dm3 per metre."""
    if outer_diameter_mm <= 0 or any(s <= 0 for s in conductor_sections_mm2):
        raise ValueError("diameter and sections must be positive")
    return math.pi * outer_diameter_mm ** 2 / 4000.0 - sum(conductor_sections_mm2) / 1000.0
