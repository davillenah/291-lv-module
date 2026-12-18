"""CHG-024: more than nine circuits on a tray no longer stops the sizing; a feeder no section satisfies blocks alone."""
import unittest

from lvharness.knowledge.norm import NormTables
from lvharness.modules.feeder_sizing.module import FeederSizingModule
from lvharness.shared import conductors as c
from tests.unit.test_feeder_sizing import CIRCUIT, requirements

NORM = NormTables.load()


def feeder(circuit, grouped):
    return {"circuit": circuit, "section_type": "sectional", "grouped_circuits": grouped, "parallel": 1, "conductor_class": 2,
            "neutral": True, "route": [{"kind": "tray_perforated", "length_m": 20, "circuits": grouped}]}


class CrowdedTrayTest(unittest.TestCase):
    def test_past_nine_circuits_in_one_layer_the_factor_of_nine_holds(self):
        nine = c.grouping_factor(NORM, "E", 9, True)
        self.assertEqual(c.grouping_factor(NORM, "E", 14, True), nine)
        self.assertEqual(c.grouping_factor(NORM, "C", 30, True), c.grouping_factor(NORM, "C", 9, True))
        self.assertTrue(c.beyond_single_layer_table(NORM, "E", 14))
        self.assertFalse(c.beyond_single_layer_table(NORM, "E", 9))
        self.assertFalse(c.beyond_single_layer_table(NORM, "B2", 14))

    def test_a_crowded_tray_is_sized_and_warned_about(self):
        module = FeederSizingModule()
        p = module.parse({"feeders": [feeder(CIRCUIT["id"], 14)]})
        r = module.compute(p, requirements([CIRCUIT]))
        self.assertEqual(len(r.feeders), 1)
        self.assertEqual(r.crowded, (CIRCUIT["id"],))
        self.assertTrue(any("second tray" in w for w in module.warnings(p, r)))

    def test_one_feeder_without_a_section_blocks_and_the_rest_are_sized(self):
        big = {**CIRCUIT, "id": "BIG", "ib_a": 5000}
        module = FeederSizingModule()
        p = module.parse({"feeders": [feeder(CIRCUIT["id"], 1), feeder("BIG", 1)]})
        r = module.compute(p, requirements([CIRCUIT, big]))
        self.assertEqual([f["circuit"] for f in r.feeders], [CIRCUIT["id"]])
        self.assertEqual([cid for cid, _ in r.failed], ["BIG"])
        self.assertTrue(module.blockers(p, r)[0].startswith("BIG: not sized"))


if __name__ == "__main__":
    unittest.main()
