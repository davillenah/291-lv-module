"""CHG-044: the project may set a least section for every circuit, not only lighting and sockets."""
import unittest

from lvharness.knowledge.norm import NormTables
from lvharness.shared import feeder
from lvharness.shared.feeder_inputs import Feeder

NORM = NormTables.load()
CRITERIA = {"min_section_lighting_mm2": 1.5, "min_section_sockets_mm2": 2.5, "conductor_material": "copper"}
POWER = Feeder("X", "specific_use", 10, "B2", 1, 1, 2, True, 0, "", "", "")


class MinimumTest(unittest.TestCase):
    def test_the_project_minimum_rules_every_kind(self):
        self.assertEqual(feeder.minimum_section(NORM, POWER, "power", {**CRITERIA, "min_section_any_mm2": 4}), (4, "project"))
        self.assertEqual(feeder.minimum_section(NORM, POWER, "lighting", {**CRITERIA, "min_section_any_mm2": 4}), (4, "project"))
        self.assertEqual(feeder.minimum_section(NORM, POWER, "power", CRITERIA)[1], "standard")


if __name__ == "__main__":
    unittest.main()
