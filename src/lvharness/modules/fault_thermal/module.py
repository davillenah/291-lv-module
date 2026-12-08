"""Plugin facade of the dynamic and thermal effects of the fault."""
from dataclasses import dataclass
from pathlib import Path

from lvharness.contracts.envelope import Output
from lvharness.core import language
from lvharness.core.formatting import compact
from lvharness.core.module import Module
from lvharness.core.storage import read_json
from lvharness.modules.fault_thermal import parameters
from lvharness.shared import backup

SQRT2 = 2 ** 0.5


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    values: dict


class FaultThermalModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        o = requirements["short_circuit.origin"]
        frequency = requirements["supply.system"]["frequency_hz"]
        kappa = backup.kappa_exact(o["r_ohm"], o["x_ohm"])
        ik = o["ik_max_a"]
        m = backup.heat_factor_m(kappa, frequency, p.duration_s) if 1.0 < kappa < 2.0 else 1.0
        return Results(dict(kappa_exact=kappa, kappa_approximate=o["kappa"], ik_a=ik, peak_a=kappa * SQRT2 * ik, m=m, n=1.0,
                            thermal_a=backup.thermal_equivalent_a(ik, m), duration_s=p.duration_s, frequency_hz=frequency,
                            joule_integral_a2s=backup.thermal_equivalent_a(ik, m) ** 2 * p.duration_s))

    def outputs(self, p, r):
        return [Output("fault_thermal.origin", dict(r.values), "A", "calculated")]

    def markers(self, p, r):
        v = r.values
        return {"DURATION": compact(v["duration_s"]), "FREQUENCY": compact(v["frequency_hz"]), "IK": compact(round(v["ik_a"] / 1000.0, 2)),
                "KAPPA_EXACT": compact(round(v["kappa_exact"], 3)), "KAPPA_APPROX": compact(round(v["kappa_approximate"], 3)),
                "PEAK": compact(round(v["peak_a"] / 1000.0, 2)), "M": compact(round(v["m"], 3)),
                "THERMAL": compact(round(v["thermal_a"] / 1000.0, 2)), "JOULE": compact(round(v["joule_integral_a2s"] / 1e6, 2))}

    def serialize(self, p, r):
        return dict(r.values)

    def warnings(self, p, r):
        v = r.values
        if v["kappa_exact"] > v["kappa_approximate"] + 0.02:
            return [f"the exact peak factor {v['kappa_exact']:.3f} is above the approximate one {v['kappa_approximate']:.3f} used for the peak of the short-circuit report"]
        return []
