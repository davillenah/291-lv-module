"""Pure rules of the allocation: the load of a source against its capacity."""


def source_load(capacity_a, existing_ib_a, existing_in_a, boards):
    """Sum of design currents and of rated currents on a source, with the existing load; ``boards`` holds ``(ib_a, in_a)``,
    ``in_a`` None when the protection of the board is not known (then the sum of rated currents is not complete)."""
    ib = existing_ib_a + sum(b[0] for b in boards)
    known = all(b[1] is not None for b in boards)
    in_sum = existing_in_a + sum(b[1] or 0.0 for b in boards)
    return dict(ib_a=ib, in_a=in_sum, in_complete=known, use_pct=100.0 * ib / capacity_a, ib_ok=ib <= capacity_a,
                in_ok=in_sum <= capacity_a if known else None)
