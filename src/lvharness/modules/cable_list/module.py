"""Plugin facade of the cable schedule. It reads the sizing; nothing is recalculated."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.cable_list import parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def conductors(feeder):
    """Cores of a circuit: phases, neutral if it carries one, and the protective conductor."""
    phases = 3 if feeder["phases"] == 3 else 1
    return phases + (1 if feeder["neutral_mm2"] else 0) + 1


@dataclass(frozen=True)
class Results:
    rows: tuple
    totals: tuple
    allowance_pct: float


class CableListModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        drops = {d["circuit"]: d for d in requirements["voltage_drop.circuits"]}
        devices = {d["circuit"]: d for d in requirements.get("protection.devices") or () if d["circuit"]}
        factor = 1.0 + p.allowance_pct / 100.0
        rows = []
        for f in requirements["feeders.sections"]:
            if f["circuit"] not in drops:
                raise ParameterError(f"cable-list: the voltage-drop report has no circuit {f['circuit']}")
            device = devices.get(f["circuit"])
            rows.append(dict(circuit=f["circuit"], board=f["board"], material=f["material"], insulation=f["insulation"], cores=conductors(f),
                             section_mm2=f["section_mm2"], pe_mm2=f["pe_mm2"], neutral_mm2=f["neutral_mm2"], parallel=f["parallel"],
                             length_m=f["length_m"], purchase_m=f["length_m"] * factor * f["parallel"] * conductors(f),
                             protection=(f"{device['type']} {device['curve']} {compact(device['in_a'])} A" if device else ""),
                             drop_pct=drops[f["circuit"]]["drop_pct"], ib_a=f["ib_a"]))
        totals = {}
        for r in rows:
            key = (r["material"], r["insulation"], r["section_mm2"])
            totals[key] = totals.get(key, 0.0) + r["purchase_m"] / r["cores"]
        order = sorted(totals, key=lambda k: (k[0], k[1], k[2]))
        return Results(tuple(rows), tuple(dict(material=k[0], insulation=k[1], section_mm2=k[2], length_m=totals[k]) for k in order), p.allowance_pct)

    def outputs(self, p, r):
        return [Output("cables.schedule", dict(rows=[dict(x) for x in r.rows], totals=[dict(t) for t in r.totals]), "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['circuit']} | {w['board']} | {w['cable']} | {w['length']} | {w['protection']} | Ib [A] | {w['drop']} |", "|---|---|---|---|---|---|---|"]
        for x in r.rows:
            cable = f"{x['parallel']}× " if x["parallel"] > 1 else ""
            cable += f"{x['cores']} × {compact(x['section_mm2'])} mm² {w['materials'][x['material']]} {x['insulation']}"
            head.append(f"| {x['circuit']} | {x['board']} | {cable} | {compact(x['length_m'])} | {x['protection'] or w['dash']} | "
                        f"{compact(round(x['ib_a'], 1))} | {compact(round(x['drop_pct'], 2))} % |")
        totals = [f"| {w['material']} | {w['insulation']} | {w['section']} | {w['total_length']} |", "|---|---|---|---|"]
        for t in r.totals:
            totals.append(f"| {w['materials'][t['material']]} | {t['insulation']} | {compact(t['section_mm2'])} | {compact(round(t['length_m'], 1))} |")
        return {"CABLE_TABLE": "\n".join(head), "TOTALS_TABLE": "\n".join(totals), "ALLOWANCE": compact(r.allowance_pct)}

    def serialize(self, p, r):
        return dict(rows=[dict(x) for x in r.rows], totals=[dict(t) for t in r.totals], allowance_pct=r.allowance_pct)
