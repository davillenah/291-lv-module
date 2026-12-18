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
from lvharness.shared import designation


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def conductors(feeder):
    """Cores of the cable of a circuit: phases, neutral if it carries one, and the protective conductor unless it is separate."""
    return designation.cores(feeder["phases"], feeder["neutral_mm2"], feeder.get("pe_separate", False))


def cable_name(row):
    """The designation of the cable, the same function as the documents of each board (CHG-045)."""
    neutral = row["neutral_mm2"] if row["phases"] == 3 else row["section_mm2"]
    return designation.cable_spec(row["phases"], row["section_mm2"], neutral, row["pe_mm2"], row["cores"], row["parallel"])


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
                             section_mm2=f["section_mm2"], pe_mm2=f["pe_mm2"], neutral_mm2=f["neutral_mm2"], parallel=f["parallel"], phases=f["phases"],
                             pe_separate=f.get("pe_separate", False),
                             length_m=f["length_m"], purchase_m=f["length_m"] * factor * f["parallel"] * conductors(f),
                             protection=(f"{device['type']} {device['curve']} {compact(device['in_a'])} A" if device else ""),
                             drop_pct=drops[f["circuit"]]["drop_pct"], ib_a=f["ib_a"]))
        totals = {}
        for r in rows:
            key = (r["material"], r["insulation"], r["section_mm2"])
            totals[key] = totals.get(key, 0.0) + r["purchase_m"] / r["cores"]
            if r["pe_separate"] and r["pe_mm2"]:  # the separate protective conductor is a single-core cable of its own
                pe = (r["material"], r["insulation"], r["pe_mm2"])
                totals[pe] = totals.get(pe, 0.0) + r["purchase_m"] / r["cores"]
        order = sorted(totals, key=lambda k: (k[0], k[1], k[2]))
        return Results(tuple(rows), tuple(dict(material=k[0], insulation=k[1], section_mm2=k[2], length_m=totals[k]) for k in order), p.allowance_pct)

    def outputs(self, p, r):
        return [Output("cables.schedule", dict(rows=[dict(x) for x in r.rows], totals=[dict(t) for t in r.totals]), "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['circuit']} | {w['board']} | {w['cable']} | {w['length']} | {w['protection']} | Ib [A] | {w['drop']} |", "|---|---|---|---|---|---|---|"]
        for x in r.rows:
            name = cable_name(x)
            cable = f"{name.replace('.', ',') if language.decimal_comma() else name} mm² {w['materials'][x['material']]} {x['insulation']}"
            head.append(f"| {x['circuit']} | {x['board']} | {cable} | {compact(x['length_m'])} | {x['protection'] or w['dash']} | "
                        f"{compact(round(x['ib_a'], 1))} | {compact(round(x['drop_pct'], 2))} % |")
        totals = [f"| {w['material']} | {w['insulation']} | {w['section']} | {w['total_length']} |", "|---|---|---|---|"]
        for t in r.totals:
            totals.append(f"| {w['materials'][t['material']]} | {t['insulation']} | {compact(t['section_mm2'])} | {compact(round(t['length_m'], 1))} |")
        return {"CABLE_TABLE": "\n".join(head), "TOTALS_TABLE": "\n".join(totals), "ALLOWANCE": compact(r.allowance_pct)}

    def serialize(self, p, r):
        return dict(rows=[dict(x) for x in r.rows], totals=[dict(t) for t in r.totals], allowance_pct=r.allowance_pct)
