import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.earthing_arrangement import domain, parameters
from lvharness.modules.earthing_arrangement.module import EarthingArrangementModule

FEEDER = {"circuit": "C1", "section_mm2": 10, "pe_mm2": 10, "length_m": 30, "material": "copper", "insulation": "XLPE", "x_ohm_km": 0.08}
DEVICE = {"id": "Q1", "circuit": "C1", "trip_current_a": 250.0, "rcd_ma": 0, "upstream": "Q0"}
MAIN = {"id": "Q0", "circuit": "", "trip_current_a": 0.0, "rcd_ma": 0, "upstream": ""}


def requirements(earthing="TN-S", **device):
    return {"supply.system": {"earthing_system": earthing, "phase_voltage_v": 230, "nominal_voltage_v": 400},
            "short_circuit.origin": {"ik_min_a": 12000.0}, "feeders.sections": [FEEDER],
            "protection.devices": [{**DEVICE, **device}, MAIN]}


class DomainTest(unittest.TestCase):
    def test_scheme_families(self):
        self.assertEqual([domain.scheme_family(s) for s in ("TN-S", "TN-C-S", "TT", "IT")], ["TN", "TN", "TT", "IT"])

    def test_zs_and_its_limit(self):
        self.assertAlmostEqual(domain.zs_max_ohm(0.95, 230, 250), 0.874)
        self.assertGreater(domain.loop_impedance_ohm(0.02, 2.0, 2.0, 0.08, 100), 0.02)

    def test_the_tt_resistance_is_rounded_to_the_safe_side(self):
        self.assertEqual(domain.ra_max_ohm(0.5, 24, 0.03, 40), 40.0)
        self.assertEqual(domain.ra_max_ohm(0.5, 24, 0.3, 40), 40.0)
        self.assertEqual(domain.ra_max_ohm(0.5, 24, 0.5, 40), 24.0)
        self.assertEqual(domain.ra_max_ohm(0.5, 24, 0.7, 40), 17.14)  # 17.142857 rounds down
        self.assertTrue(domain.ra_ok(40.0, 40.0))
        self.assertFalse(domain.ra_ok(40.001, 40.0))

    def test_it_second_fault(self):
        self.assertTrue(domain.it_second_fault_ok(250, 0.4, 400))
        self.assertFalse(domain.it_second_fault_ok(250, 0.9, 400))

    def test_main_bonding_is_limited(self):
        self.assertEqual(domain.main_bonding_mm2(4, 0.5, 6, 25), 6)
        self.assertEqual(domain.main_bonding_mm2(30, 0.5, 6, 25), 15)
        self.assertEqual(domain.main_bonding_mm2(120, 0.5, 6, 25), 25)

    def test_maximum_time(self):
        rows = [(120, 0.4, None), (230, 0.2, 5.0), (400, 0.06, 0.2)]
        self.assertEqual((domain.max_time_s(rows, 230), domain.max_time_s(rows, 231), domain.max_time_s(rows, 500)), (0.2, 0.06, None))


class ModuleTest(unittest.TestCase):
    def run_one(self, raw=None, **kwargs):
        module = EarthingArrangementModule()
        return module, module.compute(module.parse(raw or {}), requirements(**kwargs))

    def test_tn_complies_when_the_loop_is_low_enough(self):
        _, r = self.run_one()
        self.assertEqual(r.scheme, "TN")
        self.assertTrue(r.rows[0]["complies"])

    def test_tn_fails_when_the_device_needs_more_current_than_the_fault_gives(self):
        module, r = self.run_one(trip_current_a=5000.0)
        self.assertFalse(r.rows[0]["complies"])
        self.assertEqual(len(module.blockers(None, r)), 1)

    def test_tt_needs_the_resistance_and_a_residual_current_device(self):
        module = EarthingArrangementModule()
        with self.assertRaisesRegex(ParameterError, "earth_resistance_ohm"):
            module.compute(module.parse({}), requirements("TT"))
        _, none = self.run_one({"earth_resistance_ohm": 10}, earthing="TT")
        self.assertFalse(none.rows[0]["complies"])
        _, ok = self.run_one({"earth_resistance_ohm": 10}, earthing="TT", rcd_ma=30)
        self.assertTrue(ok.rows[0]["complies"])
        _, high = self.run_one({"earth_resistance_ohm": 100}, earthing="TT", rcd_ma=30)
        self.assertFalse(high.rows[0]["complies"])

    def test_the_rcd_of_the_device_upstream_counts(self):
        module = EarthingArrangementModule()
        reqs = requirements("TT")
        reqs["protection.devices"][1] = {**MAIN, "rcd_ma": 300}
        r = module.compute(module.parse({"earth_resistance_ohm": 10}), reqs)
        self.assertEqual(r.rows[0]["rcd_ma"], 300)

    def test_it_checks_the_second_fault(self):
        _, r = self.run_one({"earth_resistance_ohm": 10}, earthing="IT")
        self.assertEqual(r.scheme, "IT")
        self.assertIn("product_v", r.rows[0])

    def test_a_circuit_without_a_device_is_rejected(self):
        module = EarthingArrangementModule()
        reqs = requirements()
        reqs["protection.devices"] = [MAIN]
        with self.assertRaisesRegex(ParameterError, "no protective device"):
            module.compute(module.parse({}), reqs)

    def test_outputs(self):
        module, r = self.run_one()
        self.assertEqual([o.name for o in module.outputs(None, r)], ["earthing.checks", "earthing.main_bonding_mm2"])
        self.assertEqual(r.main_bonding_mm2, 6)


class ParametersTest(unittest.TestCase):
    def test_a_distributed_neutral_must_be_boolean(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"neutral_distributed": "yes"})


if __name__ == "__main__":
    unittest.main()
