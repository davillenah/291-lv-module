"""Plugin facade of the protection and selectivity study."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.protection_selectivity import domain, parameters
from lvharness.shared import conductors

FACTORS = "short-circuit-calculation-factors"
CONVENTIONS = "overcurrent_conventions"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    devices: tuple
    ratio_min: float
    sources: tuple


class ProtectionSelectivityModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        feeders = {f["circuit"]: f for f in requirements["feeders.sections"]}
        ends = {c["circuit"]: c for c in requirements["short_circuit.circuits"]}
        ik_max = requirements["short_circuit.origin"]["ik_max_a"]
        norm = NormTables.load()
        unknown = [d.circuit for d in p.devices if d.circuit and d.circuit not in feeders]
        if unknown:
            raise ParameterError(f"protection-selectivity: the feeder sizing has no circuit {', '.join(unknown)}")
        multiples = {r["curve"]: r for r in norm.rows(FACTORS, "magnetic_trip_multiples_of_in")}
        by_id = {d.id: d for d in p.devices}
        ratio = norm.value(FACTORS, "thermal_selectivity_ratio", "min_upstream_to_downstream_in")
        rows = tuple(self._device(d, by_id, feeders, ends, ik_max, multiples, norm, ratio) for d in p.devices)
        return Results(rows, ratio, (norm.source(FACTORS),))

    @staticmethod
    def _device(d, by_id, feeders, ends, ik_max, multiples, norm, ratio):
        k2 = norm.value(FACTORS, CONVENTIONS, "k2_" + d.type)
        row = dict(id=d.id, circuit=d.circuit, type=d.type, curve=d.curve, in_a=d.in_a, icu_ka=d.icu_ka, rcd_ma=d.rcd_ma,
                   upstream=d.upstream, board=d.board, i2_a=domain.conventional_current_a(d.in_a, k2),
                   breaking_ok=domain.breaking_ok(d.icu_ka, ik_max))
        curve = multiples.get(d.curve)
        row["trip_current_a"] = d.trip_current_a or (curve["must_trip_at_or_below"] * d.in_a if curve else 0.0)
        if d.circuit:
            f = feeders[d.circuit]
            row["overload"] = domain.overload(f["ib_a"], d.in_a, f["iz_a"], k2, norm.value(FACTORS, CONVENTIONS, "max_i2_over_iz"))
            k = conductors.adiabatic_k(norm, f["insulation"], f["material"], f["section_mm2"])
            row["thermal_ok"] = domain.thermal_ok(f["section_mm2"] * f["parallel"], k, d.let_through_i2t_a2s)
            row["magnetic_ok"] = bool(curve) and domain.magnetic_trip_ok(ends[d.circuit]["ik_min_end_a"], d.in_a, curve["must_trip_at_or_below"])
        if d.upstream:
            up = by_id[d.upstream]
            up_curve = multiples.get(up.curve)
            row["selectivity"] = domain.selectivity(up.in_a, d.in_a, up_curve["must_not_trip_below"] if up_curve else 1.0, ratio, ik_max)
        row["complies"] = _complies(row)
        return row

    def outputs(self, p, r):
        return [Output("protection.devices", [dict(d) for d in r.devices], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['device']} | {w['circuit']} | {w['type']} | In [A] | Icu [kA] | {w['breaking']} | {w['overload']} | {w['magnetic']} | {w['thermal']} | {w['selectivity']} |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for d in r.devices:
            head.append(f"| {d['id']} | {d['circuit'] or w['dash']} | {_label(d)} | {compact(d['in_a'])} | {compact(d['icu_ka'])} | "
                        f"{_mark(w, d['breaking_ok'])} | {_mark(w, all(d['overload'].values())) if 'overload' in d else w['dash']} | "
                        f"{_mark(w, d['magnetic_ok']) if 'magnetic_ok' in d else w['dash']} | "
                        f"{_mark(w, d['thermal_ok']) if 'thermal_ok' in d else w['dash']} | {_selectivity(w, d)} |")
        failing = [d["id"] for d in r.devices if not d["complies"]]
        return {"DEVICE_TABLE": "\n".join(head), "FAILING": ", ".join(failing) or w["none"], "RATIO": compact(r.ratio_min),
                "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        return dict(devices=[dict(d) for d in r.devices], thermal_ratio_min=r.ratio_min, norm=list(r.sources))

    def blockers(self, p, r):
        return [f"{d['id']}: protection check not satisfied" for d in r.devices if not d["complies"]]


def _complies(row):
    checks = [row["breaking_ok"], *row.get("overload", {}).values(), row.get("thermal_ok", True), row.get("magnetic_ok", True)]
    if "selectivity" in row:
        checks.append(row["selectivity"]["thermal_ok"])
    return all(checks)


def _mark(w, ok):
    return w["yes"] if ok else w["no"]


def _selectivity(w, d):
    if "selectivity" not in d:
        return w["dash"]
    s = d["selectivity"]
    return f"{w['total'] if s['total'] else w['partial']} ({compact(round(s['limit_a'] / 1000, 2))} kA)" if s["thermal_ok"] else w["no"]


def _label(d):
    return d["type"].upper() if d["curve"].upper() == d["type"].upper() else f"{d['type'].upper()} {d['curve']}".strip()
