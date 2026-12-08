"""Plugin facade of the project summary. It only reads what the other modules published: nothing is recalculated."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.project_summary import parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    facts: dict


class ProjectSummaryModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        feeders, devices, checks = requirements["feeders.sections"], requirements["protection.devices"], requirements["earthing.checks"]
        origin, system = requirements["short_circuit.origin"], requirements["supply.system"]
        sections = [f["section_mm2"] for f in feeders]
        return Results(dict(
            voltage_v=system["nominal_voltage_v"], phases=system["phases"], frequency_hz=system["frequency_hz"], earthing=system["earthing_system"],
            demand_kva=requirements["loads.total_demand_kva"], required_kva=requirements["loads.total_required_kva"],
            transformer_kva=requirements["transformer.rating"]["rating_kva"], loading_pct=requirements["transformer.rating"]["loading_pct"],
            ik_max_ka=origin["ik_max_a"] / 1000.0, ik_min_ka=origin["ik_min_a"] / 1000.0, circuits=len(feeders),
            section_min_mm2=min(sections), section_max_mm2=max(sections), worst_drop_pct=requirements["voltage_drop.worst_pct"],
            devices=len(devices), checks=len(checks), checks_ok=sum(1 for c in checks if c["complies"])))

    def outputs(self, p, r):
        return [Output("summary.project", dict(r.facts), "-", "calculated")]

    def markers(self, p, r):
        f, w = r.facts, words()
        rows = [(w["supply"], f"{compact(f['voltage_v'])} V, {f['phases']} {w['phases']}, {compact(f['frequency_hz'])} Hz, {f['earthing']}"),
                (w["demand"], f"{compact(round(f['demand_kva'], 1))} kVA ({w['required']} {compact(round(f['required_kva'], 1))} kVA)"),
                (w["transformer"], f"{compact(f['transformer_kva'])} kVA, {compact(round(f['loading_pct'], 1))} % {w['loaded']}"),
                (w["short_circuit"], f"{compact(round(f['ik_max_ka'], 1))} kA ({w['minimum']} {compact(round(f['ik_min_ka'], 1))} kA)"),
                (w["conductors"], f"{f['circuits']} {w['circuits']}, {compact(f['section_min_mm2'])} – {compact(f['section_max_mm2'])} mm²"),
                (w["voltage_drop"], f"{compact(round(f['worst_drop_pct'], 2))} % ({w['worst']})"),
                (w["protection"], f"{f['devices']} {w['devices']}"),
                (w["earthing"], f"{f['checks_ok']} / {f['checks']} {w['checks_ok']}")]
        table = [f"| {w['requirement']} | {w['data']} |", "|---|---|"] + [f"| {a} | {b} |" for a, b in rows]
        notes = "\n".join(f"{i}. {o}" for i, o in enumerate(p.observations, 1)) or w["no_observations"]
        return {"SUMMARY_TABLE": "\n".join(table), "OBSERVATIONS": notes}

    def serialize(self, p, r):
        return dict(facts=dict(r.facts), observations=list(p.observations))
