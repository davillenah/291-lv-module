import math
import unittest

from lvharness.core.storage import read_json
from lvharness.modules.voltage_drop import domain
from lvharness.modules.voltage_drop.module import VoltageDropModule
from tests.support import ROOT

BASIS = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "design-basis.json")
SYSTEM = {"nominal_voltage_v": 400, "phase_voltage_v": 230}
FEEDER = {"circuit": "X", "kind": "power", "section_type": "sectional", "phases": 3, "ib_a": 50.0, "length_m": 100.0, "section_mm2": 16,
          "material": "copper", "insulation": "XLPE", "r_ohm_km": 1.5, "x_ohm_km": 0.08, "parallel": 1}


class DomainTest(unittest.TestCase):
    def test_three_phase_drop(self):
        expected = math.sqrt(3) * 50 * 0.1 * (1.5 * 0.8 + 0.08 * 0.6)
        self.assertAlmostEqual(domain.drop_v(50, 100, 1.5, 0.08, 0.8, 3), expected)

    def test_single_phase_drop_uses_the_loop(self):
        self.assertAlmostEqual(domain.drop_v(10, 50, 2, 0, 1.0, 1), 2 * 10 * 0.05 * 2)

    def test_parallel_cables_share_the_current(self):
        self.assertAlmostEqual(domain.drop_v(50, 100, 1.5, 0.08, 0.8, 3, parallel=2), domain.drop_v(50, 100, 1.5, 0.08, 0.8, 3) / 2)

    def test_percentages_use_the_right_voltage(self):
        self.assertAlmostEqual(domain.drop_pct(4, 3, 400, 230), 1.0)
        self.assertAlmostEqual(domain.drop_pct(4, 1, 400, 230), 100 * 4 / 230)

    def test_the_limit_depends_on_the_kind_of_circuit(self):
        criteria = BASIS["criteria"]
        self.assertEqual(domain.limit_pct("motor", "specific_use", criteria), criteria["vd_motors_pct"])
        self.assertEqual(domain.limit_pct("power", "sectional", criteria), criteria["vd_sectional_pct"])
        self.assertEqual(domain.limit_pct("lighting", "final_lighting", criteria), criteria["vd_lighting_sockets_pct"])


class ModuleTest(unittest.TestCase):
    def run_one(self, **change):
        module = VoltageDropModule()
        requirements = {"supply.system": SYSTEM, "design.criteria": BASIS["criteria"],
                        "loads.circuits": [{"id": "X", "power_factor": 0.8}], "feeders.sections": [{**FEEDER, **change}]}
        return module, module.compute(module.parse({}), requirements)

    def test_a_circuit_within_the_limit_complies(self):
        _, r = self.run_one(length_m=10)
        self.assertTrue(r.circuits[0]["complies"])
        self.assertEqual(r.worst_pct, r.circuits[0]["drop_pct"])

    def test_a_failing_circuit_says_the_section_it_needs_and_blocks(self):
        module, r = self.run_one(length_m=400)
        row = r.circuits[0]
        self.assertFalse(row["complies"])
        self.assertGreater(row["needed_mm2"], 16)
        self.assertEqual(len(module.blockers(None, r)), 1)

    def test_outputs(self):
        module, r = self.run_one()
        self.assertEqual([o.name for o in module.outputs(None, r)], ["voltage_drop.circuits", "voltage_drop.worst_pct"])


if __name__ == "__main__":
    unittest.main()
