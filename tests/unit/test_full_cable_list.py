"""CHG-046: the cable list has the incomers of the boards, the origin, destination and route of every cable."""
import tempfile
import unittest

from tests.integration.test_examples import run


class FullListTest(unittest.TestCase):
    def test_incomers_come_first_with_their_origin_and_circuits_name_their_load(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
        rows = next(r for r in reports if r.module_id == "cable-list").envelope.values()["cables.schedule"]["rows"]
        incomers = [r for r in rows if r["kind"] == "incomer"]
        self.assertEqual([(r["origin"], r["destination"]) for r in incomers], [("", "TG"), ("TG", "TS1")])
        self.assertEqual(rows[:len(incomers)], incomers)
        first = next(r for r in rows if r["circuit"] == "TG-1")
        self.assertEqual((first["origin"], first["destination"]), ("TG", "Iluminación planta baja"))
        self.assertTrue(all("route" in r for r in rows))


if __name__ == "__main__":
    unittest.main()
