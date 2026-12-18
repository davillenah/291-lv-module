"""CHG-035: a final circuit is sized and checked with the voltage drop accumulated from the origin."""
import tempfile
import unittest

from lvharness.shared import voltage
from tests.integration.test_examples import run

SYSTEM = {"phases": 3, "nominal_voltage_v": 400, "phase_voltage_v": 230}


def incomer(board, source, length):
    return {"circuit": board, "fed_from": source, "ib_a": 40, "length_m": length, "r_ohm_km": 3.08, "x_ohm_km": 0.08, "parallel": 1}


class BusbarTest(unittest.TestCase):
    def test_the_drops_of_the_incomers_add_up_from_the_origin(self):
        drops = voltage.busbar_drops([incomer("A", "", 20), incomer("B", "A", 30)], {"A": 0.9, "B": 0.9}, SYSTEM)
        self.assertAlmostEqual(drops["B"][1], drops["A"][0] + drops["B"][0])
        self.assertEqual(drops["A"][0], drops["A"][1])


class ExampleTest(unittest.TestCase):
    def test_every_final_circuit_keeps_its_limit_from_the_origin(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
            values = {r.module_id: r.envelope.values() for r in reports}
            busbar = {b["board"]: b["accumulated_pct"] for b in values["voltage-drop"]["voltage_drop.boards"]}
            for row in values["voltage-drop"]["voltage_drop.circuits"]:
                with self.subTest(circuit=row["circuit"]):
                    self.assertLessEqual(row["accumulated_pct"], row["limit_pct"] + 1e-9)
                    if row["upstream_pct"]:
                        self.assertAlmostEqual(row["upstream_pct"], busbar[row["circuit"].split("-")[0]])


if __name__ == "__main__":
    unittest.main()
