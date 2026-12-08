import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.project_summary import parameters
from lvharness.modules.project_summary.module import ProjectSummaryModule

REQ = {"supply.system": {"nominal_voltage_v": 400, "phases": 3, "frequency_hz": 50, "earthing_system": "TN-S"},
       "loads.total_demand_kva": 30.0, "loads.total_required_kva": 36.0, "transformer.rating": {"rating_kva": 50, "loading_pct": 60.0},
       "feeders.sections": [{"section_mm2": 2.5}, {"section_mm2": 16}], "voltage_drop.worst_pct": 2.5,
       "short_circuit.origin": {"ik_max_a": 25000.0, "ik_min_a": 12000.0}, "protection.devices": [{"id": "a"}, {"id": "b"}, {"id": "c"}],
       "earthing.checks": [{"complies": True}, {"complies": False}]}


class ParametersTest(unittest.TestCase):
    def test_observations_are_optional_and_at_most_three(self):
        self.assertEqual(parameters.parse({}).observations, ())
        self.assertEqual(len(parameters.parse({"observations": ["a", "b", "c"]}).observations), 3)
        with self.assertRaises(ParameterError):
            parameters.parse({"observations": ["a", "b", "c", "d"]})

    def test_an_observation_is_a_short_plain_text(self):
        for bad in ("", "x" * 201, "@@MARK@@", 5):
            with self.assertRaises(ParameterError):
                parameters.parse({"observations": [bad]})


class ModuleTest(unittest.TestCase):
    def test_facts_are_only_read_from_the_other_modules(self):
        m = ProjectSummaryModule()
        f = m.compute(m.parse({}), REQ).facts
        self.assertEqual((f["circuits"], f["section_min_mm2"], f["section_max_mm2"], f["devices"], f["checks_ok"], f["checks"]), (2, 2.5, 16, 3, 1, 2))
        self.assertEqual(f["ik_max_ka"], 25.0)

    def test_the_table_and_the_observations(self):
        m = ProjectSummaryModule()
        p = m.parse({"observations": ["one"]})
        markers = m.markers(p, m.compute(p, REQ))
        self.assertIn("1 / 2", markers["SUMMARY_TABLE"])
        self.assertEqual(markers["OBSERVATIONS"], "1. one")

    def test_without_observations_the_report_says_so(self):
        m = ProjectSummaryModule()
        self.assertTrue(m.markers(m.parse({}), m.compute(m.parse({}), REQ))["OBSERVATIONS"])


if __name__ == "__main__":
    unittest.main()
