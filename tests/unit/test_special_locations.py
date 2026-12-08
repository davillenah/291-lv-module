import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.special_locations import parameters
from lvharness.modules.special_locations.module import SpecialLocationsModule
from lvharness.shared import backup

POINT = {"id": "EV", "sockets": 2, "circuit_a": 32, "outlet_max_a": 16, "residual_ma": 30, "dc_detection_ma": 6}
BATH = {"id": "B", "current_a": 32, "distance_m": 0.8}


class DomainTest(unittest.TestCase):
    def test_induction(self):
        self.assertAlmostEqual(backup.induction_t(100, 1.0), 4e-7 * math.pi * 100 / (2 * math.pi))

    def test_zone_2_radius_never_negative(self):
        self.assertAlmostEqual(backup.zone_2_radius_m(0.6, 0.1), 0.5)
        self.assertEqual(backup.zone_2_radius_m(0.6, 0.9), 0.0)

    def test_multi_socket(self):
        ok = backup.multi_socket_checks(2, 32, 16, 8, 10, 0.5)
        self.assertTrue(all(ok.values()))
        bad = backup.multi_socket_checks(10, 8, 16, 8, 10, 0.5)
        self.assertFalse(any(bad.values()))


class ModuleTest(unittest.TestCase):
    def run_it(self, raw):
        m = SpecialLocationsModule()
        return m, m.compute(m.parse(raw), {"supply.system": {}})

    def test_something_must_be_declared(self):
        with self.assertRaises(ParameterError):
            parameters.parse({})

    def test_a_compliant_installation(self):
        m, r = self.run_it({"bathrooms": [BATH], "charging_points": [POINT]})
        self.assertTrue(r.bathrooms[0]["complies"] and r.points[0]["complies"])
        self.assertEqual(m.blockers(None, r), [])
        self.assertEqual(r.sources[0]["status"], "pending review")

    def test_a_cable_too_close_fails(self):
        m, r = self.run_it({"bathrooms": [{**BATH, "current_a": 400, "distance_m": 0.1}]})
        self.assertFalse(r.bathrooms[0]["complies"])
        self.assertEqual(len(m.blockers(None, r)), 1)

    def test_a_charging_point_without_dc_detection_fails(self):
        _, r = self.run_it({"charging_points": [{**POINT, "dc_detection_ma": 0}]})
        self.assertFalse(r.points[0]["dc_ok"])
        self.assertFalse(r.points[0]["complies"])

    def test_a_residual_current_above_the_limit_fails(self):
        _, r = self.run_it({"charging_points": [{**POINT, "residual_ma": 300}]})
        self.assertFalse(r.points[0]["residual_ok"])


if __name__ == "__main__":
    unittest.main()
