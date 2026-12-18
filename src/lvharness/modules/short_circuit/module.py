"""Plugin facade of the short-circuit study."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.short_circuit import domain, parameters

FACTORS = "short-circuit-calculation-factors"
LOOP = "conductor-resistance"
RULES = "771-16-method-rules"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    origin: dict
    circuits: tuple
    factors: dict
    x_r_source: str
    sources: tuple
    boards: tuple = ()  # fault level at the busbar of every board, when the incomers are known (CHG-034)


class ShortCircuitModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        un = requirements["supply.system"]["nominal_voltage_v"]
        norm = NormTables.load()
        skipped = set(requirements.get("feeders.unsized") or ())  # a feeder no section satisfies blocks in feeder-sizing; the rest of the study goes on without it (CHG-024)
        unknown = [m.circuit for m in p.motors if m.circuit not in skipped and m.circuit not in {f["circuit"] for f in requirements["feeders.sections"]}]
        if unknown:
            raise ParameterError(f"short-circuit: the feeder sizing has no circuit {', '.join(unknown)}")
        c_max = norm.value(LOOP, "loop_factors", "c_source_max") if p.tolerance_pct == 6 else norm.value(FACTORS, "c_max_with_10_pct_tolerance", "c_max")
        c_min = norm.value(LOOP, "loop_factors", "c_voltage_min")
        t_min = norm.value(FACTORS, "min_icc_conductor_temperature_c", "temperature_c")
        x_r = p.network_x_r or norm.value(FACTORS, "network_xr_default", "xr")
        origin = self._origin(p, requirements, norm, un, c_max, x_r)
        circuits = tuple(self._circuit(f, norm, un, c_max, c_min, t_min, x_r, requirements["supply.short_circuit_ka"], p.minimum_level_ka)
                         for f in requirements["feeders.sections"])
        factors = dict(c_max=c_max, c_min=c_min, min_temperature_c=t_min, x_r=x_r, tolerance_pct=p.tolerance_pct)
        boards = self._boards(requirements.get("incomers.sections", ()), norm, un, (c_max, c_min, t_min, x_r),
                              (requirements["supply.short_circuit_ka"], p.minimum_level_ka))
        return Results(origin, circuits, factors, "project" if p.network_x_r else "norm", (norm.source(FACTORS), norm.source(LOOP)), boards)

    @staticmethod
    def _cable(f, norm, t_min):
        """Resistance at service and at the minimum-fault temperature, and reactance, of one cable [ohm]."""
        key = "alpha_copper" if f["material"] == "copper" else "alpha_aluminium"
        alpha = norm.value(RULES, "conductor_resistance", key)
        service = norm.value(RULES, "conductor_temperature_c", f["insulation"].lower())
        r20 = f["r_ohm_km"] / (1.0 + alpha * (service - 20.0))
        rc_max, xc = domain.cable_impedance(r20, f["x_ohm_km"], f["length_m"], f["parallel"])
        rc_min, _ = domain.cable_impedance(domain.hot_resistance_ohm_km(r20, alpha, t_min), f["x_ohm_km"], f["length_m"], f["parallel"])
        return rc_max, rc_min, xc

    def _boards(self, incomers, norm, un, factors, levels_ka):
        """Fault currents at the busbar of every board: the network and every incomer from the origin to the board."""
        c_max, c_min, t_min, x_r = factors
        by_board = {f["circuit"]: f for f in incomers}
        rn_max, xn_max = domain.network_impedance(un, c_max, levels_ka[0] * 1000.0, x_r)
        rn_min, xn_min = domain.network_impedance(un, c_min, levels_ka[1] * 1000.0, x_r)
        rows = []
        for board, f in by_board.items():
            r_max, r_min, x, current = rn_max, rn_min, 0.0, f
            while current:
                rc_max, rc_min, xc = self._cable(current, norm, t_min)
                r_max, r_min, x = r_max + rc_max, r_min + rc_min, x + xc
                current = by_board.get(current.get("fed_from", ""))
            rows.append(dict(board=board, fed_from=f.get("fed_from", ""), ik_max_a=domain.ik_a(un, c_max, r_max, xn_max + x),
                             ik_min_a=domain.ik_a(un, c_min, r_min, xn_min + x)))
        return tuple(rows)

    @staticmethod
    def _origin(p, requirements, norm, un, c_max, x_r):
        ik = requirements["supply.short_circuit_ka"] * 1000.0
        r, x = domain.network_impedance(un, c_max, ik, x_r)
        k = norm.mapping(FACTORS, "kappa_coefficients")
        motors = sum(domain.motor_contribution_a(m.power_va, un, m.locked_rotor_ratio, c_max) for m in p.motors)
        limit = norm.value(FACTORS, "motor_contribution_negligible", "max_pct_of_network_icc")
        kappa = domain.kappa(r, x, k["base"], k["gain"], k["exp_coeff"])
        return dict(ik_network_a=ik, motors_a=motors, ik_max_a=ik + motors, ik_min_a=p.minimum_level_ka * 1000.0,
                    motors_negligible=motors <= limit / 100.0 * ik, kappa=kappa, peak_a=domain.peak_a(ik + motors, kappa),
                    r_ohm=r, x_ohm=x, origin=requirements["supply.short_circuit_origin"], minimum_origin=p.minimum_origin)

    @staticmethod
    def _circuit(f, norm, un, c_max, c_min, t_min, x_r, ik_max_ka, ik_min_ka):
        rc_max, rc_min, xc = ShortCircuitModule._cable(f, norm, t_min)
        rn_max, xn_max = domain.network_impedance(un, c_max, ik_max_ka * 1000.0, x_r)
        rn_min, xn_min = domain.network_impedance(un, c_min, ik_min_ka * 1000.0, x_r)
        return dict(circuit=f["circuit"], section_mm2=f["section_mm2"], length_m=f["length_m"],
                    ik_max_end_a=domain.ik_a(un, c_max, rn_max + rc_max, xn_max + xc),
                    ik_min_end_a=domain.ik_a(un, c_min, rn_min + rc_min, xn_min + xc))

    def outputs(self, p, r):
        return [Output("short_circuit.origin", dict(r.origin), "-", "calculated"),
                Output("short_circuit.circuits", [dict(c) for c in r.circuits], "-", "calculated")] + \
            ([Output("short_circuit.boards", [dict(b) for b in r.boards], "-", "calculated")] if r.boards else [])

    def markers(self, p, r):
        w = words()
        o = r.origin
        lines = [f"| {w['circuit']} | {w['section']} | {w['length']} | {w['max']} | {w['min']} |", "|---|---|---|---|---|"]
        for c in r.circuits:
            lines.append(f"| {c['circuit']} | {compact(c['section_mm2'])} | {compact(c['length_m'])} | "
                         f"{compact(round(c['ik_max_end_a'] / 1000, 2))} | {compact(round(c['ik_min_end_a'] / 1000, 2))} |")
        xr = w["origin_project"] if r.x_r_source == "project" else w["origin_norm"]
        return {"CIRCUIT_TABLE": "\n".join(lines), "IK_NETWORK": compact(round(o["ik_network_a"] / 1000, 2)),
                "IK_MOTORS": compact(round(o["motors_a"] / 1000, 2)), "IK_MAX": compact(round(o["ik_max_a"] / 1000, 2)),
                "IK_MIN": compact(round(o["ik_min_a"] / 1000, 2)), "PEAK": compact(round(o["peak_a"] / 1000, 2)),
                "KAPPA": compact(round(o["kappa"], 3)), "C_MAX": compact(r.factors["c_max"]), "C_MIN": compact(r.factors["c_min"]),
                "TOLERANCE": compact(r.factors["tolerance_pct"]), "MIN_TEMPERATURE": compact(r.factors["min_temperature_c"]),
                "XR": compact(r.factors["x_r"]), "XR_ORIGIN": xr, "MAX_ORIGIN": o["origin"], "MIN_ORIGIN": o["minimum_origin"],
                "MOTORS_NOTE": w["motors_negligible"] if o["motors_negligible"] else w["motors_significant"],
                "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources)}

    def serialize(self, p, r):
        boards = {"boards": [dict(b) for b in r.boards]} if r.boards else {}
        return dict(origin=dict(r.origin), circuits=[dict(c) for c in r.circuits], factors=dict(r.factors), norm=list(r.sources), **boards)

    def warnings(self, p, r):
        return [] if r.origin["motors_negligible"] or not p.motors else ["the contribution of the motors is not negligible"]
