"""CHG-033: the editable chapters of the specification come from the design, and the written specification is checked."""
import tempfile
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.technical_specification import domain, parameters
from tests.integration.test_examples import run

RAW = {"project": "P", "standards": ["S1"], "cable_rated_voltage": "0.6/1 kV",
       "declared": {"raceways": ["conduit", "buried"], "cable_material": "copper", "cable_insulation": "PVC"}}


class DomainTest(unittest.TestCase):
    def test_every_reference_method_has_a_raceway(self):
        self.assertEqual([domain.installation_of(m) for m in ("B2", "C", "E", "D1", "G", "Z")], ["conduit", "surface", "tray", "buried", "spaced_in_air", ""])

    def test_the_tests_follow_the_earthing_system_phases_and_rcds(self):
        self.assertIn("earth_electrode", domain.tests("TT", 3, True))
        self.assertIn("fault_loop", domain.tests("TN-C-S", 1, False))
        self.assertNotIn("phase_sequence", domain.tests("TN-S", 1, False))
        self.assertIn("insulation_monitor", domain.tests("IT", 3, False))
        self.assertNotIn("rcd", domain.tests("TN-S", 3, False))

    def test_the_written_specification_is_checked_against_the_design(self):
        declared = parameters.parse(RAW).declared
        rows = domain.checks(declared, ["conduit", "tray"], ["copper"], ["XLPE"])
        self.assertIn(("raceway", "", "tray", "fails"), rows)
        self.assertIn(("raceway", "buried", "", "unused"), rows)
        self.assertIn(("raceway", "conduit", "conduit", "ok"), rows)
        self.assertIn(("cable_insulation", "PVC", "XLPE", "fails"), rows)
        self.assertIn(("cable_material", "copper", "copper", "ok"), rows)
        self.assertEqual(domain.checks(None, ["tray"], ["copper"], ["XLPE"]), [])

    def test_a_raceway_must_be_one_of_the_kinds(self):
        with self.assertRaises(ParameterError):
            parameters.parse({**RAW, "declared": {"raceways": ["pipe"]}})
        self.assertIsNone(parameters.parse({k: v for k, v in RAW.items() if k != "declared"}).declared)


class ExampleTest(unittest.TestCase):
    def test_the_example_specification_agrees_with_its_design(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
            report = next(r for r in reports if r.module_id == "technical-specification")
            self.assertFalse([b for b in report.blockers if "specification" in b])
            values = report.envelope.values()
            self.assertTrue(all(c["state"] == "ok" for c in values["specification.checks"]))
            self.assertIn("rcd", values["specification.chapters"]["tests"])


if __name__ == "__main__":
    unittest.main()
