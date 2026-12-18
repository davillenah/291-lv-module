"""CHG-027: residual-current devices by load kind, a residual-current device feeding several breakers, the phase the
balance gives every single-phase circuit."""
import tempfile
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.design_basis import parameters as basis
from lvharness.modules.protection_selectivity import domain
from tests.integration.test_examples import run


class RuleTest(unittest.TestCase):
    def test_sensitivity_and_type_are_both_needed(self):
        rule = {"sensitivity_ma": 300, "type": "B"}
        self.assertTrue(domain.residual_ok(30, "B", rule))
        self.assertFalse(domain.residual_ok(30, "A", rule))
        self.assertFalse(domain.residual_ok(500, "B", rule))
        self.assertFalse(domain.residual_ok(30, "", {"sensitivity_ma": 30, "type": "AC"}))
        self.assertTrue(domain.residual_ok(30, "F", {"sensitivity_ma": 30, "type": "A"}))

    def test_an_rccb_carries_what_it_feeds_or_what_is_above_it(self):
        self.assertTrue(domain.rccb_rating_ok(63, [16, 20], None))
        self.assertFalse(domain.rccb_rating_ok(40, [25, 25], None))
        self.assertTrue(domain.rccb_rating_ok(40, [25, 25], 40))

    def test_a_rule_names_a_load_kind_and_a_type(self):
        def criteria(rules):
            from lvharness.core.parameters import ParameterReader
            return basis._rcd_by_kind(ParameterReader({"rcd_by_kind": rules}, "design-basis.criteria"))
        self.assertEqual(criteria({"motor": {"sensitivity_ma": 300, "type": "B"}}), {"motor": {"sensitivity_ma": 300, "type": "B"}})
        with self.assertRaises(ParameterError):
            criteria({"drives": {"sensitivity_ma": 300, "type": "B"}})
        with self.assertRaises(ParameterError):
            criteria({"motor": {"sensitivity_ma": 300, "type": "S"}})


class ExampleTest(unittest.TestCase):
    def test_the_example_groups_two_circuits_under_one_rccb_and_balances_the_phases(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
            values = {r.module_id: r.envelope.values() for r in reports}
            devices = {d["id"]: d for d in values["protection-selectivity"]["protection.devices"]}
            self.assertTrue(devices["ID-TS1"]["rating_ok"])
            self.assertEqual(devices["Q-TS1-1"]["residual"]["device"], "ID-TS1")
            self.assertTrue(all(d.get("residual", {"ok": True})["ok"] for d in devices.values()))
            self.assertEqual(devices["Q-TG-4"]["residual"]["required_type"], "B")
            circuits = values["load-schedule"]["loads.circuits"]
            self.assertTrue(all(c["phase"] in ("R", "S", "T") for c in circuits if c["phases"] == 1))


if __name__ == "__main__":
    unittest.main()
