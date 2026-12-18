"""Pure sizing of one feeder, shared by the modules that size cables."""
from lvharness.shared import conductors as c
from lvharness.shared import voltage


def minimum_section(norm, feeder, kind, criteria):
    """The least section the standard and the project criteria allow, and who sets it."""
    candidates = {"standard": c.minimum_sections(norm)[feeder.section_type]}
    if kind == "lighting":
        candidates["project"] = criteria["min_section_lighting_mm2"]
    elif kind == "sockets":
        candidates["project"] = criteria["min_section_sockets_mm2"]
    if criteria.get("min_section_any_mm2"):  # a least section for every circuit set by the project (CHG-044)
        candidates["project"] = max(candidates.get("project", 0), criteria["min_section_any_mm2"])
    if criteria["conductor_material"] == "aluminium":
        candidates["aluminium"] = c.aluminium_minimum_mm2(norm)
    setter = max(candidates, key=candidates.get)
    return candidates[setter], setter


def cable_criteria(criteria, feeder, group):
    """The criteria with the material and insulation of this feeder: its own, else its group's (the incomers or its kind of load),
    else the project's (CHG-038)."""
    chosen = dict((criteria.get("cable_by_group") or {}).get(group) or {})
    chosen.update({k: v for k, v in (("conductor_material", feeder.material), ("insulation", feeder.insulation)) if v})
    return {**criteria, **chosen}


def size(norm, feeder, circuit, criteria, conditions, system, group=None):
    """The feeder sized in the material of the criteria; when no aluminium section does, in copper (``changed_from`` says so)."""
    criteria = cable_criteria(criteria, feeder, group or circuit["kind"])
    try:
        return _size(norm, feeder, circuit, criteria, conditions, system)
    except ValueError:
        if criteria["conductor_material"] != "aluminium":
            raise
    copper = _size(norm, feeder, circuit, {**criteria, "conductor_material": "copper"}, conditions, system)
    return {**copper, "changed_from": "aluminium"}


def _size(norm, feeder, circuit, criteria, conditions, system):
    """Section, protective and neutral conductors and checks of one feeder: the least section that carries the current, meets the
    minimum and keeps the voltage drop; ``bound_by`` says which of the three set it."""
    material, insulation = criteria["conductor_material"], criteria["insulation"]
    model = _ampacity_model(norm, feeder, circuit, insulation, material, conditions)
    length = sum(seg.length_m for seg in feeder.route) or feeder.length_m
    harmonics = _harmonics(norm, feeder, circuit)
    required = max(harmonics["design_a"], feeder.protection_in_a)
    floor, setter = minimum_section(norm, feeder, circuit["kind"], criteria)
    limit = voltage.limit_pct(circuit["kind"], feeder.section_type, criteria)
    # a final circuit shares its limit with the drop already accumulated at the busbar of its board (CHG-035)
    upstream = 0.0 if feeder.section_type in ("main_line", "sectional") else circuit.get("upstream_drop_pct", 0.0)
    if upstream >= limit:
        raise ValueError(f"{feeder.circuit}: the busbar of its board already drops {upstream:.2f} % of the {limit:g} % limit")
    x = c.reactance_ohm_km(norm)

    def carries(section):
        return model[section][0] >= required

    def keeps_drop(section):
        r = c.resistance_ohm_km(norm, material, insulation, section)
        drop = voltage.drop_v(circuit["ib_a"], length, r, x, circuit["power_factor"], circuit["phases"], feeder.parallel)
        return voltage.drop_pct(drop, circuit["phases"], system["nominal_voltage_v"], system["phase_voltage_v"]) <= limit - upstream

    usable = [s for s in sorted(model) if _has_resistance(norm, material, insulation, s)]
    firsts = {"ampacity": _first(usable, carries), "voltage drop": _first(usable, keeps_drop), "minimum": _first(usable, lambda s: s >= floor)}
    if None in firsts.values():
        missing = next(k for k, v in firsts.items() if v is None)
        raise ValueError(f"{feeder.circuit}: no section of the table satisfies the {missing} criterion with these factors")
    section = max(firsts.values())
    bound = next(k for k in ("minimum", "ampacity", "voltage drop") if firsts[k] == section)
    series = sorted(model)
    iz, base, factors, method = model[section]
    result = dict(circuit=feeder.circuit, section_type=feeder.section_type, board=circuit["board"], kind=circuit["kind"],
                  phases=circuit["phases"], ib_a=circuit["ib_a"], length_m=length, method=method,
                  section_mm2=section, iz_a=iz, base_ampacity_a=base, factors=factors, minimum_mm2=floor,
                  minimum_set_by=setter, bound_by=bound, parallel=feeder.parallel, material=material, insulation=insulation, pe_separate=feeder.pe_separate,
                  route=[dict(kind=seg.kind, length_m=seg.length_m) for seg in feeder.route],
                  pe_mm2=c.protective_section_mm2(norm, section, series),
                  **_neutral_and_harmonics(norm, feeder, circuit, section, series, harmonics),
                  r_ohm_km=c.resistance_ohm_km(norm, material, insulation, section), x_ohm_km=x,
                  protection_in_a=feeder.protection_in_a, drop_limit_pct=limit, upstream_drop_pct=upstream)
    if feeder.protection_in_a:
        result["overload"] = _overload(norm, feeder, circuit["ib_a"], iz)
    return result


def _segments(norm, feeder, conditions):
    """The installation of the circuit as segments: the declared route or one segment with the feeder method."""
    if not feeder.route:
        return [dict(method=feeder.method, ambient_c=conditions["ambient_temp_c"], soil_c=conditions["soil_temp_c"],
                     rho=conditions["soil_resistivity_km_w"], circuits=feeder.grouped_circuits)]
    rows = {r["segment_type"]: r for r in norm.rows(c.RULES, "route_segment_methods")}
    return [dict(method=rows[seg.kind]["multicore_method"], air_item=rows[seg.kind].get("air_item"), ambient_c=seg.ambient_c if seg.ambient_c is not None else conditions["ambient_temp_c"],
                 soil_c=seg.soil_c if seg.soil_c is not None else conditions["soil_temp_c"],
                 rho=seg.rho_kmw if seg.rho_kmw is not None else conditions["soil_resistivity_km_w"], circuits=seg.circuits) for seg in feeder.route]


def _ampacity_model(norm, feeder, circuit, insulation, material, conditions):
    """``{section: (Iz, base ampacity, factors, method)}`` of the most unfavourable segment; sections every segment has a table for."""
    loaded, per = c.loaded_conductors(circuit["phases"]), []
    for seg in _segments(norm, feeder, conditions):
        apart = c.spaced_apart(norm, seg["method"], feeder.spacing_diameters)  # one circuit for grouping (CHG-043)
        table = c.ampacity_by_section(norm, seg["method"], insulation, material, loaded, feeder.d2_column or None)
        factors = c.correction_factors(norm, seg["method"], insulation, feeder.conductor_class, seg["ambient_c"], seg["soil_c"], seg["rho"],
                                       1 if apart else seg["circuits"], circuit["phases"] == 3, feeder.spacing or None, seg.get("air_item"))
        factors |= c.parallel_and_sun_factors(norm, feeder.parallel, feeder.parallel_layout, feeder.sun_exposed)
        per.append((table, factors, seg["method"]))
    sections = set.intersection(*(set(table) for table, _, _ in per))
    return {s: min(((c.corrected_ampacity(t[s], feeder.parallel, f), t[s], f, m) for t, f, m in per), key=lambda v: v[0]) for s in sections}


def _harmonics(norm, feeder, circuit):
    """Design current with the third harmonics. They only matter in a three-phase circuit that carries the neutral."""
    ib = circuit["ib_a"]
    if not (circuit["phases"] == 3 and feeder.neutral and feeder.third_harmonic_pct > 0):
        return dict(factor=1.0, applied_to="line", neutral_a=0.0, design_a=ib)
    factor, applied_to = c.harmonic_factor(norm, feeder.third_harmonic_pct)
    neutral = c.neutral_harmonic_current_a(ib, feeder.third_harmonic_pct)
    design = ib / factor if applied_to == "line" else max(ib, neutral / factor)
    return dict(factor=factor, applied_to=applied_to, neutral_a=neutral, design_a=design)


def _neutral_and_harmonics(norm, feeder, circuit, section, series, harmonics):
    return dict(neutral_mm2=_neutral(norm, feeder, circuit, section, series, harmonics), third_harmonic_pct=feeder.third_harmonic_pct,
                harmonic_factor=harmonics["factor"], harmonic_applied_to=harmonics["applied_to"], neutral_current_a=harmonics["neutral_a"])


def _neutral(norm, feeder, circuit, section, series, harmonics):
    """The neutral is not reduced when the third harmonics are above the lowest limit of the harmonic table."""
    if not feeder.neutral:
        return 0.0
    if circuit["phases"] != 3 or harmonics["neutral_a"] > 0 and feeder.third_harmonic_pct > c.harmonic_free_limit_pct(norm):
        return section
    return c.neutral_section_mm2(norm, section, series)


def _overload(norm, feeder, ib, iz):
    conventions = "overcurrent_conventions"
    k2 = norm.value("short-circuit-calculation-factors", conventions, "k2_" + feeder.protection_type)
    max_i2 = norm.value("short-circuit-calculation-factors", conventions, "max_i2_over_iz")
    return c.overload_checks(ib, feeder.protection_in_a, iz, k2, max_i2)


def _first(sections, test):
    return next((s for s in sections if test(s)), None)


def _has_resistance(norm, material, insulation, section):
    try:
        c.resistance_ohm_km(norm, material, insulation, section)
    except c.NormDataError:
        return False
    return True
