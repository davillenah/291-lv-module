"""CHG-038: material and insulation per group of cables (the incomers, a kind of load) and per feeder."""
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.parameters import ParameterReader
from lvharness.modules.design_basis import parameters as basis
from lvharness.shared.feeder import cable_criteria
from lvharness.shared.feeder_inputs import Feeder, read_feeder

CRITERIA = {"conductor_material": "copper", "insulation": "PVC",
            "cable_by_group": {"incomer": {"conductor_material": "aluminium", "insulation": "XLPE"}, "hvac": {"conductor_material": "aluminium"}}}
PLAIN = Feeder("X", "specific_use", 10, "E", 1, 1, 2, True, 0, "", "", "")


class GroupTest(unittest.TestCase):
    def test_feeder_over_group_over_project(self):
        self.assertEqual(cable_criteria(CRITERIA, PLAIN, "incomer")["conductor_material"], "aluminium")
        self.assertEqual(cable_criteria(CRITERIA, PLAIN, "incomer")["insulation"], "XLPE")
        self.assertEqual((cable_criteria(CRITERIA, PLAIN, "hvac")["conductor_material"], cable_criteria(CRITERIA, PLAIN, "hvac")["insulation"]),
                         ("aluminium", "PVC"))
        self.assertEqual(cable_criteria(CRITERIA, PLAIN, "lighting")["conductor_material"], "copper")
        own = Feeder("X", "specific_use", 10, "E", 1, 1, 2, True, 0, "", "", "", material="copper", insulation="XLPE")
        self.assertEqual(cable_criteria(CRITERIA, own, "incomer")["conductor_material"], "copper")

    def test_inputs_are_checked(self):
        with self.assertRaises(ParameterError):
            basis._cable_by_group(ParameterReader({"cable_by_group": {"roof": {}}}, "design-basis"))
        with self.assertRaises(ParameterError):
            basis._cable_by_group(ParameterReader({"cable_by_group": {"incomer": {"insulation": "EPR"}}}, "design-basis"))
        raw = {"circuit": "X", "section_type": "specific_use", "length_m": 10, "method": "E", "grouped_circuits": 1, "parallel": 1,
               "conductor_class": 2, "neutral": True, "material": "gold"}
        with self.assertRaises(ParameterError):
            read_feeder(ParameterReader(raw, "feeder-sizing"))


if __name__ == "__main__":
    unittest.main()
