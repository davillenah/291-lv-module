"""CHG-041: the cable of a board incomer must be protected against short circuit at its origin, also by a fuse."""
import unittest

from lvharness.knowledge.norm import NormTables
from lvharness.modules.protection_selectivity import parameters
from lvharness.modules.protection_selectivity.module import FACTORS, ProtectionSelectivityModule as Module

NORM = NormTables.load()
MULTIPLES = {r["curve"]: r for r in NORM.rows(FACTORS, "magnetic_trip_multiples_of_in")}
INCOMER = dict(circuit="B2", board="B2", fed_from="B1", insulation="XLPE", material="copper", section_mm2=10.0, parallel=1)
MAIN = {"id": "Q1", "circuit": "", "board": "B1", "type": "mccb", "curve": "MCCB", "in_a": 160, "icu_ka": 36, "let_through_i2t_a2s": 400000}
FUSE = {"id": "F2", "circuit": "B2", "type": "fusible_gg", "in_a": 50, "icu_ka": 100, "let_through_i2t_a2s": 20000, "trip_current_a": 300}


def origin(devices, ik_min_a):
    found = parameters.parse({"devices": devices}).devices if devices else ()
    return Module._origin(INCOMER, found, {"B2": {"ik_min_end_a": ik_min_a}}, MULTIPLES, NORM)


class OriginTest(unittest.TestCase):
    def test_a_plug_in_leaves_the_cable_to_the_main_device_of_the_board_it_leaves(self):
        row = origin([MAIN], 1000.0)
        self.assertEqual((row["device"], row["own"], row["magnetic_ok"]), ("Q1", False, False))
        self.assertTrue(origin([MAIN], 2000.0)["ok"])

    def test_a_fused_switch_at_the_origin_is_checked_with_its_blowing_current(self):
        row = origin([MAIN, FUSE], 1000.0)
        self.assertEqual((row["device"], row["own"], row["ok"]), ("F2", True, True))

    def test_no_device_is_not_verified(self):
        self.assertEqual(origin([], 5000.0)["verified"], False)


if __name__ == "__main__":
    unittest.main()
