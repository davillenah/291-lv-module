import copy
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.storage import read_json
from lvharness.modules.socket_outlets import domain, parameters
from lvharness.modules.socket_outlets.module import SocketOutletsModule
from tests.support import ROOT

RAW = read_json(ROOT / "examples" / "commercial-building" / "inputs" / "socket-outlets.json")
RULE = {"use": "x", "basis": "area", "per_unit": 9, "minimum": 2, "family": "TUG", "wet": False, "small_room_below_m2": None, "small_room_minimum": None, "narrow_per_m": None}


def room(use, length=5, width=4, **change):
    return {"id": "R", "name": "", "use": use, "length_m": length, "width_m": width, "narrow": False, "wet": None, "count": 0, "special_use": False, **change}


def run(rooms, section="771", height=0.3):
    m = SocketOutletsModule()
    return m.compute(m.parse({"norm_section": section, "mounting_height_m": height, "rooms": rooms}), {"supply.system": {}})


class DomainTest(unittest.TestCase):
    def test_by_area_with_minimum(self):
        self.assertEqual(domain.required_outlets(RULE, 5, 4), 3)  # 20 m2 / 9 -> 3
        self.assertEqual(domain.required_outlets(RULE, 2, 2), 2)

    def test_by_perimeter_length_and_fixed(self):
        self.assertEqual(domain.required_outlets({**RULE, "basis": "perimeter", "per_unit": 6}, 5, 4), 3)
        self.assertEqual(domain.required_outlets({**RULE, "basis": "length", "per_unit": 5, "minimum": 1}, 14, 1.5), 3)
        self.assertEqual(domain.required_outlets({**RULE, "basis": "fixed", "minimum": 5}, 100, 100), 5)

    def test_small_room_and_narrow_corridor(self):
        small = {**RULE, "small_room_below_m2": 10, "small_room_minimum": 2, "minimum": 3, "basis": "fixed"}
        self.assertEqual(domain.effective_rule(small, False, 9)["minimum"], 2)
        self.assertEqual(domain.effective_rule(small, False, 12)["minimum"], 3)
        corridor = {**RULE, "narrow_per_m": 10}
        self.assertEqual(domain.effective_rule(corridor, True, 20)["basis"], "perimeter")
        self.assertEqual(domain.effective_rule(corridor, False, 20)["basis"], "area")

    def test_height_limits(self):
        self.assertTrue(domain.height_complies(0.3, 0.2, 0.3))
        self.assertFalse(domain.height_complies(0.35, 0.2, 0.3))
        self.assertTrue(domain.height_complies(1.2, 0.15, None))


class ModuleTest(unittest.TestCase):
    def test_example_is_valid(self):
        self.assertEqual(len(parameters.parse(RAW).rooms), 4)  # the private office matches a room of the lighting example

    def test_invalid_inputs(self):
        for change in ({"norm_section": "999"}, {"rooms": []}, {"rooms": [room("office"), room("office")]}):
            with self.subTest(change=change), self.assertRaises(ParameterError):
                parameters.parse({**copy.deepcopy(RAW), **change})

    def test_office_follows_one_outlet_per_9_m2(self):
        r = run([room("office", 12, 8)])
        self.assertEqual(r.rooms[0]["required"], 11)
        self.assertEqual(r.rooms[0]["load_va"], 1100)

    def test_the_project_may_fix_the_count(self):
        self.assertEqual(run([room("office", count=20)]).rooms[0]["required"], 20)

    def test_special_use_outlets_are_their_own_circuit(self):
        r = run([room("general", special_use=True, count=3)]).rooms[0]
        self.assertEqual((r["family"], r["circuits_min"]), ("TUE", 3))

    def test_mounting_height_by_section(self):
        self.assertTrue(run([room("office")], "770", 0.25).rooms[0]["complies"])
        low = run([room("office")], "770", 0.1).rooms[0]
        self.assertFalse(low["complies"])
        self.assertEqual(len(SocketOutletsModule().blockers(None, run([room("office")], "770", 0.1))), 1)

    def test_a_wet_room_needs_a_higher_box(self):
        self.assertFalse(run([room("bathroom", 2, 2)], "771", 0.16).rooms[0]["wet_ok"])
        self.assertTrue(run([room("bathroom", 2, 2)], "771", 0.25).rooms[0]["wet_ok"])

    def test_an_unknown_use_is_rejected(self):
        with self.assertRaisesRegex(ParameterError, "no rule"):
            run([room("spaceship")])


if __name__ == "__main__":
    unittest.main()


class OutletPlacementTest(unittest.TestCase):
    """CHG-020: outlets placed along the walls, clear of corners and openings (port of epc_receptacles.layout)."""

    def test_outlets_share_the_perimeter_evenly_and_keep_clear_of_corners(self):
        from lvharness.modules.socket_outlets import domain
        placed = domain.positions(4, 2, 4, 0.3, 0.3)
        self.assertEqual([p["wall"] for p in placed], ["south", "east", "north", "west"])  # 1.5, 4.5, 7.5, 10.5 m of 12
        self.assertEqual([(p["x_m"], p["y_m"]) for p in placed], [(1.5, 0.0), (4.0, 0.5), (2.5, 2.0), (0.0, 1.5)])
        self.assertTrue(all(p["z_m"] == 0.3 and p["free"] for p in placed))

    def test_an_outlet_in_a_door_moves_to_the_nearest_free_point(self):
        from lvharness.modules.socket_outlets import domain
        placed = domain.positions(4, 2, 4, 0.3, 0.3, openings=[("south", 1.2, 0.9)], opening_m=0.15)
        self.assertAlmostEqual(placed[0]["x_m"], 1.05)  # 1.5 sits in the door 1.2-2.1; its near edge less 0.15

    def test_a_wall_without_a_free_point_is_flagged(self):
        from lvharness.modules.socket_outlets import domain
        placed = domain.positions(1, 1, 1, 0.3, 0.3, openings=[("north", 0.0, 1.0)], opening_m=0.1)  # s = 2 m: north
        self.assertFalse(placed[0]["free"])

    def test_a_short_wall_takes_its_middle(self):
        from lvharness.modules.socket_outlets import domain
        self.assertEqual(domain.clear_of_corners(0.1, 0.5, 0.3), 0.25)
