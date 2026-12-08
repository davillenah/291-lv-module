import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.cable_list import parameters
from lvharness.modules.cable_list.module import CableListModule, conductors


def feeder(circuit, section, phases=3, neutral=True, length=10.0, parallel=1):
    return {"circuit": circuit, "board": "B", "material": "copper", "insulation": "XLPE", "phases": phases, "section_mm2": section, "pe_mm2": section,
            "neutral_mm2": section if neutral else 0.0, "parallel": parallel, "length_m": length, "ib_a": 10.0}


def requirements(feeders):
    return {"feeders.sections": feeders, "voltage_drop.circuits": [{"circuit": f["circuit"], "drop_pct": 1.5} for f in feeders],
            "protection.devices": [{"circuit": "A", "type": "mcb", "curve": "C", "in_a": 16}]}


class CableListTest(unittest.TestCase):
    def test_cores(self):
        self.assertEqual((conductors(feeder("A", 4)), conductors(feeder("A", 4, neutral=False)), conductors(feeder("A", 4, phases=1))), (5, 4, 3))

    def test_allowance_is_bounded(self):
        for raw in ({}, {"length_allowance_pct": -1}, {"length_allowance_pct": 60}):
            with self.assertRaises(ParameterError):
                parameters.parse(raw)

    def test_purchase_length_counts_cores_parallel_and_allowance(self):
        m = CableListModule()
        r = m.compute(m.parse({"length_allowance_pct": 10}), requirements([feeder("A", 4, length=10, parallel=2)]))
        self.assertAlmostEqual(r.rows[0]["purchase_m"], 10 * 1.1 * 2 * 5)
        self.assertEqual(r.rows[0]["protection"], "mcb C 16 A")

    def test_totals_group_by_section(self):
        m = CableListModule()
        r = m.compute(m.parse({"length_allowance_pct": 0}), requirements([feeder("A", 4, length=10), feeder("B", 4, length=5), feeder("C", 6, length=7)]))
        self.assertEqual([(t["section_mm2"], t["length_m"]) for t in r.totals], [(4, 15.0), (6, 7.0)])

    def test_a_circuit_without_drop_is_rejected(self):
        m = CableListModule()
        req = requirements([feeder("A", 4)])
        req["voltage_drop.circuits"] = []
        with self.assertRaisesRegex(ParameterError, "no circuit"):
            m.compute(m.parse({"length_allowance_pct": 0}), req)


if __name__ == "__main__":
    unittest.main()
