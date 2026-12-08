import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.board_thermal import parameters
from lvharness.modules.board_thermal.module import BoardThermalModule
from lvharness.shared import backup

K_TABLE = [(10, 0.5), (6, 0.6), (4, 0.7), (2, 0.8)]
POLE = [(10, 3.0), (16, 3.5), (25, 4.5), (125, 20.0)]


class DomainTest(unittest.TestCase):
    def test_k_by_number_of_circuits(self):
        self.assertEqual([backup.circuits_factor(n, K_TABLE) for n in (1, 2, 3, 4, 5, 6, 9, 10, 30)], [1.0, 0.8, 0.8, 0.7, 0.7, 0.6, 0.6, 0.5, 0.5])

    def test_power_per_pole(self):
        self.assertEqual(backup.per_pole_w(16, POLE), 3.5)
        self.assertEqual(backup.per_pole_w(17, POLE), 4.5)
        self.assertIsNone(backup.per_pole_w(160, POLE))

    def test_board_dissipation(self):
        p_dp, total = backup.board_dissipation_w(4.5, 4, [(3.5, 2), (3.5, 2)], 0.85, 0.8, 0.2, 10)
        self.assertAlmostEqual(p_dp, 0.85 ** 2 * 18 + 0.64 * 14)
        self.assertAlmostEqual(total, p_dp * 1.2 + 10)


def requirements(in_main=25, n=3):
    devices = [{"id": "Q0", "circuit": "", "in_a": in_main}] + [{"id": f"O{i}", "circuit": f"C{i}", "in_a": 16} for i in range(n)]
    return {"protection.devices": devices, "loads.boards": [{"id": "B"}],
            "loads.circuits": [{"id": f"C{i}", "board": "B", "phases": 1} for i in range(n)]}


class ModuleTest(unittest.TestCase):
    def run_it(self, admissible=100, req=None):
        m = BoardThermalModule()
        raw = {"enclosures": [{"board": "B", "main_device": "Q0", "admissible_w": admissible}]}
        return m, m.compute(m.parse(raw), req or requirements())

    def test_a_board_within_its_enclosure(self):
        _, r = self.run_it()
        self.assertTrue(r.rows[0]["complies"])
        self.assertEqual(r.rows[0]["circuits"], 3)

    def test_a_small_enclosure_fails_and_blocks(self):
        m, r = self.run_it(admissible=10)
        self.assertFalse(r.rows[0]["complies"])
        self.assertEqual(len(m.blockers(None, r)), 1)

    def test_a_device_above_the_table_is_rejected(self):
        with self.assertRaisesRegex(ParameterError, "above the tabulated"):
            self.run_it(req=requirements(in_main=160))

    def test_unknown_board_and_duplicates(self):
        m = BoardThermalModule()
        with self.assertRaisesRegex(ParameterError, "unknown"):
            m.compute(m.parse({"enclosures": [{"board": "X", "main_device": "Q0", "admissible_w": 5}]}), requirements())
        with self.assertRaisesRegex(ParameterError, "twice"):
            parameters.parse({"enclosures": [{"board": "B", "main_device": "Q0", "admissible_w": 5}] * 2})


if __name__ == "__main__":
    unittest.main()
