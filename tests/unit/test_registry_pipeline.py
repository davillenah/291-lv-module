import json
import tempfile
import unittest
from pathlib import Path

from lvharness.core.errors import DependencyError, ManifestError
from lvharness.core.pipeline import execution_order
from lvharness.core.registry import Manifest, Registry, load_manifest
from tests.support import MODULES


def manifest(module_id, requires=(), publishes=()):
    return Manifest(module_id, "1", module_id, "x:Y", Path("."), tuple(requires), tuple(publishes), Path("."))


class ExecutionOrderTest(unittest.TestCase):
    def test_publisher_runs_first(self):
        ordered = execution_order([manifest("b", requires=["a.x"]), manifest("a", publishes=["a.x"])])
        self.assertEqual([m.id for m in ordered], ["a", "b"])

    def test_imported_value_satisfies_a_requirement(self):
        self.assertEqual(len(execution_order([manifest("b", requires=["z.x"])], {"z.x"})), 1)

    def test_unsatisfied_requirement(self):
        with self.assertRaisesRegex(DependencyError, "nobody"):
            execution_order([manifest("b", requires=["a.x"])])

    def test_cycle(self):
        with self.assertRaisesRegex(DependencyError, "circular"):
            execution_order([manifest("a", ["b.x"], ["a.x"]), manifest("b", ["a.x"], ["b.x"])])

    def test_two_publishers(self):
        with self.assertRaisesRegex(DependencyError, "two modules"):
            execution_order([manifest("a", publishes=["a.x"]), manifest("b", publishes=["a.x"])])


class RegistryTest(unittest.TestCase):
    def test_discovers_builtin_modules(self):
        self.assertEqual(Registry.discover().ids(), sorted(MODULES))

    def test_every_builtin_module_can_be_created(self):
        registry = Registry.discover()
        for module_id in registry.ids():
            self.assertIsNotNone(registry.get(module_id).create())

    def test_unknown_and_duplicated_ids(self):
        registry = Registry()
        registry.register(manifest("a"))
        with self.assertRaises(ManifestError):
            registry.register(manifest("a"))
        with self.assertRaises(ManifestError):
            registry.get("missing")

    def test_incomplete_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text(json.dumps({"id": "x"}), encoding="utf-8")
            with self.assertRaisesRegex(ManifestError, "missing keys"):
                load_manifest(path)

    def test_entry_point_must_be_a_module(self):
        bad = Manifest("a", "1", "a", "pathlib:Path", Path("."), (), (), Path("."))
        with self.assertRaisesRegex(ManifestError, "not a Module"):
            bad.create()


if __name__ == "__main__":
    unittest.main()
