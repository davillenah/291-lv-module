"""Data extracted from standards: structure, language and status of every table."""
import re
import unittest
from pathlib import Path

from lvharness.knowledge.standards import Standards

ROOT = Path(__file__).resolve().parents[2] / "knowledge" / "standards"
SPANISH = re.compile(r"[áéíóúñ¿¡]")
UNITS = ("mm²", "°C", "K·m/W")


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings(v)


class StandardsDataTest(unittest.TestCase):
    def setUp(self):
        self.standards = Standards(ROOT)

    def test_there_are_standards_and_tables(self):
        self.assertIn("aea-90364", self.standards.names())
        self.assertGreater(len(self.standards.tables("aea-90364")), 40)

    def test_every_table_is_well_formed_and_pending_review(self):
        for name in self.standards.names():
            for table in self.standards.tables(name):
                with self.subTest(table=table["id"]):
                    self.assertEqual(table["status"], "pending review")
                    self.assertTrue(table["source"]["file"])
                    self.assertTrue(table["keywords"])
                    for grid in table["grids"]:
                        width = len(grid["columns"])
                        for row in grid["rows"]:
                            self.assertEqual(len(row), width, grid["name"])

    def test_table_ids_match_file_names(self):
        for path in (ROOT / "aea-90364" / "tables").glob("*.json"):
            self.assertEqual(self.standards.table("aea-90364", path.stem)["id"], path.stem)

    def test_everything_is_in_english(self):
        for name in self.standards.names():
            for table in self.standards.tables(name):
                for text in strings(table):
                    cleaned = text
                    for unit in UNITS:
                        cleaned = cleaned.replace(unit, "")
                    self.assertIsNone(SPANISH.search(cleaned), f"{table['id']}: {text}")

    def test_known_values(self):
        grid = {g["name"]: g for g in self.standards.table("aea-90364", "771-16-I-admissible-current")["grids"]}
        self.assertEqual(grid["pvc_copper"]["rows"][0], [1.5, 15, 14])
        limits = dict(self.standards.table("aea-90364", "771-19-voltage-drop-data")["grids"][4]["rows"])
        self.assertEqual(limits["sectional"], 1.0)

    def test_search_finds_a_table(self):
        found = self.standards.search(["voltage", "drop"])
        self.assertTrue(any(t["id"] == "771-19-voltage-drop-data" for _, t in found))


if __name__ == "__main__":
    unittest.main()
