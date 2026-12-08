import unittest

from lvharness.core import installation
from lvharness.core.errors import ProjectError
from lvharness.core.registry import Manifest, Registry
from pathlib import Path

RAW = dict(supply="utility", phases=3, earthing="tn-s", voltage="low", country="XX")


def manifest(method=None, wording=None):
    return Manifest("m", "1", "m", "x:Y", Path("."), ("a.x",), (), Path("."),
                    installation={k: v for k, v in (("method", method), ("wording", wording)) if v})


class InstallationTest(unittest.TestCase):
    def test_a_project_may_leave_it_undeclared(self):
        self.assertIsNone(installation.parse(None, "commercial"))

    def test_a_declared_installation_exposes_its_dimensions(self):
        declared = installation.parse(RAW, "commercial")
        self.assertEqual((declared.supply, declared.phases, declared.earthing, declared.country), ("utility", 3, "tn-s", "XX"))

    def test_unknown_values_are_refused(self):
        with self.assertRaisesRegex(ProjectError, "earthing"):
            installation.parse(dict(RAW, earthing="floating"), "commercial")

    def test_a_missing_dimension_is_refused(self):
        raw = {k: v for k, v in RAW.items() if k != "supply"}
        with self.assertRaisesRegex(Exception, "supply"):
            installation.parse(raw, "commercial")

    def test_a_module_without_a_method_says_why(self):
        project = installation.parse(dict(RAW, phases=1), "commercial")
        reason = installation.skip_reason(manifest(method={"phases": [3]}), project, {}, "en")
        self.assertIn("phases «1»", reason)

    def test_missing_results_are_traced_to_their_module(self):
        reason = installation.skip_reason(manifest(), None, {"a.x": "design-basis"}, "es")
        self.assertIn("design-basis", reason)

    def test_wording_of_another_installation_stays_open(self):
        project = installation.parse(RAW, "commercial")
        self.assertIsNotNone(installation.wording_matter(manifest(wording={"earthing": ["tt"]}), project, "es"))
        self.assertIsNone(installation.wording_matter(manifest(wording={"earthing": ["tn-s"]}), project, "es"))

    def test_the_manifest_of_a_module_uses_known_dimensions(self):
        self.assertIsNotNone(installation.check_constraints({"method": {"nope": [1]}}))
        self.assertIsNone(installation.check_constraints({"method": {"earthing": ["tt"]}}))


if __name__ == "__main__":
    unittest.main()
