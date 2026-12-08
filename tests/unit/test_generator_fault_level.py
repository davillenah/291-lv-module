import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.generator_fault_level import parameters
from lvharness.modules.generator_fault_level.module import GeneratorFaultLevelModule
from lvharness.shared import backup

RAW = {"rated_voltage_v": 400, "subtransient_reactance_pu": 0.14, "synchronous_reactance_pu": 2.0, "resistance_pu": 0.02, "power_factor": 0.8,
       "voltage_tolerance_pct": 6}
REQ = {"supply.system": {"nominal_voltage_v": 400}, "standby.generator": {"generator_kva": 100.0}}


class DomainTest(unittest.TestCase):
    def test_k_g(self):
        self.assertAlmostEqual(backup.generator_correction_factor(400, 400, 1.05, 0.14, 0.6), 1.05 / (1 + 0.14 * 0.6))

    def test_initial_current_from_the_per_unit_impedance(self):
        i = backup.generator_initial_current_a(400, 1.05, 100, 400, 0.14, 0.0, 1.0)
        self.assertAlmostEqual(i, 1.05 * 400 / (math.sqrt(3) * 0.14 * 400 ** 2 / 100000))

    def test_sustained_current(self):
        self.assertAlmostEqual(backup.generator_sustained_current_a(100, 400, 2.0), 100000 / (math.sqrt(3) * 400) / 2.0)


class ModuleTest(unittest.TestCase):
    def test_parameters(self):
        self.assertEqual(parameters.parse(RAW).tolerance_pct, 6)
        for change in ({"synchronous_reactance_pu": 0.1}, {"voltage_tolerance_pct": 5}, {"power_factor": 1.5}):
            with self.assertRaises(ParameterError):
                parameters.parse({**RAW, **change})

    def test_the_initial_current_is_far_above_the_sustained_one(self):
        m = GeneratorFaultLevelModule()
        r = m.compute(m.parse(RAW), REQ)
        self.assertGreater(r.values["initial_a"], 3 * r.values["sustained_a"])

    def test_a_weak_sustained_current_is_warned(self):
        m = GeneratorFaultLevelModule()
        self.assertEqual(len(m.warnings(None, m.compute(m.parse(RAW), REQ))), 1)
        strong = m.compute(m.parse({**RAW, "synchronous_reactance_pu": 0.14}), REQ)
        self.assertEqual(m.warnings(None, strong), [])

    def test_without_a_generator_the_module_is_rejected(self):
        m = GeneratorFaultLevelModule()
        with self.assertRaisesRegex(ParameterError, "no generator"):
            m.compute(m.parse(RAW), {**REQ, "standby.generator": {"generator_kva": 0.0}})


if __name__ == "__main__":
    unittest.main()
