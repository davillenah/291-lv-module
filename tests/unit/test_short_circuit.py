import copy
import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.short_circuit import domain, parameters
from lvharness.modules.short_circuit.module import ShortCircuitModule
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "commercial-building" / "inputs"
RAW = read_json(EXAMPLE / "short-circuit.json")
FEEDER = {"circuit": "TG-4", "section_mm2": 16, "length_m": 50, "material": "copper", "insulation": "XLPE", "parallel": 1,
          "r_ohm_km": 1.15 * (1 + 0.00393 * 70), "x_ohm_km": 0.08}
REQUIREMENTS = {"supply.system": {"nominal_voltage_v": 400}, "supply.short_circuit_ka": 25, "supply.short_circuit_origin": "declared",
                "feeders.sections": [FEEDER]}


class DomainTest(unittest.TestCase):
    def test_a_network_impedance_gives_back_its_current(self):
        r, x = domain.network_impedance(400, 1.05, 25000, 10)
        self.assertAlmostEqual(domain.ik_a(400, 1.05, r, x), 25000)
        self.assertAlmostEqual(x / r, 10)

    def test_the_cable_lowers_the_current(self):
        r, x = domain.network_impedance(400, 1.05, 25000, 10)
        rc, xc = domain.cable_impedance(1.15, 0.08, 50)
        self.assertLess(domain.ik_a(400, 1.05, r + rc, x + xc), 25000)

    def test_parallel_cables_halve_the_impedance(self):
        self.assertEqual(domain.cable_impedance(1.0, 0.1, 100, 2)[0], 0.05)
        self.assertAlmostEqual(domain.cable_impedance(1.0, 0.1, 100, 2)[1], 0.005)

    def test_motor_contribution(self):
        self.assertAlmostEqual(domain.motor_contribution_a(10000, 400, 6, 1.05), 1.05 * 6 * 10000 / (math.sqrt(3) * 400))

    def test_kappa_and_peak(self):
        self.assertEqual(domain.kappa(0, 0.1, 1.02, 0.98, -3), 1.02 + 0.98)
        self.assertEqual(domain.kappa(1, 0, 1.02, 0.98, -3), 1.02)
        self.assertAlmostEqual(domain.peak_a(1000, 1.5), 1.5 * math.sqrt(2) * 1000)

    def test_hot_resistance(self):
        self.assertAlmostEqual(domain.hot_resistance_ohm_km(2.0, 0.004, 70), 2.0 * 1.2)


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        self.assertEqual(parameters.parse(RAW).motors[0].circuit, "TG-4")

    def test_the_minimum_level_needs_its_origin(self):
        raw = copy.deepcopy(RAW)
        del raw["minimum_origin"]
        with self.assertRaisesRegex(ParameterError, "minimum_origin"):
            parameters.parse(raw)

    def test_the_tolerance_is_checked(self):
        with self.assertRaises(ParameterError):
            parameters.parse({**RAW, "voltage_tolerance_pct": 8})


class ModuleTest(unittest.TestCase):
    def setUp(self):
        self.module = ShortCircuitModule()
        self.results = self.module.compute(self.module.parse({**RAW, "motors": [], "network_x_r": 0}), REQUIREMENTS)

    def test_the_origin_is_the_declared_level(self):
        self.assertEqual(self.results.origin["ik_max_a"], 25000)
        self.assertEqual(self.results.origin["ik_min_a"], 12000)

    def test_the_current_at_the_end_is_below_the_origin_and_the_minimum_below_the_maximum(self):
        c = self.results.circuits[0]
        self.assertLess(c["ik_max_end_a"], 25000)
        self.assertLess(c["ik_min_end_a"], c["ik_max_end_a"])

    def test_the_ten_percent_tolerance_uses_a_larger_voltage_factor(self):
        r = self.module.compute(self.module.parse({**RAW, "voltage_tolerance_pct": 10}), REQUIREMENTS)
        self.assertEqual((self.results.factors["c_max"], r.factors["c_max"]), (1.05, 1.1))

    def test_motors_add_to_the_origin_current(self):
        r = self.module.compute(self.module.parse(RAW), REQUIREMENTS)
        self.assertGreater(r.origin["ik_max_a"], 25000)

    def test_a_motor_on_an_unknown_circuit_is_rejected(self):
        raw = copy.deepcopy(RAW)
        raw["motors"][0]["circuit"] = "Z"
        with self.assertRaisesRegex(ParameterError, "no circuit"):
            self.module.compute(self.module.parse(raw), REQUIREMENTS)

    def test_the_network_ratio_defaults_to_the_norm_and_says_so(self):
        self.assertEqual(self.results.x_r_source, "norm")
        r = self.module.compute(self.module.parse({**RAW, "network_x_r": 5}), REQUIREMENTS)
        self.assertEqual((r.x_r_source, r.factors["x_r"]), ("project", 5))


if __name__ == "__main__":
    unittest.main()
