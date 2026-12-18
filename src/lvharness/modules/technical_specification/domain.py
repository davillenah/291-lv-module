"""Pure rules of the technical specification: what the design installs, which tests it needs, and where the written
specification disagrees with it."""

# kind of raceway of each reference method of the standard; a route is published with the method of its governing segment
INSTALLATIONS = {"conduit": ("A1", "A2", "B1", "B2"), "surface": ("C",), "tray": ("E", "F"), "buried": ("D1", "D2"), "spaced_in_air": ("G",)}


def installation_of(method):
    """The kind of raceway of a reference method, or "" when the method is not listed."""
    return next((kind for kind, methods in INSTALLATIONS.items() if method in methods), "")


def installations(feeders):
    """``{kind: [circuits]}`` in the order of ``INSTALLATIONS``."""
    found = {}
    for f in feeders:
        found.setdefault(installation_of(f["method"]), []).append(f["circuit"])
    return {kind: found[kind] for kind in (*INSTALLATIONS, "") if kind in found}


def tests(earthing_system, phases, has_rcd):
    """The verifications of the initial inspection the design needs, in the order they are made."""
    found = ["visual", "continuity", "insulation", "polarity"]
    found += ["phase_sequence"] if phases == 3 else []
    family = "TN" if earthing_system.startswith("TN") else earthing_system
    found += {"TN": ["fault_loop"], "TT": ["earth_electrode"], "IT": ["insulation_monitor"]}.get(family, [])
    found += ["rcd"] if has_rcd else []
    return found + ["functional"]


def checks(declared, used, materials, insulations):
    """Rows ``(item, declared, design, state)``: ``fails`` when the specification leaves out or contradicts what the
    design installs, ``unused`` when it describes something the design does not install."""
    if declared is None:
        return []
    rows = [("raceway", kind if kind in declared.raceways else "", kind, "ok" if kind in declared.raceways else "fails") for kind in used if kind]
    rows += [("raceway", kind, "", "unused") for kind in declared.raceways if kind not in used]
    for item, value, design in (("cable_material", declared.cable_material, materials), ("cable_insulation", declared.cable_insulation, insulations)):
        if value:
            rows.append((item, value, ", ".join(design), "ok" if set(design) == {value} else "fails"))
    return rows
