import copy
import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.load_schedule import domain, parameters
from lvharness.modules.load_schedule.module import LoadScheduleModule
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "load-schedule.json")
BASIS = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "design-basis.json")
REQUIREMENTS = {"supply.system": {"nominal_voltage_v": 400, "phase_voltage_v": 230, "phases": 3},
                "design.criteria": {"board_spare_pct": BASIS["criteria"]["board_spare_pct"]}}


class DomainTest(unittest.TestCase):
    def test_currents(self):
        self.assertAlmostEqual(domain.circuit_current_a(10000, 3, 400, 0.8), 10000 / (math.sqrt(3) * 400 * 0.8))
        self.assertAlmostEqual(domain.circuit_current_a(2300, 1, 230, 0.8), 12.5)

    def test_demand_adds_active_and_reactive_power(self):
        d = domain.board_demand([(10000, 0.8, 1.0), (20000, 1.0, 0.5)], 0.8, 400)
        self.assertAlmostEqual(d["demand_w"], 0.8 * 20000)
        self.assertAlmostEqual(d["reactive_var"], 0.8 * 7500)
        self.assertAlmostEqual(d["demand_va"], math.hypot(16000, 6000))
        self.assertAlmostEqual(d["current_a"], d["demand_va"] / (math.sqrt(3) * 400))
        self.assertEqual(d["installed_w"], 30000)

    def test_a_three_phase_circuit_loads_a_third_on_each_phase(self):
        self.assertEqual(domain.assign_phases([("A", 9.0, 3, "")])["A"], [3.0, 3.0, 3.0])

    def test_single_phase_circuits_go_to_the_least_loaded_phase(self):
        split = domain.assign_phases([("A", 10, 1, ""), ("B", 8, 1, ""), ("C", 7, 1, ""), ("D", 5, 1, "")])
        totals = [sum(v[i] for v in split.values()) for i in range(3)]
        self.assertEqual(sorted(totals), [8, 10, 12])

    def test_an_assigned_phase_is_kept(self):
        self.assertEqual(domain.assign_phases([("A", 4, 1, "T")])["A"], [0, 0, 4])

    def test_unbalance(self):
        self.assertEqual(domain.unbalance_pct([10, 10, 10]), 0)
        self.assertAlmostEqual(domain.unbalance_pct([10, 8, 5]), 50)
        self.assertEqual(domain.unbalance_pct([0, 0, 0]), 0)

    def test_required_power_adds_the_spare(self):
        self.assertAlmostEqual(domain.required_kva(100, 20), 120)


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        p = parameters.parse(RAW)
        self.assertEqual([b.id for b in p.boards], ["TG", "TS1"])

    def test_a_missing_value_is_rejected(self):
        raw = copy.deepcopy(RAW)
        del raw["boards"][0]["circuits"][0]["power_factor"]
        with self.assertRaisesRegex(ParameterError, "power_factor"):
            parameters.parse(raw)

    def test_ranges_are_checked(self):
        for path, value in ((("main_simultaneity",), 1.5), (("boards", 0, "simultaneity"), 0), (("boards", 0, "circuits", 0, "power_factor"), 1.2),
                            (("boards", 0, "circuits", 0, "phases"), 2), (("boards", 0, "circuits", 0, "kind"), "x"),
                            (("boards", 0, "circuits", 2, "phase"), "R")):
            raw = copy.deepcopy(RAW)
            target = raw
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_identifiers_are_unique(self):
        raw = copy.deepcopy(RAW)
        raw["boards"][0]["circuits"][1]["id"] = raw["boards"][0]["circuits"][0]["id"]
        with self.assertRaisesRegex(ParameterError, "unique"):
            parameters.parse(raw)


class ModuleTest(unittest.TestCase):
    def setUp(self):
        self.module = LoadScheduleModule()
        self.parameters = self.module.parse(RAW)
        self.results = self.module.compute(self.parameters, REQUIREMENTS)

    def test_the_total_is_the_sum_of_the_boards_times_the_simultaneity(self):
        expected = RAW["main_simultaneity"] * sum(b["demand_kva"] for b in self.results.boards)
        self.assertAlmostEqual(self.results.total_demand_kva, expected)
        self.assertAlmostEqual(self.results.total_required_kva, expected * (1 + BASIS["criteria"]["board_spare_pct"] / 100))

    def test_the_norm_limit_comes_from_the_extracted_data(self):
        self.assertEqual(self.results.limit_pct, 30.0)
        self.assertEqual(self.results.source["status"], "pending review")

    def test_outputs_and_markers(self):
        names = [o.name for o in self.module.outputs(self.parameters, self.results)]
        self.assertEqual(names, ["loads.circuits", "loads.boards", "loads.total_demand_kva", "loads.total_required_kva"])
        markers = self.module.markers(self.parameters, self.results)
        self.assertIn("TG-1", markers["CIRCUIT_TABLES"])

    def test_a_single_phase_supply_has_no_phase_balance(self):
        requirements = copy.deepcopy(REQUIREMENTS)
        requirements["supply.system"]["phases"] = 1
        results = self.module.compute(self.parameters, requirements)
        self.assertTrue(all("unbalance_pct" not in b for b in results.boards))


if __name__ == "__main__":
    unittest.main()
