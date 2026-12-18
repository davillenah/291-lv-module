"""CHG-039: a ladder tray groups by item 5 of Table 771.16.IV, not by item 4 of a perforated tray."""
import unittest

from lvharness.knowledge.norm import NormTables
from lvharness.modules.feeder_sizing.module import FeederSizingModule
from lvharness.shared import conductors as c
from tests.unit.test_feeder_sizing import CIRCUIT, requirements

NORM = NormTables.load()


def sized(kind, circuits):
    feeder = {"circuit": CIRCUIT["id"], "section_type": "sectional", "grouped_circuits": 1, "parallel": 1, "conductor_class": 2, "neutral": True,
              "route": [{"kind": kind, "length_m": 20, "circuits": circuits}]}
    module = FeederSizingModule()
    return module.compute(module.parse({"feeders": [feeder]}), requirements([{**CIRCUIT, "ib_a": 60.0}])).feeders[0]


class LadderTest(unittest.TestCase):
    def test_item_five_gives_the_ladder_factors(self):
        self.assertEqual(c.grouping_factor(NORM, "E", 4, True, air_item="5"), 0.8)
        self.assertEqual(c.grouping_factor(NORM, "E", 4, True), 0.77)
        self.assertEqual(c.grouping_factor(NORM, "E", 14, True, air_item="5"), 0.78)

    def test_a_ladder_segment_carries_more_than_a_perforated_one(self):
        ladder, perforated = sized("tray_ladder", 6), sized("tray_perforated", 6)
        self.assertEqual((ladder["method"], ladder["factors"]["grouping"]), ("E", 0.79))
        self.assertEqual(perforated["factors"]["grouping"], 0.73)
        self.assertGreater(ladder["iz_a"] / ladder["section_mm2"], perforated["iz_a"] / perforated["section_mm2"] - 1e-9)


if __name__ == "__main__":
    unittest.main()
