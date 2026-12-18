"""Plugin facade of the motor circuits."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.motor_circuits import parameters
from lvharness.shared import backup

BACKUP = "motors-and-backup-supply"
DROP = "771-19-voltage-drop-data"
MATERIAL = {"copper": "cu", "aluminium": "al"}


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    rows: tuple
    limit_pct: float
    sources: tuple


class MotorCircuitsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        loads = {c["id"]: c for c in requirements["loads.circuits"]}
        feeders = {f["circuit"]: f for f in requirements["feeders.sections"]}
        skipped = set(requirements.get("feeders.unsized") or ())  # a feeder no section satisfies blocks in feeder-sizing; the rest of the study goes on without it (CHG-024)
        motors = [m for m in p.motors if m.circuit not in skipped]
        unknown = [m.circuit for m in motors if m.circuit not in loads or m.circuit not in feeders]
        if unknown:
            raise ParameterError(f"motor-circuits: no load or feeder for the circuit {', '.join(unknown)}")
        norm = NormTables.load()
        motor = norm.mapping(BACKUP, "motor_circuits")
        multiples = norm.mapping(BACKUP, "starting_current_multiple_of_in")
        ranges = [(r["min_a"], r["max_a"]) for r in norm.rows(BACKUP, "thermal_relay_ranges_a")]
        gdc = {r["name"]: r["value"] for r in norm.rows(DROP, "starting_gdc_two_columns")}
        sections = norm.mapping(DROP, "starting_gdc_sections_mm2")
        rows = tuple(self._row(m, loads[m.circuit], feeders[m.circuit], requirements["supply.system"], motor, multiples, ranges, gdc, sections)
                     for m in motors)
        return Results(rows, motor["max_starting_drop_pct"], (norm.source(BACKUP), norm.source(DROP)))

    @staticmethod
    def _row(m, load, feeder, system, motor, multiples, ranges, gdc, sections):
        k = multiples[m.topology]
        starting = k * load["ib_a"]
        row = dict(circuit=m.circuit, topology=m.topology, rated_a=load["ib_a"], k_start=k, starting_a=starting, section_mm2=feeder["section_mm2"],
                   length_m=feeder["length_m"], drop_pct=None, complies=None, **backup.motor_protection(
                       load["ib_a"], motor["service_factor"], ranges, motor["trip_class"], motor["magnetic_times_starting"], starting))
        if feeder["section_mm2"] <= sections["maximum"]:
            columns = gdc[f"{MATERIAL[feeder['material']]}|{feeder['phases']}"]
            value = columns[0] if feeder["section_mm2"] <= sections["cut"] else columns[1]
            voltage = system["nominal_voltage_v"] if feeder["phases"] == 3 else system["phase_voltage_v"]
            row["drop_pct"] = backup.starting_drop_pct(starting, feeder["length_m"], feeder["section_mm2"] * feeder["parallel"], value, voltage)
            row["complies"] = row["drop_pct"] <= motor["max_starting_drop_pct"]
        return row

    def outputs(self, p, r):
        return [Output("motors.circuits", [dict(x) for x in r.rows], "-", "calculated")]

    def markers(self, p, r):
        w = words()
        head = [f"| {w['circuit']} | {w['starter']} | In [A] | Iarr [A] | {w['section']} | {w['drop']} | {w['relay']} | {w['magnetic']} | {w['verdict']} |", "|---|---|---|---|---|---|---|---|---|"]
        for x in r.rows:
            drop = f"{compact(round(x['drop_pct'], 2))} %" if x["drop_pct"] is not None else w["not_calculated"]
            relay = f"{compact(round(x['thermal_setting_a'], 2))} ({'–'.join(compact(v) for v in x['relay_range_a'])})" if x["relay_range_a"] else compact(round(x["thermal_setting_a"], 2))
            verdict = w["not_calculated"] if x["complies"] is None else (w["complies"] if x["complies"] else w["fails"])
            head.append(f"| {x['circuit']} | {w['starters'][x['topology']]} | {compact(round(x['rated_a'], 1))} | {compact(round(x['starting_a'], 1))} | "
                        f"{compact(x['section_mm2'])} | {drop} | {relay} | {compact(round(x['magnetic_min_a'], 1))} | {verdict} |")
        return {"MOTOR_TABLE": "\n".join(head), "LIMIT": compact(r.limit_pct), "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        return dict(rows=[dict(x) for x in r.rows], limit_pct=r.limit_pct, norm=list(r.sources))

    def blockers(self, p, r):
        return [f"{x['circuit']}: voltage drop at starting {x['drop_pct']:.2f} % above {r.limit_pct:g} %" for x in r.rows if x["complies"] is False]
