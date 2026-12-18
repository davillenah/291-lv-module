"""Plugin facade of the raceway fill."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.raceway_fill import domain, parameters

RULES = "rules-raceways"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    routes: tuple
    norm_fill_pct: float
    source: dict


class RacewayFillModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        known = {f["circuit"] for f in requirements["feeders.sections"]}
        known |= set(requirements.get("feeders.unsized") or ())  # a feeder no section satisfies blocks in feeder-sizing; the rest of the study goes on with the declared cable (CHG-024)
        known |= {f["circuit"] for f in requirements.get("incomers.sections") or ()}  # the incomers of the boards share the raceways (CHG-048)
        unknown = sorted({c.circuit for r in p.routes for c in r.cables} - known)
        if unknown:
            raise ParameterError(f"raceway-fill: the feeder sizing (and the board incomers) has no circuit {', '.join(unknown)}")
        norm = NormTables.load()
        rules = {row["id"]: row for row in norm.rows(RULES, "rules")}
        fill_rule = rules["raceways.fill-max-conduits-no-tabulated"]["parameters"]["occupancy_max_pct"]
        diameters = {"main_sectional": rules["raceways.diameter-min-main-sectional"]["parameters"]["diameter_internal_min_mm"],
                     "final": rules["raceways.diameter-min-final"]["parameters"]["diameter_internal_min_mm"]}
        project = requirements["design.criteria"]["raceway_fill_max_pct"]
        rows = []
        for r in p.routes:
            area = domain.free_area_mm2(r.shape, r.internal_diameter_mm, r.width_mm, r.height_mm)
            limit = min(project, fill_rule) if r.shape == "conduit" else project
            pct = domain.fill_pct([(c.outer_diameter_mm, c.count) for c in r.cables], area)
            row = dict(id=r.id, shape=r.shape, role=r.role, area_mm2=area, cables_mm2=domain.cables_area_mm2([(c.outer_diameter_mm, c.count) for c in r.cables]),
                       cable_count=sum(c.count for c in r.cables), fill_pct=pct, limit_pct=limit, fill_ok=pct <= limit)
            if r.shape == "conduit":
                row.update(min_diameter_mm=diameters[r.role], diameter_ok=r.internal_diameter_mm >= diameters[r.role],
                           internal_diameter_mm=r.internal_diameter_mm)
            row["complies"] = row["fill_ok"] and row.get("diameter_ok", True)
            rows.append(row)
        return Results(tuple(rows), fill_rule, norm.source(RULES))

    def outputs(self, p, r):
        return [Output("raceways.fill", [dict(x) for x in r.routes], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['route']} | {w['shape']} | {w['cables']} | {w['area']} | {w['fill']} | {w['limit']} | {w['diameter']} | {w['verdict']} |", "|---|---|---|---|---|---|---|---|"]
        for x in r.routes:
            diameter = (w["complies"] if x["diameter_ok"] else w["fails"]) if "diameter_ok" in x else w["dash"]
            head.append(f"| {x['id']} | {w['shapes'][x['shape']]} | {x['cable_count']} | {compact(round(x['area_mm2']))} | {compact(round(x['fill_pct'], 1))} % | "
                        f"{compact(x['limit_pct'])} % | {diameter} | {w['complies'] if x['complies'] else w['fails']} |")
        failing = [x["id"] for x in r.routes if not x["complies"]]
        return {"FILL_TABLE": "\n".join(head), "FAILING": ", ".join(failing) or w["none"], "NORM_FILL": compact(r.norm_fill_pct),
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        return dict(routes=[dict(x) for x in r.routes], norm_fill_pct=r.norm_fill_pct, norm=r.source)

    def blockers(self, p, r):
        return [f"{x['id']}: occupancy or diameter not satisfied" for x in r.routes if not x["complies"]]
