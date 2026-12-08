import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.reactive_compensation import parameters
from lvharness.modules.reactive_compensation.module import ReactiveCompensationModule
from lvharness.shared import backup

STEPS = [5, 10, 12.5, 25, 50]
BOARD = {"id": "B", "demand_w": 100000.0, "reactive_var": 75000.0, "power_factor": 0.8}


class DomainTest(unittest.TestCase):
    def test_reactive_to_compensate(self):
        self.assertAlmostEqual(backup.reactive_to_compensate_kvar(100, 75, 0.95), 75 - 100 * math.tan(math.acos(0.95)))
        self.assertEqual(backup.reactive_to_compensate_kvar(100, 10, 0.95), 0.0)
        self.assertEqual(backup.reactive_to_compensate_kvar(0, 10, 0.95), 0.0)

    def test_bank(self):
        b = backup.capacitor_bank(43.0, STEPS, 4, 1.43, 400)
        self.assertEqual((b["step_kvar"], b["steps"]), (10, 5))  # 12.5 would give 3 steps, under the minimum of 4
        self.assertAlmostEqual(b["design_current_a"], 1.43 * 50000 / (math.sqrt(3) * 400))

    def test_a_small_need_takes_the_smallest_step(self):
        self.assertEqual(backup.capacitor_bank(1.0, STEPS, 4, 1.43, 400)["steps"], 1)
        self.assertEqual(backup.capacitor_bank(0, STEPS, 4, 1.43, 400)["steps"], 0)


class ModuleTest(unittest.TestCase):
    def test_target_is_optional_and_bounded(self):
        self.assertIsNone(parameters.parse({}).target_power_factor)
        with self.assertRaises(ParameterError):
            parameters.parse({"target_power_factor": 1.2})

    def test_bank_per_board_with_the_norm_default(self):
        m = ReactiveCompensationModule()
        r = m.compute(m.parse({}), {"supply.system": {"nominal_voltage_v": 400}, "loads.boards": [BOARD]})
        self.assertEqual(r.target, 0.95)
        self.assertGreater(r.banks[0]["installed_kvar"], r.banks[0]["needed_kvar"] - 1e-9)
        self.assertEqual(r.source["status"], "pending review")

    def test_a_declared_target_overrides_the_default(self):
        m = ReactiveCompensationModule()
        r = m.compute(m.parse({"target_power_factor": 0.9}), {"supply.system": {"nominal_voltage_v": 400}, "loads.boards": [BOARD]})
        self.assertEqual(r.target, 0.9)


if __name__ == "__main__":
    unittest.main()
