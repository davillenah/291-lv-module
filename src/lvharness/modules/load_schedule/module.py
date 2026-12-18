"""Plugin facade of the load schedule."""
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.load_schedule import domain, parameters

LIMIT_TABLE = "770-electrification-and-simultaneity"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    boards: tuple
    circuits: tuple
    total_demand_kva: float
    total_required_kva: float
    limit_pct: float
    source: dict


class LoadScheduleModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def acquire(self, p, services):
        return p

    def compute(self, p, requirements):
        system, criteria = requirements["supply.system"], requirements["design.criteria"]
        norm = NormTables.load()
        limit = norm.value(LIMIT_TABLE, "phase_unbalance_max_pct", "max")
        phase_v, line_v, three = system["phase_voltage_v"], system["nominal_voltage_v"], system["phases"] == 3
        boards, circuits = [], []
        for board in p.boards:
            rows = []
            for c in board.circuits:
                voltage = line_v if c.phases == 3 else phase_v
                ib = domain.circuit_current_a(c.power_w, c.phases, voltage, c.power_factor)
                kva = domain.apparent_kva(c.power_w, c.power_factor) * c.utilization
                rows.append(dict(board=board.id, id=c.id, description=c.description, kind=c.kind, phases=c.phases,
                                 phase=c.phase, power_w=c.power_w, power_factor=c.power_factor,
                                 utilization=c.utilization, ib_a=ib, demand_kva=kva))
            demand = domain.board_demand([(c.power_w, c.power_factor, c.utilization) for c in board.circuits],
                                         board.simultaneity, line_v)
            entry = dict(id=board.id, name=board.name, simultaneity=board.simultaneity, **demand,
                         demand_kva=demand["demand_va"] / 1000.0,
                         required_kva=domain.required_kva(demand["demand_va"] / 1000.0, criteria["board_spare_pct"]))
            if three:
                split = domain.assign_phases([(r["id"], r["demand_kva"], r["phases"], r["phase"]) for r in rows])
                totals = [sum(v[i] for v in split.values()) for i in range(3)]
                self._publish_phases(rows, split)
                entry.update(phase_kva=totals, unbalance_pct=domain.unbalance_pct(totals),
                             balanced=domain.unbalance_pct(totals) <= limit)
            boards.append(entry)
            circuits.extend(rows)
        total = p.main_simultaneity * sum(b["demand_kva"] for b in boards)
        return Results(tuple(boards), tuple(circuits), total, domain.required_kva(total, criteria["board_spare_pct"]),
                       limit, norm.source(LIMIT_TABLE))

    @staticmethod
    def _publish_phases(rows, split):
        """A single-phase circuit left without a phase takes the one the balance gave it (CHG-027)."""
        for row in rows:
            row["phase_set_by"] = "project" if row["phase"] or row["phases"] == 3 else "balance"
            if row["phase_set_by"] == "balance" and any(split[row["id"]]):
                row["phase"] = domain.LETTERS[max(range(3), key=lambda i: split[row["id"]][i])]

    def outputs(self, p, r):
        return [Output("loads.circuits", [dict(c) for c in r.circuits], "-", "input"),
                Output("loads.boards", [dict(b) for b in r.boards], "-", "calculated"),
                Output("loads.total_demand_kva", r.total_demand_kva, "kVA", "calculated"),
                Output("loads.total_required_kva", r.total_required_kva, "kVA", "calculated")]

    def markers(self, p, r):
        w = words()
        summary = [f"| {w['board']} | {w['installed']} | {w['demand']} | {w['pf']} | {w['current']} | {w['required']} | {w['unbalance']} |",
                   "|---|---|---|---|---|---|---|"]
        tables = []
        for b in r.boards:
            unbalance = f"{compact(round(b['unbalance_pct'], 1))} %" if "unbalance_pct" in b else w["dash"]
            summary.append(f"| {b['id']} | {compact(round(b['installed_w'] / 1000, 2))} | {compact(round(b['demand_kva'], 2))} | "
                           f"{compact(round(b['power_factor'], 3))} | {compact(round(b['current_a'], 1))} | "
                           f"{compact(round(b['required_kva'], 2))} | {unbalance} |")
            lines = [f"### {b['id']} – {b['name']}", "",
                     f"| {w['circuit']} | {w['description']} | {w['kind']} | {w['phases']} | {w['power']} | {w['pf']} | {w['use']} | {w['ib']} |",
                     "|---|---|---|---|---|---|---|---|"]
            for c in (c for c in r.circuits if c["board"] == b["id"]):
                lines.append(f"| {c['id']} | {c['description']} | {w['kinds'][c['kind']]} | {c['phases']} | {compact(c['power_w'])} | "
                             f"{compact(c['power_factor'])} | {compact(c['utilization'])} | {compact(round(c['ib_a'], 2))} |")
            tables.append("\n".join(lines))
        three = any("phase_kva" in b for b in r.boards)
        balance = [f"| {w['board']} | R | S | T | {w['unbalance']} | {w['verdict']} |", "|---|---|---|---|---|---|"]
        for b in r.boards:
            if "phase_kva" in b:
                balance.append(f"| {b['id']} | " + " | ".join(compact(round(x, 2)) for x in b["phase_kva"]) +
                               f" | {compact(round(b['unbalance_pct'], 1))} % | {w['complies'] if b['balanced'] else w['fails']} |")
        return {"BOARD_SUMMARY": "\n".join(summary), "CIRCUIT_TABLES": "\n\n".join(tables),
                "PHASE_BALANCE": "\n".join(balance) if three else w["single_phase_supply"],
                "UNBALANCE_LIMIT": compact(r.limit_pct), "MAIN_SIMULTANEITY": compact(p.main_simultaneity),
                "TOTAL_DEMAND": compact(round(r.total_demand_kva, 2)), "TOTAL_REQUIRED": compact(round(r.total_required_kva, 2)),
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        return dict(boards=[dict(b) for b in r.boards], circuits=[dict(c) for c in r.circuits],
                    total_demand_kva=r.total_demand_kva, total_required_kva=r.total_required_kva,
                    unbalance_limit_pct=r.limit_pct, norm=r.source)

    def warnings(self, p, r):
        return [f"{b['id']}: unbalance {b['unbalance_pct']:.1f} % above {r.limit_pct:g} %" for b in r.boards
                if "balanced" in b and not b["balanced"]]
