import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.electrification import parameters
from lvharness.modules.electrification.module import ElectrificationModule
from lvharness.shared import backup

ROWS = [("dwelling", 60, "minimum", 3.7), ("dwelling", 130, "medium", 7.0), ("dwelling", None, "superior", None)]
COUNTS = [(6, 0.6), (5, 0.7), (3, 0.8), (2, 1.0)]


class DomainTest(unittest.TestCase):
    def test_degree_by_area(self):
        self.assertEqual(backup.degree_by_area(ROWS, "dwelling", 60), ("minimum", 3.7))
        self.assertEqual(backup.degree_by_area(ROWS, "dwelling", 61), ("medium", 7.0))
        self.assertEqual(backup.degree_by_area(ROWS, "dwelling", 900), ("superior", None))

    def test_count_coefficient(self):
        self.assertEqual([backup.count_coefficient(n, COUNTS) for n in (1, 2, 3, 4, 5, 6, 20)], [1.0, 1.0, 0.8, 0.8, 0.7, 0.6, 0.6])


class ModuleTest(unittest.TestCase):
    def requirements(self, declared=0.7):
        return {"loads.boards": [{"id": "B", "simultaneity": declared, "demand_kva": 10.0}],
                "loads.circuits": [{"id": f"C{i}", "board": "B"} for i in range(5)]}

    def test_parameters(self):
        self.assertEqual(parameters.parse({"premises": "office", "area_m2": 10}).premises, "office")
        with self.assertRaises(ParameterError):
            parameters.parse({"premises": "x", "area_m2": 10})
        with self.assertRaises(ParameterError):
            parameters.parse({"premises": "office"})

    def test_results(self):
        m = ElectrificationModule()
        r = m.compute(m.parse({"premises": "office", "area_m2": 120}), self.requirements())
        self.assertEqual((r.degree, r.reference_kva, r.degree_coefficient), ("high", 12.2, 0.8))
        self.assertEqual(r.boards[0]["count_coefficient"], 0.7)
        self.assertEqual(m.warnings(None, r), [])

    def test_a_higher_declared_simultaneity_is_warned(self):
        m = ElectrificationModule()
        r = m.compute(m.parse({"premises": "office", "area_m2": 120}), self.requirements(declared=0.9))
        self.assertEqual(len(m.warnings(None, r)), 1)

    def test_superior_degree_has_no_reference(self):
        m = ElectrificationModule()
        r = m.compute(m.parse({"premises": "dwelling", "area_m2": 500}), self.requirements())
        self.assertIsNone(r.reference_kva)


if __name__ == "__main__":
    unittest.main()
