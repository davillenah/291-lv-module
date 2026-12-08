"""Plugin facade of the standby supply."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.standby_supply import parameters
from lvharness.shared import backup

TABLE = "motors-and-backup-supply"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    generator: dict
    ups: dict
    transfer_a: float
    values: dict
    source: dict


class StandbySupplyModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        circuits = {c["id"]: c for c in requirements["loads.circuits"]}
        unknown = [x for x in [e.circuit for e in p.essential] + list(p.ups_circuits) if x not in circuits]
        if unknown:
            raise ParameterError(f"standby-supply: the load schedule has no circuit {', '.join(sorted(set(unknown)))}")
        norm = NormTables.load()
        gen, ups_values = norm.mapping(TABLE, "generator"), norm.mapping(TABLE, "ups")
        voltage = requirements["supply.system"]["nominal_voltage_v"]
        loads = [(e.circuit, circuits[e.circuit]["demand_kva"], e.topology) for e in p.essential]
        generator = backup.generator(loads, norm.mapping(TABLE, "starting_current_multiple_of_in"), gen["max_load"], gen["starting_multiple"],
                                     [r["kva"] for r in norm.rows(TABLE, "generator_ratings_kva")], voltage)
        ups_loads = [circuits[c] for c in p.ups_circuits]
        kva = sum(c["demand_kva"] for c in ups_loads)
        kw = sum(c["power_w"] * c["utilization"] for c in ups_loads) / 1000.0
        ups = backup.ups(kva, kw, p.autonomy_min, ups_values["spare"], ups_values["inverter_efficiency"], ups_values["depth_of_discharge"],
                         [r["kva"] for r in norm.rows(TABLE, "ups_ratings_kva")])
        essential_current = sum(circuits[c]["ib_a"] * circuits[c]["utilization"] for c in {e.circuit for e in p.essential} | set(p.ups_circuits))
        return Results(generator, ups, backup.transfer_current_a(essential_current, gen["transfer_margin"]),
                       dict(max_load=gen["max_load"], starting_multiple=gen["starting_multiple"], spare=ups_values["spare"],
                            efficiency=ups_values["inverter_efficiency"], depth=ups_values["depth_of_discharge"], margin=gen["transfer_margin"],
                            essential_a=essential_current), norm.source(TABLE))

    def outputs(self, p, r):
        return [Output("standby.generator", dict(r.generator), "-", "calculated"), Output("standby.ups", dict(r.ups), "-", "calculated"),
                Output("standby.transfer_current_a", r.transfer_a, "A", "calculated")]

    def markers(self, p, r):
        w = words()
        g, u, v = r.generator, r.ups, r.values
        return {"RUNNING": compact(round(g["running_kva"], 2)), "STARTING": compact(round(g["starting_kva"], 2)), "MOTOR": g["motor"] or w["dash"],
                "GENERATOR": compact(g["generator_kva"]) if g["generator_kva"] else w["dash"], "GENERATOR_CURRENT": compact(round(g["current_a"], 1)),
                "UPS": compact(u["ups_kva"]) if u["ups_kva"] else w["dash"], "BATTERY": compact(round(u["battery_kwh"], 2)),
                "TRANSFER": compact(round(r.transfer_a, 1)), "MAX_LOAD": compact(v["max_load"]), "STARTING_MULTIPLE": compact(v["starting_multiple"]),
                "SPARE": compact(v["spare"]), "EFFICIENCY": compact(v["efficiency"]), "DEPTH": compact(v["depth"]), "MARGIN": compact(v["margin"]),
                "AUTONOMY": compact(p.autonomy_min), "ESSENTIAL": ", ".join(e.circuit for e in p.essential) or w["dash"],
                "UPS_CIRCUITS": ", ".join(p.ups_circuits) or w["dash"], "NORM_TABLE": f"{r.source['title']} ({r.source['status']})"}

    def serialize(self, p, r):
        return dict(generator=dict(r.generator), ups=dict(r.ups), transfer_current_a=r.transfer_a, values=dict(r.values), norm=r.source)
