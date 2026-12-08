import copy
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.board_incomers import parameters
from lvharness.modules.board_incomers.module import BoardIncomersModule
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "commercial-building" / "inputs"
RAW = read_json(EXAMPLE / "board-incomers.json")
BASIS = read_json(EXAMPLE / "design-basis.json")
REQ = {"supply.system": {"nominal_voltage_v": 400, "phase_voltage_v": 230}, "design.criteria": BASIS["criteria"], "design.conditions": BASIS["conditions"],
       "loads.boards": [{"id": "TG", "current_a": 35.7, "power_factor": 0.86}, {"id": "TS1", "current_a": 150.0, "power_factor": 0.9}]}


class BoardIncomersTest(unittest.TestCase):
    def test_parameters(self):
        self.assertEqual(len(parameters.parse(RAW).incomers), 2)
        with self.assertRaises(ParameterError):
            parameters.parse({"incomers": []})
        raw = copy.deepcopy(RAW)
        raw["incomers"][1]["circuit"] = "TG"
        with self.assertRaisesRegex(ParameterError, "twice"):
            parameters.parse(raw)

    def test_each_incomer_carries_the_demand_of_its_board(self):
        m = BoardIncomersModule()
        r = m.compute(m.parse(RAW), REQ)
        by_board = {f["circuit"]: f for f in r.incomers}
        self.assertGreaterEqual(by_board["TG"]["iz_a"], 35.7)
        self.assertGreaterEqual(by_board["TS1"]["iz_a"], 150.0)
        self.assertGreater(by_board["TS1"]["section_mm2"], by_board["TG"]["section_mm2"])

    def test_the_outputs_are_the_incomers(self):
        m = BoardIncomersModule()
        outputs = m.outputs(None, m.compute(m.parse(RAW), REQ))
        self.assertEqual(outputs[0].name, "incomers.sections")
        self.assertEqual({row["circuit"] for row in outputs[0].value}, {"TG", "TS1"})

    def test_a_board_that_the_schedule_does_not_have_is_rejected(self):
        m = BoardIncomersModule()
        req = {**REQ, "loads.boards": REQ["loads.boards"][:1]}
        with self.assertRaisesRegex(ParameterError, "no board"):
            m.compute(m.parse(RAW), req)

    def test_incomers_that_feed_a_board_together_split_its_current(self):
        m = BoardIncomersModule()
        raw = copy.deepcopy(RAW)
        raw["incomers"][1]["fed_together"] = 2
        one = {f["circuit"]: f for f in m.compute(m.parse(RAW), REQ).incomers}["TS1"]
        two = {f["circuit"]: f for f in m.compute(m.parse(raw), REQ).incomers}["TS1"]
        self.assertAlmostEqual(two["ib_a"], one["ib_a"] / 2)
        self.assertLessEqual(two["section_mm2"], one["section_mm2"])
        raw["incomers"][1]["fed_together"] = 0
        with self.assertRaises(ParameterError):
            m.parse(raw)


if __name__ == "__main__":
    unittest.main()
