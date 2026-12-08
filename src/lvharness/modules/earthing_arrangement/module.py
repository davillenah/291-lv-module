"""Plugin facade of the earthing arrangement study."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.earthing_arrangement import domain, parameters
from lvharness.shared import conductors

TIMES = "771-18-disconnection-times"
LOOP = "conductor-resistance"
FACTORS = "short-circuit-calculation-factors"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    scheme: str
    u0_v: float
    max_time_s: float
    rows: tuple
    main_bonding_mm2: float
    ra_ohm: float
    sources: tuple


class EarthingArrangementModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        system = requirements["supply.system"]
        scheme = domain.scheme_family(system["earthing_system"])
        if scheme != "TN" and not p.earth_resistance_ohm:
            raise ParameterError(f"earthing-arrangement: the {scheme} scheme needs the earth resistance (earth_resistance_ohm)")
        norm = NormTables.load()
        u0 = system["phase_voltage_v"]
        devices = {d["id"]: d for d in requirements["protection.devices"]}
        feeders = {f["circuit"]: f for f in requirements["feeders.sections"]}
        by_circuit = {d["circuit"]: d for d in devices.values() if d["circuit"]}
        c_max, c_min = norm.value(LOOP, "loop_factors", "c_source_max"), norm.value(LOOP, "loop_factors", "c_voltage_min")
        zf = domain.source_impedance_ohm(u0, c_max, requirements["short_circuit.origin"]["ik_min_a"])
        rows = tuple(self._row(scheme, p, norm, system, f, by_circuit.get(f["circuit"]), devices, zf, c_min) for f in feeders.values())
        bonding = norm.mapping(TIMES, "main_bonding")
        pe_max = max(f["pe_mm2"] for f in feeders.values())
        times = [tuple(r) for r in norm.grid(TIMES, "tn_times" if scheme == "TN" else "tt_times")["rows"]]
        return Results(scheme, u0, domain.max_time_s(times, u0), rows,
                       domain.main_bonding_mm2(pe_max, bonding["factor_of_largest_pe"], bonding["minimum_mm2"], bonding["maximum_mm2"]),
                       p.earth_resistance_ohm, (norm.source(TIMES), norm.source(LOOP)))

    @staticmethod
    def _row(scheme, p, norm, system, f, device, devices, zf, c_min):
        if device is None:
            raise ParameterError(f"earthing-arrangement: the circuit {f['circuit']} has no protective device")
        try:
            r_phase = conductors.resistance_ohm_km(norm, f["material"], f["insulation"], f["section_mm2"])
            r_pe = conductors.resistance_ohm_km(norm, f["material"], f["insulation"], f["pe_mm2"])
        except conductors.NormDataError as error:
            raise ParameterError(f"earthing-arrangement: {error}") from error
        zs = domain.loop_impedance_ohm(zf, r_phase, r_pe, f["x_ohm_km"], f["length_m"])
        ia = device["trip_current_a"]
        row = dict(circuit=f["circuit"], device=device["id"], ia_a=ia, zs_ohm=zs, scheme=scheme)
        if scheme == "TN":
            row.update(zs_max_ohm=domain.zs_max_ohm(c_min, system["phase_voltage_v"], ia))
            row["complies"] = zs <= row["zs_max_ohm"]
        elif scheme == "IT":
            limit = system["phase_voltage_v"] if p.neutral_distributed else system["nominal_voltage_v"]
            row.update(limit_v=limit, product_v=2.0 * ia * zs)
            row["complies"] = domain.it_second_fault_ok(ia, zs, limit)
        else:
            i_dn = _rcd(device, devices)
            row["rcd_ma"] = i_dn
            if not i_dn:
                row.update(ra_max_ohm=None, complies=False)
            else:
                steps = norm.mapping(TIMES, "ra_max_ohm")
                limit = norm.mapping(TIMES, "touch_voltage_limit_v")["general"]
                ra_max = domain.ra_max_ohm(steps["adoption_factor"], limit, i_dn / 1000.0, steps["ra_max"])
                row.update(ra_max_ohm=ra_max, complies=domain.ra_ok(p.earth_resistance_ohm, ra_max))
        return row

    def outputs(self, p, r):
        return [Output("earthing.checks", [dict(x) for x in r.rows], "-", "calculated"),
                Output("earthing.main_bonding_mm2", r.main_bonding_mm2, "mm2", "calculated")]

    def markers(self, p, r):
        w = words()
        if r.scheme == "TN":
            head = [f"| {w['circuit']} | {w['device']} | Ia [A] | Zs [Ω] | Zs {w['max']} [Ω] | {w['verdict']} |", "|---|---|---|---|---|---|"]
            body = [f"| {x['circuit']} | {x['device']} | {compact(round(x['ia_a'], 1))} | {compact(round(x['zs_ohm'], 4))} | "
                    f"{compact(round(x['zs_max_ohm'], 4))} | {_mark(w, x)} |" for x in r.rows]
        elif r.scheme == "IT":
            head = [f"| {w['circuit']} | {w['device']} | Ia [A] | Zs [Ω] | 2·Ia·Zs [V] | {w['limit']} [V] | {w['verdict']} |", "|---|---|---|---|---|---|---|"]
            body = [f"| {x['circuit']} | {x['device']} | {compact(round(x['ia_a'], 1))} | {compact(round(x['zs_ohm'], 4))} | "
                    f"{compact(round(x['product_v'], 1))} | {compact(x['limit_v'])} | {_mark(w, x)} |" for x in r.rows]
        else:
            head = [f"| {w['circuit']} | {w['device']} | IΔn [mA] | Ra {w['max']} [Ω] | {w['verdict']} |", "|---|---|---|---|---|"]
            body = [f"| {x['circuit']} | {x['device']} | {compact(x['rcd_ma']) if x['rcd_ma'] else w['dash']} | "
                    f"{compact(x['ra_max_ohm']) if x['ra_max_ohm'] is not None else w['dash']} | {_mark(w, x)} |" for x in r.rows]
        failing = [x["circuit"] for x in r.rows if not x["complies"]]
        return {"SCHEME": r.scheme, "U0": compact(r.u0_v), "MAX_TIME": compact(r.max_time_s) if r.max_time_s is not None else w["dash"],
                "RA": compact(r.ra_ohm) if r.ra_ohm else w["dash"], "CHECK_TABLE": "\n".join(head + body),
                "FAILING": ", ".join(failing) or w["none"], "BONDING": compact(r.main_bonding_mm2),
                "METHOD": w["methods"][r.scheme], "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        return dict(scheme=r.scheme, u0_v=r.u0_v, max_time_s=r.max_time_s, rows=[dict(x) for x in r.rows],
                    main_bonding_mm2=r.main_bonding_mm2, earth_resistance_ohm=r.ra_ohm, norm=list(r.sources))

    def blockers(self, p, r):
        return [f"{x['circuit']}: automatic disconnection not satisfied" for x in r.rows if not x["complies"]]


def _rcd(device, devices):
    """The residual-current device of a circuit: its own, or the first one found upstream."""
    seen = set()
    while device and device["id"] not in seen:
        if device["rcd_ma"]:
            return device["rcd_ma"]
        seen.add(device["id"])
        device = devices.get(device["upstream"])
    return 0


def _mark(w, row):
    return w["complies"] if row["complies"] else w["fails"]
