import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.equipment_list import parameters
from lvharness.modules.equipment_list.module import EquipmentListModule


def device(i, in_a=16, kind="mcb", curve="C", icu=10, rcd=30):
    return {"id": f"Q{i}", "type": kind, "curve": curve, "in_a": in_a, "icu_ka": icu, "rcd_ma": rcd}


REQ = {"loads.boards": [{"id": "B", "name": "Main", "current_a": 50.0, "required_kva": 30.0}], "transformer.rating": {"rating_kva": 50, "rated_current_a": 72.0},
       "protection.devices": [device(1), device(2), device(3, in_a=25), device(4, in_a=40, kind="mccb", curve="MCCB", rcd=0)]}


class EquipmentListTest(unittest.TestCase):
    def test_spare_is_bounded_and_required(self):
        for raw in ({}, {"spare_devices_pct": -1}, {"spare_devices_pct": 101}):
            with self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_equal_devices_are_grouped(self):
        m = EquipmentListModule()
        r = m.compute(m.parse({"spare_devices_pct": 0}), REQ)
        self.assertEqual({(g["in_a"], g["count"]) for g in r.groups}, {(16, 2), (25, 1), (40, 1)})
        self.assertEqual(sum(g["spare"] for g in r.groups), 0)

    def test_the_spare_is_rounded_up(self):
        m = EquipmentListModule()
        r = m.compute(m.parse({"spare_devices_pct": 10}), REQ)
        self.assertTrue(all(g["spare"] == 1 for g in r.groups))

    def test_devices_that_differ_in_breaking_capacity_are_not_grouped(self):
        m = EquipmentListModule()
        req = {**REQ, "protection.devices": [device(1, icu=10), device(2, icu=25)]}
        self.assertEqual(len(m.compute(m.parse({"spare_devices_pct": 0}), req).groups), 2)

    def test_markers(self):
        m = EquipmentListModule()
        p = m.parse({"spare_devices_pct": 0})
        markers = m.markers(p, m.compute(p, REQ))
        self.assertEqual(markers["DEVICE_COUNT"], "4")
        self.assertIn("50 kVA", markers["TRANSFORMER"])


if __name__ == "__main__":
    unittest.main()
