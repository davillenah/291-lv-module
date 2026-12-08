import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.transformer_fault_level import parameters
from lvharness.modules.transformer_fault_level.module import TransformerFaultLevelModule
from lvharness.shared import backup

RAW = {"uk_pct": 4, "copper_loss_w": 0, "upstream_sk_mva": 250, "voltage_tolerance_pct": 6}


def requirements(declared_ka=25):
    return {"supply.system": {"nominal_voltage_v": 400}, "supply.short_circuit_ka": declared_ka, "transformer.rating": {"rating_kva": 630}}


class DomainTest(unittest.TestCase):
    def test_reactive_when_losses_are_unknown(self):
        self.assertEqual(backup.transformer_impedance_ohm(630000, 400, 4, 0), (0.0, 0.04 * 400 ** 2 / 630000))

    def test_losses_split_the_impedance(self):
        r, x = backup.transformer_impedance_ohm(630000, 400, 4, 6500)
        self.assertAlmostEqual(math.hypot(r, x), 0.04 * 400 ** 2 / 630000)
        self.assertAlmostEqual(r, 6500 * 400 ** 2 / 630000 ** 2)

    def test_losses_above_the_impedance_are_rejected(self):
        with self.assertRaises(ValueError):
            backup.transformer_impedance_ohm(630000, 400, 1, 20000)

    def test_kt(self):
        self.assertAlmostEqual(backup.transformer_correction_factor(0.04, 1.05, 0.95, 0.6), 0.95 * 1.05 / 1.024)


class ModuleTest(unittest.TestCase):
    def test_parameters(self):
        self.assertEqual(parameters.parse(RAW).uk_pct, 4)
        with self.assertRaises(ParameterError):
            parameters.parse({**RAW, "voltage_tolerance_pct": 5})
        with self.assertRaises(ParameterError):
            parameters.parse({**RAW, "uk_pct": 0})

    def test_the_current_is_below_the_uncorrected_one_only_when_kt_is_above_one(self):
        m = TransformerFaultLevelModule()
        v = m.compute(m.parse(RAW), requirements()).values
        self.assertLess(v["kt"], 1.0)
        self.assertGreater(v["ik_a"], v["ik_uncorrected_a"])

    def test_current_from_hand_calculation(self):
        m = TransformerFaultLevelModule()
        v = m.compute(m.parse({**RAW, "upstream_sk_mva": 1e6}), requirements()).values
        z = v["kt"] * 0.04 * 400 ** 2 / 630000
        self.assertAlmostEqual(v["ik_a"], v["c"] * 400 / (math.sqrt(3) * z), delta=v["ik_a"] * 1e-3)

    def test_a_low_declared_level_is_warned(self):
        m = TransformerFaultLevelModule()
        r = m.compute(m.parse(RAW), requirements(declared_ka=5))
        self.assertEqual(len(m.warnings(None, r)), 1)
        self.assertEqual(m.warnings(None, m.compute(m.parse(RAW), requirements(declared_ka=100))), [])


if __name__ == "__main__":
    unittest.main()
