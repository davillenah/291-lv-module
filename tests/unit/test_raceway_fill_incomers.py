"""CHG-048: the cables of the board incomers count in the raceways they share with the circuits."""
import json
import unittest
from pathlib import Path

from lvharness.core.errors import ParameterError
from lvharness.modules.raceway_fill.module import RacewayFillModule

RAW = json.loads(Path("examples/commercial-building/inputs/raceway-fill.json").read_text(encoding="utf-8"))
CRITERIA = {"raceway_fill_max_pct": 40}


def fill(requirements):
    raw = json.loads(json.dumps(RAW))
    raw["routes"][0]["cables"].append({"circuit": "TS1", "outer_diameter_mm": 20, "count": 1})
    module = RacewayFillModule()
    return module.compute(module.parse(raw), {"design.criteria": CRITERIA, **requirements})


class IncomerFillTest(unittest.TestCase):
    def test_an_incomer_cable_is_known_and_adds_its_area(self):
        circuits = [{"circuit": c["circuit"]} for r in RAW["routes"] for c in r["cables"]]
        with self.assertRaises(ParameterError):
            fill({"feeders.sections": circuits})
        result = fill({"feeders.sections": circuits, "incomers.sections": [{"circuit": "TS1"}]})
        module = RacewayFillModule()
        before = module.compute(module.parse(RAW), {"design.criteria": CRITERIA, "feeders.sections": circuits})
        self.assertGreater(result.routes[0]["cables_mm2"], before.routes[0]["cables_mm2"])


if __name__ == "__main__":
    unittest.main()
