import copy
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.protection_selectivity import domain, parameters
from lvharness.modules.protection_selectivity.module import ProtectionSelectivityModule
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "protection-selectivity.json")
FEEDER = {"circuit": "TG-4", "ib_a": 19.8, "iz_a": 30.6, "section_mm2": 4, "parallel": 1, "material": "copper", "insulation": "XLPE"}
END = {"circuit": "TG-4", "ik_min_end_a": 1390.0, "ik_max_end_a": 1860.0}
ORIGIN = {"ik_max_a": 25130.0}


def requirements(**origin):
    return {"feeders.sections": [FEEDER], "short_circuit.circuits": [END], "short_circuit.origin": {**ORIGIN, **origin}}


def device(**change):
    return {"id": "Q1", "circuit": "TG-4", "type": "mcb", "curve": "C", "in_a": 25, "icu_ka": 30, "let_through_i2t_a2s": 40000, **change}


class DomainTest(unittest.TestCase):
    def test_overload(self):
        self.assertTrue(all(domain.overload(20, 25, 30, 1.45, 1.45).values()))
        self.assertFalse(domain.overload(20, 25, 27, 1.6, 1.45)["i2_le_limit"])
        self.assertFalse(domain.overload(30, 25, 40, 1.45, 1.45)["ib_le_in"])

    def test_breaking_magnetic_and_thermal(self):
        self.assertTrue(domain.breaking_ok(30, 25130))
        self.assertFalse(domain.breaking_ok(20, 25130))
        self.assertTrue(domain.magnetic_trip_ok(300, 25, 10))
        self.assertFalse(domain.magnetic_trip_ok(240, 25, 10))
        self.assertTrue(domain.thermal_ok(4, 143, 40000))
        self.assertFalse(domain.thermal_ok(1.5, 143, 100000))

    def test_selectivity(self):
        s = domain.selectivity(160, 25, 5, 1.6, 25130)
        self.assertEqual((s["thermal_ok"], s["total"], s["limit_a"]), (True, False, 800))
        self.assertTrue(domain.selectivity(160, 120, 5, 1.6, 700)["total"])
        self.assertFalse(domain.selectivity(160, 120, 5, 1.6, 700)["thermal_ok"])


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        self.assertEqual(len(parameters.parse(RAW).devices), 13)  # with the main device of the sectional board (CHG-036) and its RCCB (CHG-027)

    def test_a_fuse_needs_its_trip_current(self):
        with self.assertRaisesRegex(ParameterError, "trip_current_a"):
            parameters.parse({"devices": [device(type="fusible_gg", curve="")]})

    def test_a_curve_is_checked(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"devices": [device(curve="Z")]})

    def test_unknown_upstream_and_duplicates_are_rejected(self):
        with self.assertRaisesRegex(ParameterError, "upstream"):
            parameters.parse({"devices": [device(upstream="NOPE")]})
        with self.assertRaisesRegex(ParameterError, "unique"):
            parameters.parse({"devices": [device(), device()]})

    def test_the_manufacturer_data_is_required(self):
        raw = copy.deepcopy(RAW)
        del raw["devices"][1]["let_through_i2t_a2s"]
        with self.assertRaisesRegex(ParameterError, "let_through"):
            parameters.parse(raw)


class ModuleTest(unittest.TestCase):
    def run_one(self, **change):
        module = ProtectionSelectivityModule()
        return module, module.compute(module.parse({"devices": [device(**change)]}), requirements())

    def test_a_good_device_complies(self):
        _, r = self.run_one()
        self.assertTrue(r.devices[0]["complies"])
        self.assertEqual(r.devices[0]["trip_current_a"], 250)

    def test_each_failure_is_detected_and_blocks(self):
        for change in ({"icu_ka": 10}, {"in_a": 32}, {"let_through_i2t_a2s": 900000}):
            with self.subTest(change=change):
                module, r = self.run_one(**change)
                self.assertFalse(r.devices[0]["complies"])
                self.assertEqual(len(module.blockers(None, r)), 1)

    def test_a_weak_minimum_current_fails_the_magnetic_trip(self):
        module = ProtectionSelectivityModule()
        weak = {**requirements(), "short_circuit.circuits": [{**END, "ik_min_end_a": 200.0}]}
        r = module.compute(module.parse({"devices": [device()]}), weak)
        self.assertFalse(r.devices[0]["magnetic_ok"])

    def test_a_circuit_the_feeders_do_not_know_is_rejected(self):
        module = ProtectionSelectivityModule()
        with self.assertRaisesRegex(ParameterError, "no circuit"):
            module.compute(module.parse({"devices": [device(circuit="Z")]}), requirements())

    def test_the_example_runs_against_its_own_data(self):
        module = ProtectionSelectivityModule()
        self.assertEqual(module.outputs(None, self.run_one()[1])[0].name, "protection.devices")


if __name__ == "__main__":
    unittest.main()
