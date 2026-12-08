import math
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.transformer_sizing import domain, parameters
from lvharness.modules.transformer_sizing.module import TransformerSizingModule

REQUIREMENTS = {"supply.system": {"nominal_voltage_v": 400}, "loads.total_demand_kva": 100.0}


class DomainTest(unittest.TestCase):
    def test_required_and_selected_rating(self):
        self.assertAlmostEqual(domain.required_kva(100, 20), 120)
        self.assertEqual(domain.select_rating(120, [50, 160, 100, 250]), 160)
        self.assertEqual(domain.select_rating(160, [160, 250]), 160)
        self.assertIsNone(domain.select_rating(300, [160, 250]))

    def test_loading_and_current(self):
        self.assertAlmostEqual(domain.loading_pct(100, 160), 62.5)
        self.assertAlmostEqual(domain.rated_current_a(160, 400), 160000 / (math.sqrt(3) * 400))


class ModuleTest(unittest.TestCase):
    def test_the_growth_has_no_default(self):
        with self.assertRaisesRegex(ParameterError, "growth_pct"):
            parameters.parse({})

    def test_the_standard_series_comes_from_the_norm_data(self):
        module = TransformerSizingModule()
        r = module.compute(module.parse({"growth_pct": 20}), REQUIREMENTS)
        self.assertEqual((r.rating_kva, r.series_origin), (160, "norm"))
        self.assertEqual(r.source["status"], "pending review")

    def test_a_series_declared_by_the_project_wins(self):
        module = TransformerSizingModule()
        r = module.compute(module.parse({"growth_pct": 0, "series_kva": [90, 120]}), REQUIREMENTS)
        self.assertEqual((r.rating_kva, r.series_origin), (120, "project"))

    def test_a_demand_above_the_series_is_rejected(self):
        module = TransformerSizingModule()
        with self.assertRaisesRegex(ParameterError, "largest"):
            module.compute(module.parse({"growth_pct": 0}), {**REQUIREMENTS, "loads.total_demand_kva": 5000})

    def test_outputs(self):
        module = TransformerSizingModule()
        p = module.parse({"growth_pct": 20})
        out = module.outputs(p, module.compute(p, REQUIREMENTS))
        self.assertEqual(out[0].name, "transformer.rating")
        self.assertEqual(out[0].value["rating_kva"], 160)


if __name__ == "__main__":
    unittest.main()
