import copy
import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.standby_supply import parameters
from lvharness.modules.standby_supply.module import StandbySupplyModule
from lvharness.shared import backup
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "standby-supply.json")
SERIES = [20, 30, 40, 50, 60, 80, 100]
MULTIPLES = {"dol": 6.0, "star_delta": 2.0, "": 1.0}
LOADS = [{"id": c, "demand_kva": k, "power_w": k * 900, "utilization": 1.0, "ib_a": k * 1.4} for c, k in (("A", 10.0), ("B", 6.0), ("C", 5.0))]


class BackupTest(unittest.TestCase):
    def test_first_at_least(self):
        self.assertEqual(backup.first_at_least(SERIES, 31), 40)
        self.assertEqual(backup.first_at_least(SERIES, 500), 100)

    def test_the_worst_motor_start_sizes_the_generator(self):
        g = backup.generator([("A", 10, "dol"), ("B", 6, "star_delta"), ("C", 5, "")], MULTIPLES, 0.8, 2.0, SERIES, 400)
        self.assertEqual(g["running_kva"], 21)
        self.assertEqual((g["starting_kva"], g["motor"]), (21 - 10 + 60, "A"))
        self.assertEqual(g["generator_kva"], 40)  # 71 / 2 = 35.5
        self.assertAlmostEqual(g["current_a"], 40000 / (math.sqrt(3) * 400))

    def test_without_loads_there_is_no_generator(self):
        self.assertEqual(backup.generator([], MULTIPLES, 0.8, 2.0, SERIES, 400)["generator_kva"], 0.0)

    def test_ups_and_battery(self):
        u = backup.ups(6.0, 5.4, 30, 0.25, 0.92, 0.8, [1, 2, 6, 10])
        self.assertEqual(u["ups_kva"], 10)
        self.assertAlmostEqual(u["battery_kwh"], 5.4 * 0.5 / (0.92 * 0.8))
        self.assertEqual(backup.ups(0, 0, 30, 0.25, 0.92, 0.8, [1])["ups_kva"], 0.0)


class ModuleTest(unittest.TestCase):
    def requirements(self):
        return {"supply.system": {"nominal_voltage_v": 400}, "loads.circuits": copy.deepcopy(LOADS)}

    def test_the_example_is_valid(self):
        self.assertEqual(len(parameters.parse(RAW).essential), 3)

    def test_something_must_be_declared_and_the_autonomy_is_required(self):
        with self.assertRaisesRegex(ParameterError, "at least one"):
            parameters.parse({"essential": [], "ups_circuits": [], "autonomy_min": 10})
        with self.assertRaisesRegex(ParameterError, "autonomy_min"):
            parameters.parse({"essential": [{"circuit": "A"}]})

    def test_topology_is_checked(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"essential": [{"circuit": "A", "topology": "x"}], "autonomy_min": 1})

    def test_results_from_the_norm_data(self):
        module = StandbySupplyModule()
        r = module.compute(module.parse({"essential": [{"circuit": "A", "topology": "dol"}, {"circuit": "B"}], "ups_circuits": ["C"], "autonomy_min": 15}),
                           self.requirements())
        self.assertEqual(r.source["status"], "pending review")
        self.assertGreaterEqual(r.generator["generator_kva"], 16 / 0.8)
        self.assertGreaterEqual(r.ups["ups_kva"], 5 * 1.25)
        self.assertEqual([o.name for o in module.outputs(None, r)], ["standby.generator", "standby.ups", "standby.transfer_current_a"])

    def test_an_unknown_circuit_is_rejected(self):
        module = StandbySupplyModule()
        with self.assertRaisesRegex(ParameterError, "no circuit"):
            module.compute(module.parse({"essential": [{"circuit": "Z"}], "autonomy_min": 1}), self.requirements())


if __name__ == "__main__":
    unittest.main()
