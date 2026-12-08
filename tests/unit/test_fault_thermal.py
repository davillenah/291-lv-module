import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.fault_thermal import parameters
from lvharness.modules.fault_thermal.module import FaultThermalModule
from lvharness.shared import backup


class DomainTest(unittest.TestCase):
    def test_kappa_exact_limits(self):
        self.assertAlmostEqual(backup.kappa_exact(1e-9, 1.0), 2.0, places=2)  # purely reactive
        self.assertLess(backup.kappa_exact(1.0, 1.0), 1.5)
        self.assertGreater(backup.kappa_exact(0.1, 1.0), backup.kappa_exact(0.3, 1.0))

    def test_kappa_is_close_to_the_approximation(self):
        approx = 1.02 + 0.98 * math.exp(-3 * 0.1)
        self.assertAlmostEqual(backup.kappa_exact(0.1, 1.0), approx, delta=0.05)

    def test_m_falls_with_the_duration(self):
        self.assertGreater(backup.heat_factor_m(1.7, 50, 0.02), backup.heat_factor_m(1.7, 50, 0.5))
        self.assertAlmostEqual(backup.heat_factor_m(1.7, 50, 1e-6), 2.0, places=2)  # limit of the formula for a vanishing duration

    def test_thermal_equivalent(self):
        self.assertAlmostEqual(backup.thermal_equivalent_a(1000, 0.5, 1.0), 1000 * math.sqrt(1.5))


ORIGIN = {"r_ohm": 0.0016, "x_ohm": 0.0092, "ik_max_a": 25000.0, "kappa": 1.75}


class ModuleTest(unittest.TestCase):
    def run_it(self, duration=0.5):
        m = FaultThermalModule()
        return m, m.compute(m.parse({"fault_duration_s": duration}), {"supply.system": {"frequency_hz": 50}, "short_circuit.origin": ORIGIN})

    def test_parameters(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"fault_duration_s": 0})
        with self.assertRaises(ParameterError):
            parameters.parse({})

    def test_peak_and_thermal_current(self):
        _, r = self.run_it()
        v = r.values
        self.assertAlmostEqual(v["peak_a"], v["kappa_exact"] * math.sqrt(2) * 25000)
        self.assertAlmostEqual(v["thermal_a"], 25000 * math.sqrt(v["m"] + 1))
        self.assertGreater(v["thermal_a"], 25000)

    def test_a_longer_fault_gives_a_larger_joule_integral(self):
        self.assertGreater(self.run_it(1.0)[1].values["joule_integral_a2s"], self.run_it(0.1)[1].values["joule_integral_a2s"])

    def test_the_exact_kappa_above_the_approximation_is_warned(self):
        m, r = self.run_it()
        self.assertEqual(m.warnings(None, r), [])
        m2 = FaultThermalModule()
        r2 = m2.compute(m2.parse({"fault_duration_s": 1}), {"supply.system": {"frequency_hz": 50}, "short_circuit.origin": {**ORIGIN, "kappa": 1.2}})
        self.assertEqual(len(m2.warnings(None, r2)), 1)


if __name__ == "__main__":
    unittest.main()
