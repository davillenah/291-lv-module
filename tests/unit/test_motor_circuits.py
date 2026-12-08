import copy
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.motor_circuits import parameters
from lvharness.modules.motor_circuits.module import MotorCircuitsModule
from lvharness.shared import backup
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "motor-circuits.json")
LOAD = {"id": "M1", "ib_a": 20.0}
FEEDER = {"circuit": "M1", "section_mm2": 4, "length_m": 30, "material": "copper", "phases": 3, "parallel": 1}
SYSTEM = {"nominal_voltage_v": 400, "phase_voltage_v": 230}


class BackupMotorTest(unittest.TestCase):
    def test_protection(self):
        p = backup.motor_protection(20, 1.0, [(10, 16), (16, 25)], 10, 1.2, 120)
        self.assertEqual(p["relay_range_a"], (16, 25))
        self.assertAlmostEqual(p["magnetic_min_a"], 144)
        self.assertIsNone(backup.motor_protection(50, 1.0, [(10, 16)], 10, 1.2, 1)["relay_range_a"])

    def test_starting_drop(self):
        self.assertAlmostEqual(backup.starting_drop_pct(100, 20, 10, 0.02, 400), 100 * 0.02 * 100 * 20 / 10 / 400)


class ModuleTest(unittest.TestCase):
    def run_module(self, raw, feeder=FEEDER):
        m = MotorCircuitsModule()
        return m, m.compute(m.parse(raw), {"supply.system": SYSTEM, "loads.circuits": [LOAD], "feeders.sections": [feeder]})

    def test_example_parses(self):
        self.assertEqual(len(parameters.parse(RAW).motors), 2)

    def test_invalid_inputs(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"motors": [{"circuit": "M1", "topology": "x"}]})
        with self.assertRaisesRegex(ParameterError, "twice"):
            parameters.parse({"motors": [{"circuit": "M1", "topology": "dol"}] * 2})

    def test_direct_start_uses_the_multiple(self):
        _, r = self.run_module({"motors": [{"circuit": "M1", "topology": "dol"}]})
        self.assertGreater(r.rows[0]["k_start"], 1)
        self.assertAlmostEqual(r.rows[0]["starting_a"], r.rows[0]["k_start"] * 20)

    def test_a_long_cable_fails_and_blocks(self):
        feeder = dict(FEEDER, length_m=500)
        m, r = self.run_module({"motors": [{"circuit": "M1", "topology": "dol"}]}, feeder)
        self.assertFalse(r.rows[0]["complies"])
        self.assertEqual(len(m.blockers(None, r)), 1)

    def test_a_section_above_the_table_is_not_calculated(self):
        _, r = self.run_module({"motors": [{"circuit": "M1", "topology": "dol"}]}, dict(FEEDER, section_mm2=120))
        self.assertIsNone(r.rows[0]["complies"])

    def test_unknown_circuit(self):
        m = MotorCircuitsModule()
        with self.assertRaisesRegex(ParameterError, "no load"):
            m.compute(m.parse({"motors": [{"circuit": "Z", "topology": "dol"}]}), {"supply.system": SYSTEM, "loads.circuits": [LOAD], "feeders.sections": [FEEDER]})


if __name__ == "__main__":
    unittest.main()
