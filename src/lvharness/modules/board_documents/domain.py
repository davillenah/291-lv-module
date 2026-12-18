"""Pure rules of the board documents: the name of a cable build and the main device of a board."""


from lvharness.shared.designation import cable_spec  # noqa: F401  (the documents name cables as the cable list does)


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
