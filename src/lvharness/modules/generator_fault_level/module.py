"""Plugin facade of the generator fault level."""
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
from lvharness.modules.generator_fault_level import parameters
from lvharness.shared import backup

FACTORS = "short-circuit-calculation-factors"
LOOP = "conductor-resistance"


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    values: dict
    source: tuple


class GeneratorFaultLevelModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        generator = requirements["standby.generator"]
        if not generator["generator_kva"]:
            raise ParameterError("generator-fault-level: the standby supply sizes no generator")
        un = requirements["supply.system"]["nominal_voltage_v"]
        norm = NormTables.load()
        c = norm.value(LOOP, "loop_factors", "c_source_max") if p.tolerance_pct == 6 else norm.value(FACTORS, "c_max_with_10_pct_tolerance", "c_max")
        sin_phi = math.sqrt(1.0 - p.power_factor ** 2)
        k_g = backup.generator_correction_factor(un, p.rated_voltage_v, c, p.subtransient_reactance_pu, sin_phi)
        kva = generator["generator_kva"]
        initial = backup.generator_initial_current_a(un, c, kva, p.rated_voltage_v, p.subtransient_reactance_pu, p.resistance_pu, k_g)
        sustained = backup.generator_sustained_current_a(kva, p.rated_voltage_v, p.synchronous_reactance_pu)
        return Results(dict(c=c, k_g=k_g, rated_kva=kva, rated_a=kva * 1000.0 / (math.sqrt(3) * p.rated_voltage_v), initial_a=initial, sustained_a=sustained,
                            ratio=initial / sustained), (norm.source(FACTORS), norm.source(LOOP)))

    def outputs(self, p, r):
        return [Output("fault_generator.origin", dict(r.values), "A", "calculated")]

    def markers(self, p, r):
        v = r.values
        return {"RATED_KVA": compact(v["rated_kva"]), "RATED_A": compact(round(v["rated_a"], 1)), "VOLTAGE": compact(p.rated_voltage_v),
                "X2": compact(p.subtransient_reactance_pu), "XD": compact(p.synchronous_reactance_pu), "R": compact(p.resistance_pu),
                "PF": compact(p.power_factor), "C": compact(v["c"]), "KG": compact(round(v["k_g"], 4)),
                "INITIAL": compact(round(v["initial_a"] / 1000.0, 2)), "SUSTAINED": compact(round(v["sustained_a"] / 1000.0, 2)),
                "NORM_TABLES": "; ".join(f"{s['title']} ({s['status']})" for s in r.source)}

    def serialize(self, p, r):
        return dict(values=dict(r.values), norm=list(r.source))

    def warnings(self, p, r):
        v = r.values
        if v["sustained_a"] < 3.0 * v["rated_a"]:
            return [f"the sustained current {v['sustained_a']:.0f} A is below three times the rated current: protection may not trip on a sustained short circuit"]
        return []
