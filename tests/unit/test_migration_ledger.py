"""The migration ledger: every entry is classified and every destination exists."""
import re
import unittest
from pathlib import Path

from lvharness.core.storage import read_json

ROOT = Path(__file__).resolve().parents[2]
LEDGER = read_json(ROOT / "docs" / "migration" / "EPC-291-ledger.json")
STATUSES = set(LEDGER["statuses"])
IN_THIS_REPOSITORY = ("migrated", "reimplemented", "partial")


class LedgerTest(unittest.TestCase):
    def test_every_entry_is_complete(self):
        for entry in LEDGER["entries"]:
            with self.subTest(source=entry["source"]):
                self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
                self.assertIn(entry["status"], STATUSES)

    def test_a_source_appears_once(self):
        sources = [e["source"] for e in LEDGER["entries"]]
        self.assertEqual(len(sources), len(set(sources)))

    def test_what_is_here_exists_here(self):
        for entry in LEDGER["entries"]:
            if entry["status"] not in IN_THIS_REPOSITORY:
                continue
            for destination in filter(None, (d.strip() for d in entry["destination"].split(";"))):
                with self.subTest(source=entry["source"], destination=destination):
                    self.assertTrue((ROOT / destination).exists())

    def test_the_summary_adds_up(self):
        counts = {}
        for entry in LEDGER["entries"]:
            counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        self.assertEqual(counts, LEDGER["summary"])

    def test_nothing_unclassified_is_left(self):
        self.assertEqual([e["source"] for e in LEDGER["entries"] if e["note"] == "not classified: review"], [])

    def test_the_ledger_holds_no_private_data(self):
        text = (ROOT / "docs" / "migration" / "EPC-291-ledger.json").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"[A-Za-z]:[\/]", text), "no absolute path")


if __name__ == "__main__":
    unittest.main()
