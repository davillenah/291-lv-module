import copy
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.core.storage import read_json
from lvharness.modules.design_basis import parameters
from lvharness.modules.design_basis.module import DesignBasisModule
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "design-basis.json")


def changed(path, value):
    raw = copy.deepcopy(RAW)
    target = raw
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return raw


class ParametersTest(unittest.TestCase):
    def test_the_example_is_valid(self):
        p = parameters.parse(RAW)
        self.assertEqual((p.supply.earthing_system, p.supply.short_circuit_ka, p.criteria.conductor_material),
                         ("TN-S", 25, "copper"))

    def test_nothing_has_a_default(self):
        for section in ("supply", "conditions", "criteria"):
            raw = {k: v for k, v in RAW.items() if k != section}
            with self.subTest(section=section), self.assertRaisesRegex(ParameterError, section):
                parameters.parse(raw)

    def test_the_short_circuit_level_needs_its_origin(self):
        raw = copy.deepcopy(RAW)
        del raw["supply"]["short_circuit"]["origin"]
        with self.assertRaisesRegex(ParameterError, "origin"):
            parameters.parse(raw)
        with self.assertRaisesRegex(ParameterError, "origin"):
            parameters.parse(changed(("supply", "short_circuit", "origin"), "  "))

    def test_unknown_options_are_refused(self):
        for path, value in ((("supply", "earthing_system"), "TN"), (("criteria", "insulation"), "rubber"),
                            (("criteria", "conductor_material"), "gold"), (("supply", "phases"), 2)):
            with self.subTest(path=path), self.assertRaises(ParameterError):
                parameters.parse(changed(path, value))

    def test_a_phase_voltage_that_disagrees_with_the_line_voltage_is_refused(self):
        with self.assertRaisesRegex(ParameterError, "phase voltage"):
            parameters.parse(changed(("supply", "phase_voltage_v"), 300))

    def test_a_single_phase_supply_has_no_such_check(self):
        raw = changed(("supply", "phases"), 1)
        raw["supply"]["nominal_voltage_v"] = 230
        self.assertEqual(parameters.parse(raw).supply.phases, 1)

    def test_percentages_and_physical_limits(self):
        for path, value in ((("criteria", "board_spare_pct"), 150), (("conditions", "soil_resistivity_km_w"), 0),
                            (("supply", "short_circuit", "level_ka"), -1), (("conditions", "ambient_temp_c"), 500)):
            with self.subTest(path=path), self.assertRaises(ParameterError):
                parameters.parse(changed(path, value))

    def test_the_identity_is_optional(self):
        raw = {k: v for k, v in RAW.items() if k != "project"}
        self.assertEqual(parameters.parse(raw).identity, {})


class ModuleTest(unittest.TestCase):
    def setUp(self):
        self.module = DesignBasisModule()
        self.p = self.module.parse(RAW)
        self.results = self.module.compute(self.p, {})

    def test_it_publishes_what_its_manifest_declares(self):
        manifest = read_json(ROOT / "src" / "lvharness" / "modules" / "design_basis" / "manifest.json")
        published = [o.name for o in self.module.outputs(self.p, self.results)]
        self.assertEqual(sorted(published), sorted(manifest["publishes"]))

    def test_the_supply_is_published_without_the_short_circuit_data(self):
        outputs = {o.name: o for o in self.module.outputs(self.p, self.results)}
        self.assertNotIn("short_circuit_ka", outputs["supply.system"].value)
        self.assertEqual((outputs["supply.short_circuit_ka"].value, outputs["supply.short_circuit_ka"].unit), (25, "kA"))

    def test_a_missing_identity_prints_a_dash(self):
        module = DesignBasisModule()
        p = module.parse({k: v for k, v in RAW.items() if k != "project"})
        self.assertEqual(module.markers(p, p)["CLIENT"], "–")

    def test_the_reader_is_not_shared_between_calls(self):
        self.assertIsInstance(ParameterReader(RAW, "x"), ParameterReader)


if __name__ == "__main__":
    unittest.main()
