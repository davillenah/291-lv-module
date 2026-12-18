"""Plugin facade of the voltage-drop study."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.voltage_drop import domain, parameters
from lvharness.shared import conductors, voltage


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    circuits: tuple
    worst_pct: float
    source: dict
    boards: tuple = ()  # drop of every incomer and accumulated at every busbar, when the incomers are known (CHG-034)


class VoltageDropModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        system, criteria = requirements["supply.system"], requirements["design.criteria"]
        loads = {c["id"]: c for c in requirements["loads.circuits"]}
        norm = NormTables.load()
        boards = self._boards(requirements.get("incomers.sections", ()), requirements.get("loads.boards", ()), system)
        busbar = {b["board"]: b["accumulated_pct"] for b in boards}
        rows = []
        for f in requirements["feeders.sections"]:
            pf = loads[f["circuit"]]["power_factor"]
            drop = domain.drop_v(f["ib_a"], f["length_m"], f["r_ohm_km"], f["x_ohm_km"], pf, f["phases"], f["parallel"])
            pct = domain.drop_pct(drop, f["phases"], system["nominal_voltage_v"], system["phase_voltage_v"])
            limit = domain.limit_pct(f["kind"], f["section_type"], criteria)
            # a final circuit is checked with the drop accumulated from the origin; a sectional line on its own (CHG-035)
            upstream = 0.0 if f["section_type"] in ("main_line", "sectional") else busbar.get(f.get("board"), 0.0)
            row = dict(circuit=f["circuit"], phases=f["phases"], ib_a=f["ib_a"], length_m=f["length_m"], section_mm2=f["section_mm2"],
                       power_factor=pf, drop_v=drop, drop_pct=pct, upstream_pct=upstream, accumulated_pct=upstream + pct, limit_pct=limit,
                       complies=upstream + pct <= limit)
            if not row["complies"]:
                row["needed_mm2"] = self._needed(f, pf, system, limit - upstream, norm)
            rows.append(row)
        return Results(tuple(rows), max(r["accumulated_pct"] for r in rows), norm.source("771-19-voltage-drop-data"), boards)

    @staticmethod
    def _boards(incomers, boards, system):
        """Drop of the incomer of every board and the drop accumulated from the origin to its busbar."""
        drops = voltage.busbar_drops(incomers, {b["id"]: b["power_factor"] for b in boards}, system)
        return tuple(dict(board=board, fed_from=source, drop_pct=own, accumulated_pct=total) for board, (own, total, source) in drops.items())

    @staticmethod
    def _needed(f, pf, system, limit, norm):
        for section in conductors.resistance_sections(norm, f["material"]):
            if section < f["section_mm2"]:
                continue
            r = conductors.resistance_ohm_km(norm, f["material"], f["insulation"], section)
            drop = domain.drop_v(f["ib_a"], f["length_m"], r, f["x_ohm_km"], pf, f["phases"], f["parallel"])
            if domain.drop_pct(drop, f["phases"], system["nominal_voltage_v"], system["phase_voltage_v"]) <= limit:
                return section
        return None

    def outputs(self, p, r):
        return [Output("voltage_drop.circuits", [dict(c) for c in r.circuits], "-", "calculated"),
                Output("voltage_drop.worst_pct", r.worst_pct, "%", "calculated")] + \
            ([Output("voltage_drop.boards", [dict(b) for b in r.boards], "-", "calculated")] if r.boards else [])

    def markers(self, p, r):
        w = words()
        lines = [f"| {w['circuit']} | {w['ib']} | {w['length']} | {w['section']} | {w['drop']} | {w['accumulated']} | {w['limit']} | {w['verdict']} |",
                 "|---|---|---|---|---|---|---|---|"]
        for c in r.circuits:
            verdict = w["complies"] if c["complies"] else w["fails"] + (f" ({w['needs']} {compact(c['needed_mm2'])} mm²)" if c.get("needed_mm2") else "")
            lines.append(f"| {c['circuit']} | {compact(round(c['ib_a'], 1))} | {compact(c['length_m'])} | {compact(c['section_mm2'])} | "
                         f"{compact(round(c['drop_pct'], 2))} % | {compact(round(c['accumulated_pct'], 2))} % | {compact(c['limit_pct'])} % | {verdict} |")
        failing = [c["circuit"] for c in r.circuits if not c["complies"]]
        return {"DROP_TABLE": "\n".join(lines), "WORST": compact(round(r.worst_pct, 2)), "FAILING": ", ".join(failing) or w["none"],
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        boards = {"boards": [dict(b) for b in r.boards]} if r.boards else {}
        return dict(circuits=[dict(c) for c in r.circuits], worst_pct=r.worst_pct, norm=r.source, **boards)

    def blockers(self, p, r):
        return [f"{c['circuit']}: voltage drop {c['accumulated_pct']:.2f} % from the origin above {c['limit_pct']:g} %" for c in r.circuits if not c["complies"]]
