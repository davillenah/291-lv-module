"""Plugin facade of the board incomers."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.board_incomers import parameters
from lvharness.shared import feeder, voltage
from lvharness.shared.conductors import NormDataError

SOURCES = ("771-16-method-rules", "771-13-minimum-sections", "771-19-voltage-drop-data", "rules-conductors")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    incomers: tuple
    sources: tuple


class BoardIncomersModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        boards = {b["id"]: b for b in requirements["loads.boards"]}
        unknown = [f.circuit for f in p.incomers if f.circuit not in boards]
        if unknown:
            raise ParameterError(f"board-incomers: the load schedule has no board {', '.join(unknown)}")
        norm = NormTables.load()
        rows = []
        try:
            for f, share, source in zip(p.incomers, p.shares, p.fed_from or ("",) * len(p.incomers)):
                b = boards[f.circuit]
                row = dict(id=b["id"], board=b["id"], kind="power", phases=3, ib_a=b["current_a"] / share, power_factor=b["power_factor"])
                sized = feeder.size(norm, f, row, requirements["design.criteria"], requirements["design.conditions"], requirements["supply.system"],
                                   "incomer")
                rows.append({**sized, "fed_from": source, "drop_pct": self._drop(sized, row, requirements["supply.system"])})
        except (NormDataError, ValueError) as error:
            raise ParameterError(f"board-incomers: {error}") from error
        return Results(tuple(rows), tuple(norm.source(t) for t in SOURCES))

    @staticmethod
    def _drop(sized, row, system):
        """Voltage drop of the incomer itself at its design current [%] (CHG-023: it was never computed)."""
        drop = voltage.drop_v(row["ib_a"], sized["length_m"], sized["r_ohm_km"], sized["x_ohm_km"], row["power_factor"], 3, sized["parallel"])
        return voltage.drop_pct(drop, 3, system["nominal_voltage_v"], system["phase_voltage_v"])

    def outputs(self, p, r):
        keys = ("circuit", "ib_a", "length_m", "method", "section_mm2", "pe_mm2", "neutral_mm2", "iz_a", "material", "insulation", "parallel", "r_ohm_km",
                "x_ohm_km", "fed_from", "drop_pct", "board", "phases", "pe_separate", "route")
        return [Output("incomers.sections", [{k: f[k] for k in keys} for f in r.incomers], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['board']} | Ib [A] | {w['method']} | Iz [A] | {w['section']} | PE [mm²] | N [mm²] | {w['bound']} | ΔU [%] |", "|---|---|---|---|---|---|---|---|---|"]
        for f in r.incomers:
            neutral = compact(f["neutral_mm2"]) if f["neutral_mm2"] else w["dash"]
            head.append(f"| {f['circuit']} | {compact(round(f['ib_a'], 1))} | {f['method']} | {compact(round(f['iz_a'], 1))} | {compact(f['section_mm2'])} | "
                        f"{compact(f['pe_mm2'])} | {neutral} | {w['bounds'][f['bound_by']]} | {compact(round(f['drop_pct'], 2))} |")
        return {"INCOMER_TABLE": "\n".join(head), "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        return dict(incomers=[{k: v for k, v in f.items() if k != "factors"} | {"factors": dict(f["factors"])} for f in r.incomers], norm=list(r.sources))
