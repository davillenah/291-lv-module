"""The designation of a cable run, one function for every document that names a cable (CHG-045)."""


def _n(value):
    return f"{value:g}"


def cable_spec(phases, section_mm2, neutral_mm2, pe_mm2, cores=1, parallel=1):
    """Build of a cable run in the nomenclature of the report (``3×(1×6) + N(1×6) + PE(1×6)``, ``4×6/PE6``, ``2×[...]``).

    ``cores`` 1 means single-core cables; more means one multicore cable of that many cores, the PE counted when it is
    inside. Decimal points are left to the presenter.
    """
    live = phases + (1 if neutral_mm2 else 0)
    s, sn, spe = _n(section_mm2), _n(neutral_mm2 or 0), _n(pe_mm2 or 0)
    reduced = phases == 3 and neutral_mm2 and neutral_mm2 != section_mm2
    if cores <= 1:
        body = f"{phases}×(1×{s})" + (f" + N(1×{sn})" if neutral_mm2 else "") + (f" + PE(1×{spe})" if pe_mm2 else "")
    else:
        conductors = f"3×{s}+N{sn}" if reduced else f"{live}×{s}"
        if pe_mm2 and cores == live + 1:
            body = f"{conductors}/PE{spe}"
        else:
            body = conductors + (f" + PE(1×{spe})" if pe_mm2 else "")
    return f"{parallel}×[{body}]" if parallel > 1 else body


def cores(phases, neutral, pe_separate=False):
    """Cores of the cable of a circuit: phases, the neutral if it carries one, and the protective conductor unless it is
    a separate single-core cable."""
    return (3 if phases == 3 else 1) + (1 if neutral else 0) + (0 if pe_separate else 1)
