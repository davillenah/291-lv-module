"""Plugin facade of the transformer fault level."""
import math
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.errors import ParameterError
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.transformer_fault_level import parameters
from lvharness.shared import backup

FACTORS = "short-circuit-calculation-factors"
LOOP = "conductor-resistance"
SQRT3 = math.sqrt(3.0)


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    values: dict
    declared_ka: float
    source: tuple


class TransformerFaultLevelModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        un = requirements["supply.system"]["nominal_voltage_v"]
        rating_va = requirements["transformer.rating"]["rating_kva"] * 1000.0
        norm = NormTables.load()
        c = norm.value(LOOP, "loop_factors", "c_source_max") if p.tolerance_pct == 6 else norm.value(FACTORS, "c_max_with_10_pct_tolerance", "c_max")
        kt_table = norm.mapping(FACTORS, "kt_coefficients")
        try:
            r_t, x_t = backup.transformer_impedance_ohm(rating_va, un, p.uk_pct, p.copper_loss_w)
        except ValueError as error:
            raise ParameterError(f"transformer-fault-level: {error}") from error
        x_pu = x_t * rating_va / un ** 2
        kt = backup.transformer_correction_factor(x_pu, c, kt_table["k"], kt_table["x_coeff"])
        z_q = c * un ** 2 / (p.upstream_sk_mva * 1e6)
        xr = norm.value(FACTORS, "network_xr_default", "xr")
        r_q, x_q = z_q / math.sqrt(1 + xr ** 2), z_q * xr / math.sqrt(1 + xr ** 2)
        z = math.hypot(r_q + kt * r_t, x_q + kt * x_t)
        z_uncorrected = math.hypot(r_q + r_t, x_q + x_t)
        values = dict(c=c, kt=kt, r_t_ohm=r_t, x_t_ohm=x_t, ik_a=c * un / (SQRT3 * z), ik_uncorrected_a=c * un / (SQRT3 * z_uncorrected),
                      rated_current_a=rating_va / (SQRT3 * un), tolerance_pct=p.tolerance_pct, uk_pct=p.uk_pct, upstream_sk_mva=p.upstream_sk_mva)
        return Results(values, requirements["supply.short_circuit_ka"], (norm.source(FACTORS), norm.source(LOOP)))

    def outputs(self, p, r):
        return [Output("fault_transformer.origin", dict(r.values), "A", "calculated")]

    def markers(self, p, r):
        v = r.values
        covered = r.declared_ka * 1000.0 >= v["ik_a"]
        w = words()
        return {"UK": compact(v["uk_pct"]), "SK": compact(v["upstream_sk_mva"]), "C": compact(v["c"]), "KT": compact(round(v["kt"], 4)),
                "ZT_R": compact(round(v["r_t_ohm"] * 1000, 3)), "ZT_X": compact(round(v["x_t_ohm"] * 1000, 3)),
                "IK": compact(round(v["ik_a"] / 1000.0, 2)), "IK_UNCORRECTED": compact(round(v["ik_uncorrected_a"] / 1000.0, 2)),
                "RATED_CURRENT": compact(round(v["rated_current_a"], 1)), "DECLARED": compact(r.declared_ka),
                "VERDICT": w["covered"] if covered else w["not_covered"],
                "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.source)}

    def serialize(self, p, r):
        return dict(values=dict(r.values), declared_ka=r.declared_ka, norm=list(r.source))

    def warnings(self, p, r):
        if r.declared_ka * 1000.0 < r.values["ik_a"]:
            return [f"the declared level {r.declared_ka:g} kA is below the {r.values['ik_a'] / 1000.0:.2f} kA the transformer can give"]
        return []
