"""Pure transformer sizing."""
import math


def required_kva(demand_kva, growth_pct):
    return demand_kva * (1.0 + growth_pct / 100.0)


def select_rating(required, series):
    """The smallest rating of the series that is at least ``required``, or ``None`` if the series has none."""
    return next((rating for rating in sorted(series) if rating >= required), None)


def loading_pct(demand_kva, rating_kva):
    return 100.0 * demand_kva / rating_kva


def rated_current_a(rating_kva, voltage_v):
    return rating_kva * 1000.0 / (math.sqrt(3.0) * voltage_v)
