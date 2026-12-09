"""Fingerprints, the hidden folder and the design feedback loop."""
import tempfile
import unittest
from pathlib import Path

from lvharness.core import fingerprint
from lvharness.core.errors import FeedbackError
from lvharness.core.feedback import DesignLedger, Proposal, assign, current_value
from lvharness.core.hidden import INTERNAL, ensure_internal
from lvharness.core.project import Project
from lvharness.core.storage import read_json, write_json


class FingerprintTest(unittest.TestCase):
    def test_the_same_parts_give_the_same_fingerprint_whatever_the_order(self):
        self.assertEqual(fingerprint.of(a=1, b=[1, 2]), fingerprint.of(b=[1, 2], a=1))
        self.assertNotEqual(fingerprint.of(a=1), fingerprint.of(a=2))

    def test_a_folder_digest_follows_its_files_and_ignores_the_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            self.assertEqual(fingerprint.directory_digest(folder / "missing"), fingerprint.directory_digest(folder))
            (folder / "a.txt").write_text("one", encoding="utf-8")
            first = fingerprint.directory_digest(folder)
            (folder / "__pycache__").mkdir()
            (folder / "__pycache__" / "x.pyc").write_bytes(b"1")
            self.assertEqual(fingerprint.directory_digest(folder), first)
            (folder / "a.txt").write_text("two", encoding="utf-8")
            self.assertNotEqual(fingerprint.directory_digest(folder), first)

    def test_the_code_version_is_a_digest(self):
        self.assertRegex(fingerprint.code_version(), r"^[0-9a-f]{64}$")


class HiddenTest(unittest.TestCase):
    def test_the_internal_folder_is_created_once(self):
        with tempfile.TemporaryDirectory() as temp:
            path = ensure_internal(temp)
            self.assertEqual(path, ensure_internal(temp))
            self.assertEqual(path.name, INTERNAL)
            self.assertTrue(path.is_dir())


class FakeProject:
    def __init__(self, directory):
        self.directory = Path(directory)

    def inputs_path(self, module):
        return Project.inputs_file(self.directory, module)  # the ledger writes through Project, so the double reads the same place


class FeedbackTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = FakeProject(self.temp.name)
        write_json(self.project.inputs_path("m"), {"a": {"b": 1}})

    def test_paths(self):
        data = {"a": {"b": 1}}
        self.assertEqual(current_value(data, "a.b"), 1)
        assign(data, "a.b", 2)
        self.assertEqual(data["a"]["b"], 2)
        with self.assertRaisesRegex(FeedbackError, "unknown parameter"):
            current_value(data, "a.x")

    def test_a_proposal_that_changes_nothing_is_not_pending(self):
        ledger = DesignLedger(self.project)
        self.assertEqual(ledger.pending([("r", Proposal("m", "a.b", 1, "same"))]), [])

    def test_conflicting_requests_are_rejected(self):
        ledger = DesignLedger(self.project)
        with self.assertRaisesRegex(FeedbackError, "ask different values"):
            ledger.pending([("r1", Proposal("m", "a.b", 2, "x")), ("r2", Proposal("m", "a.b", 3, "y"))])

    def test_a_change_is_applied_and_recorded(self):
        ledger = DesignLedger(self.project)
        changes = ledger.pending([("r", Proposal("m", "a.b", 5, "need more"))])
        ledger.apply(changes, "2026-12-08")
        self.assertEqual(read_json(self.project.inputs_path("m"))["a"]["b"], 5)
        entry = read_json(self.project.directory / "decisions.json")[0]
        self.assertEqual((entry["previous"], entry["value"], entry["requested_by"]), (1, 5, "r"))

    def test_a_loop_that_asks_the_same_change_twice_does_not_converge(self):
        ledger = DesignLedger(self.project)
        change = [("r", Proposal("m", "a.b", 5, "x"))]
        ledger.apply(change, "d")
        with self.assertRaisesRegex(FeedbackError, "does not converge"):
            ledger.apply(change, "d")


if __name__ == "__main__":
    unittest.main()
