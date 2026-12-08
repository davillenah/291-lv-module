"""Plugin facade of the board thermal check."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.board_thermal import parameters
from lvharness.shared import backup

TABLE = "770-annex-b-board-thermal"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    rows: tuple
    ke: float
    wiring: float
    source: dict


def poles(phases):
    """Four poles protect a three-phase circuit with neutral, two a single-phase one."""
    return 4 if phases == 3 else 2


class BoardThermalModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        factors = norm.mapping(TABLE, "factors")
        k_table = [(r["min_circuits"], r["k"]) for r in norm.rows(TABLE, "k_by_circuit_count")]
        pole_table = [(r["max_in_a"], r["w_per_pole"]) for r in norm.rows(TABLE, "dissipated_power_per_pole_w")]
        devices = {d["id"]: d for d in requirements["protection.devices"]}
        circuits = {c["id"]: c for c in requirements["loads.circuits"]}
        known = {b["id"] for b in requirements["loads.boards"]}
        rows = [self._row(e, devices, circuits, known, k_table, pole_table, factors) for e in p.enclosures]
        return Results(tuple(rows), factors["ke"], factors["wiring_increase"], norm.source(TABLE))

    @staticmethod
    def _row(e, devices, circuits, known, k_table, pole_table, factors):
        if e.board not in known or e.main_device not in devices:
            raise ParameterError(f"board-thermal: unknown board {e.board} or device {e.main_device}")
        outputs = [(d, circuits[d["circuit"]]) for d in devices.values()
                   if d["circuit"] in circuits and circuits[d["circuit"]]["board"] == e.board]
        main = devices[e.main_device]
        main_w = backup.per_pole_w(main["in_a"], pole_table)
        out_w = [(backup.per_pole_w(d["in_a"], pole_table), poles(c["phases"])) for d, c in outputs]
        if main_w is None or None in [w for w, _ in out_w]:
            raise ParameterError(f"board-thermal: a device of board {e.board} (incomer {e.main_device}) is above the tabulated currents of the norm")
        k = backup.circuits_factor(len(outputs), k_table)
        p_dp, total = backup.board_dissipation_w(main_w, 4, out_w, factors["ke"], k, factors["wiring_increase"], e.auxiliary_w)
        return dict(board=e.board, main_device=e.main_device, circuits=len(outputs), k=k, devices_w=p_dp, total_w=total,
                    admissible_w=e.admissible_w, complies=total <= e.admissible_w)

    def outputs(self, p, r):
        return [Output("boards.thermal", [dict(x) for x in r.rows], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [f"| {w['board']} | {w['circuits']} | K | P_dp [W] | P_tot [W] | P_de [W] | {w['verdict']} |", "|---|---|---|---|---|---|---|"]
        for x in r.rows:
            lines.append(f"| {x['board']} | {x['circuits']} | {compact(x['k'])} | {compact(round(x['devices_w'], 1))} | {compact(round(x['total_w'], 1))} | "
                         f"{compact(x['admissible_w'])} | {w['complies'] if x['complies'] else w['fails']} |")
        return {"THERMAL_TABLE": "\n".join(lines), "KE": compact(r.ke), "WIRING": compact(r.wiring),
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        return dict(rows=[dict(x) for x in r.rows], ke=r.ke, wiring_increase=r.wiring, norm=r.source)

    def blockers(self, p, r):
        return [f"{x['board']}: dissipated {x['total_w']:.0f} W above the {x['admissible_w']:g} W of the enclosure" for x in r.rows if not x["complies"]]
