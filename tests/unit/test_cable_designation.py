"""CHG-045: one designation of a cable for the cable list and the documents of each board; a separate protective conductor."""
import unittest

from lvharness.modules.board_documents import domain
from lvharness.modules.cable_list.module import CableListModule, cable_name
from lvharness.shared import designation

FEEDER = dict(circuit="C1", board="B", material="aluminium", insulation="PVC", phases=3, section_mm2=25.0, neutral_mm2=25.0, pe_mm2=16.0,
              parallel=1, length_m=20.0, ib_a=60.0)


def schedule(**extra):
    module = CableListModule()
    r = module.compute(module.parse({"length_allowance_pct": 0}), {"feeders.sections": [{**FEEDER, **extra}],
                                                                   "voltage_drop.circuits": [{"circuit": "C1", "drop_pct": 1.0}]})
    return r.rows[0], {t["section_mm2"]: t["length_m"] for t in r.totals}


class DesignationTest(unittest.TestCase):
    def test_both_documents_share_one_function(self):
        self.assertIs(domain.cable_spec, designation.cable_spec)

    def test_four_equal_cores_and_a_separate_protective_conductor(self):
        row, totals = schedule(pe_separate=True)
        self.assertEqual((row["cores"], cable_name(row)), (4, "4×25 + PE(1×16)"))
        self.assertEqual(totals, {25.0: 20.0, 16.0: 20.0})
        row, totals = schedule()
        self.assertEqual((row["cores"], cable_name(row)), (5, "4×25/PE16"))
        self.assertEqual(totals, {25.0: 20.0})


if __name__ == "__main__":
    unittest.main()
