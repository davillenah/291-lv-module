"""CHG-043: cables in air more than two diameters apart take no grouping factor (note of Table 771.16.IV)."""
import unittest

from lvharness.core.errors import ParameterError
from lvharness.knowledge.norm import NormTables
from lvharness.modules.feeder_sizing.module import FeederSizingModule
from lvharness.shared import conductors as c
from tests.unit.test_feeder_sizing import CIRCUIT, requirements

NORM = NormTables.load()


def run(**extra):
    feeder = {"circuit": CIRCUIT["id"], "section_type": "sectional", "grouped_circuits": 6, "parallel": 1, "conductor_class": 2, "neutral": True,
              "length_m": 20, "method": "E", **extra}
    module = FeederSizingModule()
    p = module.parse({"feeders": [feeder]})
    return module.compute(p, requirements([CIRCUIT])).feeders[0]


class LanesTest(unittest.TestCase):
    def test_the_rule_needs_more_than_two_diameters_in_air(self):
        self.assertTrue(c.spaced_apart(NORM, "E", 2.5))
        self.assertFalse(c.spaced_apart(NORM, "E", 2))
        self.assertFalse(c.spaced_apart(NORM, "D1", 5))

    def test_separated_lanes_keep_the_full_ampacity(self):
        self.assertEqual(run(spacing_diameters=3)["factors"]["grouping"], 1.0)
        self.assertLess(run()["factors"]["grouping"], 1.0)
        with self.assertRaises(ParameterError):
            run(spacing_diameters=-1)


if __name__ == "__main__":
    unittest.main()
