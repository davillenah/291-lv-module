"""The handoff profiles ask only for what the modules publish, and invented data is never handed over."""
import tempfile
import unittest
from pathlib import Path

from lvharness.contracts.envelope import load_envelope
from lvharness.core.errors import ContractError
from lvharness.core.handover import write_handover
from lvharness.core.pipeline import Pipeline
from lvharness.core.project import Project
from lvharness.core.registry import Registry
from lvharness.core.storage import read_json
from tests.integration.test_examples import copy_example
from tests.support import ROOT, edit_json

PROFILES = sorted((ROOT / "handoffs").glob("*.json"))


class ProfileTest(unittest.TestCase):
    def test_there_is_a_profile_for_the_drawing_harnesses(self):
        self.assertIn("cad-bim", {p.stem for p in PROFILES})

    def test_a_profile_asks_only_for_published_outputs(self):
        published = {name for registry in [Registry.discover()] for i in registry.ids() for name in registry.get(i).publishes}
        for path in PROFILES:
            with self.subTest(profile=path.name):
                profile = read_json(path)
                self.assertEqual(profile["consumer"], path.stem)
                self.assertFalse(set(profile["outputs"]) - published)


class HandoverTest(unittest.TestCase):
    def run_example(self, directory, synthetic):
        project_dir = copy_example("commercial-building", directory)
        edit_json(project_dir / "project.json", lambda d: d.update(synthetic_data=synthetic))
        Pipeline(Project.load(project_dir), Registry.discover(), draw_figures=False, report_language="es").run()
        return Project.load(project_dir)

    def test_invented_data_is_not_handed_over(self):
        with tempfile.TemporaryDirectory() as temp:
            project = self.run_example(temp, True)
            with self.assertRaisesRegex(ContractError, "invented"):
                write_handover(project, ROOT / "handoffs" / "cad-bim.json")

    def test_invented_data_is_handed_over_only_when_the_caller_declares_it_fictitious(self):
        with tempfile.TemporaryDirectory() as temp:
            project = self.run_example(temp, True)
            written = Path(write_handover(project, ROOT / "handoffs" / "cad-bim.json", allow_synthetic=True))
            self.assertTrue(written.exists())

    def test_the_profile_gives_one_valid_envelope(self):
        with tempfile.TemporaryDirectory() as temp:
            project = self.run_example(temp, False)
            written = Path(write_handover(project, ROOT / "handoffs" / "cad-bim.json"))
            names = [o.name for o in load_envelope(read_json(written)).outputs]
            self.assertEqual(sorted(names), sorted(read_json(ROOT / "handoffs" / "cad-bim.json")["outputs"]))


if __name__ == "__main__":
    unittest.main()
