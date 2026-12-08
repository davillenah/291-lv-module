"""Plugin facade of the transformer sizing."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.transformer_sizing import domain, parameters

RATINGS_TABLE = "transformer-standard-ratings"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    demand_kva: float
    required_kva: float
    rating_kva: float
    loading_pct: float
    rated_current_a: float
    series: tuple
    series_origin: str
    source: dict


class TransformerSizingModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        demand = requirements["loads.total_demand_kva"]
        voltage = requirements["supply.system"]["nominal_voltage_v"]
        norm = NormTables.load()
        series = p.series_kva or tuple(row["rating_kva"] for row in norm.rows(RATINGS_TABLE, "ratings"))
        required = domain.required_kva(demand, p.growth_pct)
        rating = domain.select_rating(required, series)
        if rating is None:
            raise ParameterError(f"transformer-sizing: {required:.1f} kVA is above the largest rating of the series ({max(series):g} kVA); "
                                 "paralleling is not modelled")
        return Results(demand, required, rating, domain.loading_pct(demand, rating), domain.rated_current_a(rating, voltage),
                       tuple(sorted(series)), "project" if p.series_kva else "norm", norm.source(RATINGS_TABLE))

    def outputs(self, p, r):
        return [Output("transformer.rating", dict(rating_kva=r.rating_kva, loading_pct=r.loading_pct,
                                                  rated_current_a=r.rated_current_a), "-", "calculated")]

    def markers(self, p, r):
        w = words()
        origin = w["origin_project"] if r.series_origin == "project" else f"{w['origin_norm']}: {r.source['title']} ({r.source['status']})"
        return {"DEMAND": compact(round(r.demand_kva, 2)), "GROWTH": compact(p.growth_pct), "REQUIRED": compact(round(r.required_kva, 2)),
                "RATING": compact(r.rating_kva), "LOADING": compact(round(r.loading_pct, 1)),
                "RATED_CURRENT": compact(round(r.rated_current_a, 1)), "SERIES": ", ".join(compact(x) for x in r.series),
                "SERIES_ORIGIN": origin}

    def serialize(self, p, r):
        return dict(demand_kva=r.demand_kva, growth_pct=p.growth_pct, required_kva=r.required_kva, rating_kva=r.rating_kva,
                    loading_pct=r.loading_pct, rated_current_a=r.rated_current_a, series=list(r.series),
                    series_origin=r.series_origin, norm=r.source)

    def warnings(self, p, r):
        return [w for w in (words()["low_loading"] if r.loading_pct < 40 else "",) if w]
