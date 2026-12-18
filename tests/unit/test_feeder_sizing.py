import copy
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.knowledge.norm import NormTables
from lvharness.modules.feeder_sizing import parameters
from lvharness.modules.feeder_sizing.module import FeederSizingModule
from lvharness.shared import conductors as c
from tests.support import ROOT

EXAMPLE = ROOT / "examples" / "commercial-building" / "inputs"
RAW = read_json(EXAMPLE / "feeder-sizing.json")
BASIS = read_json(EXAMPLE / "design-basis.json")
NORM = NormTables.load()
CIRCUIT = {"id": "X", "board": "B", "kind": "power", "phases": 3, "ib_a": 30.0, "power_factor": 0.9}
CRITERIA = dict(BASIS["criteria"])
CONDITIONS = dict(BASIS["conditions"])


def requirements(circuits):
    return {"supply.system": {"nominal_voltage_v": 400, "phase_voltage_v": 230}, "design.criteria": CRITERIA, "design.conditions": CONDITIONS, "loads.circuits": circuits}


class ConductorsTest(unittest.TestCase):
    def test_loaded_conductors(self):
        self.assertEqual((c.loaded_conductors(1), c.loaded_conductors(3)), (2, 3))

    def test_base_ampacity_comes_from_the_table(self):
        table = c.ampacity_by_section(NORM, "B1", "PVC", "copper", 2)
        self.assertEqual(table[1.5], 15)
        self.assertEqual(c.ampacity_by_section(NORM, "B1", "PVC", "copper", 3)[1.5], 14)

    def test_b1_has_no_xlpe_table(self):
        with self.assertRaises(c.NormDataError):
            c.ampacity_by_section(NORM, "B1", "XLPE", "copper", 3)

    def test_d2_needs_its_column(self):
        with self.assertRaises(c.NormDataError):
            c.ampacity_by_section(NORM, "D2", "XLPE", "copper", 3)
        self.assertTrue(c.ampacity_by_section(NORM, "D2", "XLPE", "copper", 3, "c4_3x"))

    def test_ambient_factor_is_interpolated_and_bounded(self):
        self.assertEqual(c.ambient_factor(NORM, "PVC", 40), 1.0)
        self.assertAlmostEqual(c.ambient_factor(NORM, "PVC", 42.5), (1.0 + 0.91) / 2)
        with self.assertRaises(c.NormDataError):
            c.ambient_factor(NORM, "PVC", 90)

    def test_grouping_factors(self):
        self.assertEqual(c.grouping_factor(NORM, "B2", 1, True), 1.0)
        self.assertEqual(c.grouping_factor(NORM, "B2", 2, True), 0.8)
        self.assertEqual(c.grouping_factor(NORM, "C", 3, True), 0.79)
        self.assertEqual(c.grouping_factor(NORM, "G", 5, True), 1.0)
        with self.assertRaises(c.NormDataError):
            c.grouping_factor(NORM, "B2", 21, True)  # item 1 lists up to twenty circuits
        with self.assertRaises(c.NormDataError):
            c.grouping_factor(NORM, "D1", 2, True)  # buried grouping needs the spacing

    def test_secondary_conductors(self):
        series = sorted(c.ampacity_by_section(NORM, "C", "XLPE", "copper", 3))
        self.assertEqual(c.protective_section_mm2(NORM, 10, series), 10)
        self.assertEqual(c.protective_section_mm2(NORM, 25, series), 16)
        self.assertEqual(c.protective_section_mm2(NORM, 95, series), 50)
        self.assertEqual(c.protective_section_mm2(NORM, 1.5, series), 2.5)
        self.assertEqual(c.neutral_section_mm2(NORM, 16, series), 16)
        self.assertEqual(c.neutral_section_mm2(NORM, 95, series), 50)

    def test_resistance_at_service_temperature(self):
        r = c.resistance_ohm_km(NORM, "copper", "XLPE", 10)
        self.assertAlmostEqual(r, 1.83 * (1 + 0.00393 * 70))

    def test_adiabatic_k(self):
        self.assertEqual(c.adiabatic_k(NORM, "XLPE", "copper", 50), 143)
        self.assertEqual(c.adiabatic_k(NORM, "PVC", "copper", 400), 103)

    def test_overload_checks(self):
        self.assertTrue(all(c.overload_checks(20, 25, 30, 1.45, 1.45).values()))
        self.assertFalse(c.overload_checks(20, 25, 24, 1.45, 1.45)["in_le_iz"])


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        self.assertEqual(len(parameters.parse(RAW).feeders), 10)

    def test_the_section_is_not_an_input_and_everything_else_is_required(self):
        for key in ("method", "section_type", "length_m", "grouped_circuits", "conductor_class", "neutral", "parallel"):
            raw = copy.deepcopy(RAW)
            del raw["feeders"][0][key]
            with self.subTest(key=key), self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_a_declared_protection_needs_its_type(self):
        raw = copy.deepcopy(RAW)
        raw["feeders"][0]["protection_in_a"] = 20
        with self.assertRaisesRegex(ParameterError, "protection_type"):
            parameters.parse(raw)


class ModuleTest(unittest.TestCase):
    def run_one(self, circuit, **change):
        feeder = {"circuit": "X", "section_type": "sectional", "length_m": 2, "method": "C", "grouped_circuits": 1, "parallel": 1,
                  "conductor_class": 2, "neutral": True, **change}
        module = FeederSizingModule()
        return module.compute(module.parse({"feeders": [feeder]}), requirements([circuit])).feeders[0]

    def test_the_smallest_section_that_carries_the_current(self):
        f = self.run_one(CIRCUIT)
        self.assertGreaterEqual(f["iz_a"], 30)
        smaller = [s for s in c.ampacity_by_section(NORM, "C", "XLPE", "copper", 3) if s < f["section_mm2"]]
        self.assertTrue(all(c.ampacity_by_section(NORM, "C", "XLPE", "copper", 3)[s] < 30 for s in smaller))

    def test_cables_in_parallel_carry_the_symmetry_factor(self):
        big = {**CIRCUIT, "ib_a": 600.0}
        symmetric = self.run_one(big, parallel=2, parallel_layout="single_core_symmetric")
        other = self.run_one(big, parallel=2, parallel_layout="single_core_other")
        three = self.run_one(big, parallel=3, parallel_layout="single_core_symmetric")
        self.assertEqual(symmetric["factors"]["symmetry"], 1.0)
        self.assertEqual((other["factors"]["symmetry"], three["factors"]["symmetry"]), (0.8, 0.8))
        self.assertGreaterEqual(other["section_mm2"], symmetric["section_mm2"])
        self.assertNotIn("symmetry", self.run_one(CIRCUIT)["factors"])

    def test_cables_in_parallel_need_their_layout(self):
        with self.assertRaisesRegex(ParameterError, "parallel_layout"):
            self.run_one(CIRCUIT, parallel=2)

    def test_direct_sunlight_reduces_the_ampacity(self):
        shade, sun = self.run_one(CIRCUIT), self.run_one(CIRCUIT, sun_exposed=True)
        self.assertEqual(sun["factors"]["solar"], 0.85)
        self.assertLess(sun["iz_a"] / sun["base_ampacity_a"], shade["iz_a"] / shade["base_ampacity_a"] + 1e-9)

    def test_grouping_enlarges_the_section(self):
        self.assertGreater(self.run_one(CIRCUIT, grouped_circuits=4)["section_mm2"], self.run_one(CIRCUIT)["section_mm2"])

    def test_a_declared_protection_is_used(self):
        f = self.run_one(CIRCUIT, protection_in_a=63, protection_type="mccb")
        self.assertGreaterEqual(f["iz_a"], 63)
        self.assertTrue(all(f["overload"].values()))

    def test_the_minimum_section_of_the_project_applies(self):
        f = self.run_one({**CIRCUIT, "kind": "sockets", "phases": 1, "ib_a": 2.0}, section_type="socket_outlets")
        self.assertEqual((f["section_mm2"], f["bound_by"]), (2.5, "minimum"))

    def test_a_long_run_is_sized_by_the_voltage_drop(self):
        short, long = self.run_one(CIRCUIT, length_m=5), self.run_one(CIRCUIT, length_m=400)
        self.assertEqual(short["bound_by"], "ampacity")
        self.assertEqual(long["bound_by"], "voltage drop")
        self.assertGreater(long["section_mm2"], short["section_mm2"])

    def test_harmonic_factor_table(self):
        self.assertEqual([c.harmonic_factor(NORM, h) for h in (0, 15, 20, 33, 40, 45, 60)],
                         [(1.0, "line"), (1.0, "line"), (0.86, "line"), (0.86, "line"), (0.86, "neutral"), (0.86, "neutral"), (1.0, "neutral")])
        self.assertAlmostEqual(c.neutral_harmonic_current_a(30, 40), 36.0)

    def test_third_harmonics_on_the_line_enlarge_the_section(self):
        plain, harmonic = self.run_one(CIRCUIT, third_harmonic_pct=0), self.run_one(CIRCUIT, third_harmonic_pct=20)
        self.assertEqual(harmonic["harmonic_applied_to"], "line")
        self.assertGreaterEqual(harmonic["iz_a"], 30 / 0.86 - 1e-9)
        self.assertGreaterEqual(harmonic["section_mm2"], plain["section_mm2"])

    def test_third_harmonics_in_the_neutral_set_the_current(self):
        f = self.run_one({**CIRCUIT, "ib_a": 100.0}, third_harmonic_pct=60)
        self.assertEqual(f["harmonic_applied_to"], "neutral")
        self.assertAlmostEqual(f["neutral_current_a"], 180.0)
        self.assertGreaterEqual(f["iz_a"], 180.0)
        self.assertEqual(f["neutral_mm2"], f["section_mm2"])

    def test_the_neutral_is_not_reduced_with_harmonics(self):
        big = {**CIRCUIT, "ib_a": 300.0}
        self.assertLess(self.run_one(big)["neutral_mm2"], self.run_one(big)["section_mm2"])
        f = self.run_one(big, third_harmonic_pct=20)
        self.assertEqual(f["neutral_mm2"], f["section_mm2"])

    def test_single_phase_ignores_harmonics(self):
        f = self.run_one({**CIRCUIT, "phases": 1}, third_harmonic_pct=50)
        self.assertEqual((f["harmonic_factor"], f["neutral_current_a"]), (1.0, 0.0))

    def test_harmonic_content_is_bounded(self):
        raw = copy.deepcopy(RAW)
        raw["feeders"][0]["third_harmonic_pct"] = 120
        with self.assertRaises(ParameterError):
            parameters.parse(raw)

    def route_feeder(self, *segments, **change):
        feeder = {"circuit": "X", "section_type": "sectional", "grouped_circuits": 1, "parallel": 1, "conductor_class": 2, "neutral": True,
                  "route": [{"kind": k, "length_m": n, **extra} for k, n, extra in segments], **change}
        module = FeederSizingModule()
        return module.compute(module.parse({"feeders": [feeder]}), requirements([CIRCUIT])).feeders[0]

    def test_the_length_of_a_route_is_the_sum_of_its_segments(self):
        f = self.route_feeder(("tray_perforated", 10, {}), ("conduit_air", 15, {}))
        self.assertEqual(f["length_m"], 25)

    def test_the_most_unfavourable_segment_governs(self):
        easy = self.route_feeder(("tray_perforated", 10, {}))
        mixed = self.route_feeder(("tray_perforated", 10, {}), ("conduit_air", 5, {"circuits": 6}))
        self.assertGreater(mixed["section_mm2"], easy["section_mm2"])

    def test_a_route_replaces_method_and_length(self):
        with self.assertRaises(ParameterError):
            parameters.parse({"feeders": [{"circuit": "X", "section_type": "sectional", "grouped_circuits": 1, "parallel": 1, "conductor_class": 2,
                                           "neutral": True, "route": [{"kind": "pipe", "length_m": 5}]}]})
        with self.assertRaises(ParameterError):  # without a route the length and the method are required
            parameters.parse({"feeders": [{"circuit": "X", "section_type": "sectional", "grouped_circuits": 1, "parallel": 1, "conductor_class": 2,
                                           "neutral": True}]})

    def test_a_buried_segment_uses_the_conditions_of_the_soil(self):
        cool = self.route_feeder(("buried_duct", 20, {"soil_c": 15}), d2_column="")
        hot = self.route_feeder(("buried_duct", 20, {"soil_c": 35}), d2_column="")
        self.assertGreaterEqual(hot["section_mm2"], cool["section_mm2"])

    def test_an_unknown_circuit_is_rejected(self):
        module = FeederSizingModule()
        with self.assertRaisesRegex(ParameterError, "no circuit"):
            module.compute(module.parse(RAW), requirements([CIRCUIT]))

    def test_a_current_beyond_the_table_is_rejected(self):
        with self.assertRaisesRegex(ParameterError, "no section"):
            self.run_one({**CIRCUIT, "ib_a": 5000})

    def test_aluminium_starts_at_its_minimum(self):
        global CRITERIA
        saved, CRITERIA = CRITERIA, {**CRITERIA, "conductor_material": "aluminium"}
        try:
            f = self.run_one({**CIRCUIT, "ib_a": 20})
        finally:
            CRITERIA = saved
        self.assertGreaterEqual(f["section_mm2"], 10)  # Table 52.24 of AEA 90364-5-52 (CHG-022)
        self.assertEqual(c.aluminium_minimum_mm2(NORM), 10)

    def test_a_current_no_aluminium_section_carries_goes_to_copper(self):
        global CRITERIA
        saved, CRITERIA = CRITERIA, {**CRITERIA, "conductor_material": "aluminium"}
        try:
            changed, kept = self.run_one({**CIRCUIT, "ib_a": 500}), self.run_one({**CIRCUIT, "ib_a": 20})
        finally:
            CRITERIA = saved
        self.assertEqual((changed["material"], changed["changed_from"]), ("copper", "aluminium"))
        self.assertNotIn("changed_from", kept)


if __name__ == "__main__":
    unittest.main()
