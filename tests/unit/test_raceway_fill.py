import copy
import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.raceway_fill import domain, parameters
from lvharness.modules.raceway_fill.module import RacewayFillModule
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "raceway-fill.json")
CRITERIA = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "design-basis.json")["criteria"]
FEEDERS = [{"circuit": c} for c in ("TG-1", "TG-5", "TG-3", "TG-2", "TS1-2", "TS1-3", "TS1-4")]


def requirements(criteria=CRITERIA):
    return {"design.criteria": criteria, "feeders.sections": FEEDERS}


class DomainTest(unittest.TestCase):
    def test_areas(self):
        self.assertAlmostEqual(domain.circle_area_mm2(10), math.pi * 25)
        self.assertEqual(domain.free_area_mm2("tray", 0, 200, 60), 12000)
        self.assertAlmostEqual(domain.free_area_mm2("conduit", 20, 0, 0), math.pi * 100)

    def test_fill(self):
        self.assertAlmostEqual(domain.fill_pct([(10, 2)], domain.circle_area_mm2(20)), 50.0)


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        self.assertEqual(len(parameters.parse(RAW).routes), 3)

    def test_dimensions_depend_on_the_shape(self):
        raw = copy.deepcopy(RAW)
        del raw["routes"][0]["internal_diameter_mm"]
        with self.assertRaisesRegex(ParameterError, "internal_diameter_mm"):
            parameters.parse(raw)
        raw = copy.deepcopy(RAW)
        del raw["routes"][2]["width_mm"]
        with self.assertRaisesRegex(ParameterError, "width_mm"):
            parameters.parse(raw)

    def test_shape_and_role_are_checked(self):
        for key, value in (("shape", "pipe"), ("role", "x")):
            raw = copy.deepcopy(RAW)
            raw["routes"][0][key] = value
            with self.assertRaises(ParameterError):
                parameters.parse(raw)


class ModuleTest(unittest.TestCase):
    def setUp(self):
        self.module = RacewayFillModule()

    def test_the_example_complies(self):
        r = self.module.compute(self.module.parse(RAW), requirements())
        self.assertTrue(all(x["complies"] for x in r.routes))

    def test_a_conduit_never_exceeds_the_limit_of_the_standard(self):
        r = self.module.compute(self.module.parse(RAW), requirements())
        self.assertEqual(r.routes[0]["limit_pct"], 35)  # the project criterion is 40 %
        self.assertEqual(r.routes[2]["limit_pct"], 40)  # the standard states no limit for trays

    def test_a_crowded_route_fails_and_blocks(self):
        raw = copy.deepcopy(RAW)
        raw["routes"][0]["cables"][0]["count"] = 6
        r = self.module.compute(self.module.parse(raw), requirements())
        self.assertFalse(r.routes[0]["complies"])
        self.assertEqual(len(self.module.blockers(None, r)), 1)

    def test_a_small_conduit_fails_the_minimum_diameter(self):
        raw = copy.deepcopy(RAW)
        raw["routes"][1]["internal_diameter_mm"] = 14
        raw["routes"][1]["cables"] = [{"circuit": "TG-3", "outer_diameter_mm": 3, "count": 1}]
        r = self.module.compute(self.module.parse(raw), requirements())
        self.assertFalse(r.routes[1]["diameter_ok"])

    def test_an_unknown_circuit_is_rejected(self):
        raw = copy.deepcopy(RAW)
        raw["routes"][0]["cables"][0]["circuit"] = "ZZ"
        with self.assertRaisesRegex(ParameterError, "no circuit"):
            self.module.compute(self.module.parse(raw), requirements())


if __name__ == "__main__":
    unittest.main()
