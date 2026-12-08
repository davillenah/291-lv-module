"""Plugin facade of the degree of electrification."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.electrification import parameters
from lvharness.shared import backup

TABLE = "770-electrification-and-simultaneity"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    degree: str
    reference_kva: object
    degree_coefficient: float
    boards: tuple
    three_phase_dpms_va: float
    declared_demand_kva: float
    source: dict


class ElectrificationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        rows = [(r["premises"], r["area_limit_m2"], r["degree"], r["reference_dpms_kva"]) for r in norm.rows(TABLE, "electrification_by_area_771")]
        degree, kva = backup.degree_by_area(rows, p.premises, p.area_m2)
        by_degree = norm.mapping(TABLE, "degree_coefficient_770")
        counts = [(r["min_circuits"], r["coefficient"]) for r in norm.rows(TABLE, "circuit_count_coefficients")]
        n = {}
        for c in requirements["loads.circuits"]:
            n[c["board"]] = n.get(c["board"], 0) + 1
        boards = tuple(dict(board=b["id"], circuits=n.get(b["id"], 0), count_coefficient=backup.count_coefficient(n.get(b["id"], 0), counts),
                            declared=b["simultaneity"]) for b in requirements["loads.boards"])
        total = sum(b["demand_kva"] for b in requirements["loads.boards"])
        return Results(degree, kva, by_degree[degree], boards, norm.mapping(TABLE, "three_phase_recommendation_threshold")["dpms_va"],
                       total, norm.source(TABLE))

    def outputs(self, p, r):
        return [Output("electrification.degree", dict(degree=r.degree, reference_dpms_kva=r.reference_kva, degree_coefficient=r.degree_coefficient),
                       "-", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [f"| {w['board']} | {w['circuits']} | {w['count_coefficient']} | {w['declared']} |", "|---|---|---|---|"]
        for b in r.boards:
            lines.append(f"| {b['board']} | {b['circuits']} | {compact(b['count_coefficient'])} | {compact(b['declared'])} |")
        reference = f"{compact(r.reference_kva)} kVA" if r.reference_kva is not None else w["no_data"]
        return {"PREMISES": w["premises"][p.premises], "AREA": compact(p.area_m2), "DEGREE": w["degrees"][r.degree], "REFERENCE": reference,
                "DEGREE_COEFFICIENT": compact(r.degree_coefficient), "BOARD_TABLE": "\n".join(lines),
                "THREE_PHASE": compact(r.three_phase_dpms_va / 1000.0), "DEMAND": compact(round(r.declared_demand_kva, 2)),
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        return dict(degree=r.degree, reference_dpms_kva=r.reference_kva, degree_coefficient=r.degree_coefficient,
                    boards=[dict(b) for b in r.boards], norm=r.source)

    def warnings(self, p, r):
        return [f"{b['board']}: declared simultaneity {b['declared']:g} is above the coefficient {b['count_coefficient']:g} of the standard for {b['circuits']} circuits"
                for b in r.boards if b["declared"] > b["count_coefficient"] + 1e-9]
