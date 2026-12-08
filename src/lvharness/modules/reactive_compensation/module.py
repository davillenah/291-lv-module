"""Plugin facade of the reactive compensation."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.reactive_compensation import parameters
from lvharness.shared import backup

TABLE = "reactive-compensation"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    banks: tuple
    target: float
    factor: float
    source: dict


class ReactiveCompensationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        values = norm.mapping(TABLE, "compensation")
        target = p.target_power_factor or values["target_power_factor"]
        voltage = requirements["supply.system"]["nominal_voltage_v"]
        banks = []
        for b in requirements["loads.boards"]:
            p_kw, q_kvar = b["demand_w"] / 1000.0, b["reactive_var"] / 1000.0
            needed = backup.reactive_to_compensate_kvar(p_kw, q_kvar, target)
            bank = backup.capacitor_bank(needed, values["steps_kvar"], values["minimum_steps"], values["capacitor_current_factor"], voltage)
            banks.append(dict(board=b["id"], p_kw=p_kw, q_kvar=q_kvar, power_factor=b["power_factor"], needed_kvar=needed, **bank))
        return Results(tuple(banks), target, values["capacitor_current_factor"], norm.source(TABLE))

    def outputs(self, p, r):
        return [Output("compensation.banks", [dict(b) for b in r.banks], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [f"| {w['board']} | P [kW] | Q [kvar] | {w['pf']} | {w['needed']} | {w['bank']} | {w['current']} | {w['design']} |", "|---|---|---|---|---|---|---|---|"]
        for b in r.banks:
            bank = f"{b['steps']} × {compact(b['step_kvar'])} = {compact(b['installed_kvar'])} kvar" if b["steps"] else w["none"]
            lines.append(f"| {b['board']} | {compact(round(b['p_kw'], 2))} | {compact(round(b['q_kvar'], 2))} | {compact(round(b['power_factor'], 3))} | "
                         f"{compact(round(b['needed_kvar'], 2))} | {bank} | {compact(round(b['current_a'], 1))} | {compact(round(b['design_current_a'], 1))} |")
        return {"BANK_TABLE": "\n".join(lines), "TARGET": compact(r.target), "CURRENT_FACTOR": compact(r.factor),
                "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        return dict(banks=[dict(b) for b in r.banks], target_power_factor=r.target, norm=r.source)
