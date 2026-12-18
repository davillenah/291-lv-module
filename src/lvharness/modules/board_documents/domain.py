"""Pure rules of the board documents: the name of a cable build and the main device of a board."""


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


def main_device(board, devices, origin):
    """The device that protects the whole board: the one of its incomer, or for the board at the origin the device
    with no circuit and nothing above it. None when the data has neither."""
    own = [d for d in devices if d.get("board") == board] or [d for d in devices if d.get("circuit") == board]
    if own:
        return own[0]
    if origin:
        top = [d for d in devices if not d.get("circuit") and not d.get("upstream")]
        return top[0] if len(top) == 1 else None
    return None


def installed_kva(circuits):
    """Installed apparent power of a board: every circuit at its rated power, before utilisation and simultaneity."""
    return sum(c["power_w"] / c["power_factor"] for c in circuits) / 1000.0


def covering_rcd(device, devices):
    """The residual-current device that covers a circuit: its own device, or the first one above it with a sensitivity."""
    by_id = {d["id"]: d for d in devices}
    current, seen = device, set()
    while current and current["id"] not in seen:
        if current.get("rcd_ma"):
            return current
        seen.add(current["id"])
        current = by_id.get(current.get("upstream"))
    return None
