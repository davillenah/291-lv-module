"""Invented example projects: what the harness can do for each is stated here."""
import shutil
import tempfile
import unittest
from pathlib import Path

from lvharness.core.pipeline import Pipeline
from lvharness.core.project import Project
from lvharness.core.registry import Registry
from lvharness.core.simulation import simulate

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
MODULES = {"design-basis", "load-schedule", "transformer-sizing", "feeder-sizing", "voltage-drop", "short-circuit",
           "protection-selectivity", "earthing-arrangement", "raceway-fill", "standby-supply", "motor-circuits", "reactive-compensation", "board-thermal", "electrification", "transformer-fault-level", "fault-thermal", "project-summary", "cable-list", "equipment-list", "special-locations", "socket-outlets", "board-incomers", "generator-fault-level", "board-documents", "technical-specification", "source-allocation"}
EXPECTED = {name: MODULES for name in ("commercial-building", "commercial-building-tt", "commercial-building-it")}  # example: modules calculated


def copy_example(name, directory):
    target = Path(directory) / name
    shutil.copytree(EXAMPLES / name, target, ignore=shutil.ignore_patterns(".lvharness", "simulations"))
    return target


def run(name, language, directory):
    pipeline = Pipeline(Project.load(copy_example(name, directory)), Registry.discover(), draw_figures=False,
                        report_language=language)
    return pipeline, pipeline.run()


class ExampleTest(unittest.TestCase):
    def test_every_example_is_listed(self):
        self.assertEqual({p.name for p in EXAMPLES.iterdir() if p.is_dir()}, set(EXPECTED))

    def test_every_example_runs_the_whole_pipeline_in_both_languages(self):
        for name, modules in EXPECTED.items():
            for language in ("es", "en"):
                with self.subTest(example=name, language=language), tempfile.TemporaryDirectory() as temp:
                    _, reports = run(name, language, temp)
                    self.assertEqual({r.module_id for r in reports}, modules)

    def test_an_example_with_invented_data_is_marked_in_its_report(self):
        with tempfile.TemporaryDirectory() as temp:
            pipeline, _ = run("commercial-building", "en", temp)
            report = (pipeline.build / "design-basis" / "report.md").read_text(encoding="utf-8")
            self.assertIn("invented", report.lower())

    def test_both_languages_publish_the_same_numbers(self):
        with tempfile.TemporaryDirectory() as temp:
            _, es = run("commercial-building", "es", temp + "/es")
            _, en = run("commercial-building", "en", temp + "/en")
            numbers = lambda reports: {o.name: o.value for r in reports for o in r.envelope.outputs if o.unit != "-" or o.name.startswith("design.")}  # noqa: E731
            self.assertEqual(numbers(es), numbers(en))

    def test_a_simulation_gets_the_next_global_number_with_both_languages(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Project.load(copy_example("commercial-building", temp))
            done = simulate(project, Registry.discover(), draw_figures=False, root=Path(temp) / "simulations")
            self.assertEqual(done.directory.name, "sim-001")
            self.assertTrue((done.directory / "es" / "LEEME.md").is_file())
            self.assertTrue((done.directory / "en" / "README.md").is_file())
            self.assertTrue((done.directory / "es" / "00_Bases_de_Diseno").is_dir())


if __name__ == "__main__":
    unittest.main()
