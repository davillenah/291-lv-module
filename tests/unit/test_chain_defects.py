"""CHG-023: defects of the chain found on a real run."""
import copy
import tempfile
import unittest

from lvharness.core.errors import ParameterError
from lvharness.core.input_check import mismatches
from lvharness.core.storage import read_json
from lvharness.modules.design_basis import parameters
from lvharness.modules.design_basis.module import DesignBasisModule
from tests.integration.test_examples import EXAMPLES, run
from tests.support import ROOT

BASIS = read_json(EXAMPLES / "commercial-building" / "inputs" / "design-basis.json")


class ChainTest(unittest.TestCase):
    def test_an_unknown_short_circuit_level_goes_on_with_the_assumed_one_and_blocks(self):
        raw = copy.deepcopy(BASIS)
        raw["supply"]["short_circuit"]["level_ka"] = None
        with self.assertRaisesRegex(ParameterError, "assumed_level_ka"):
            parameters.parse(raw)
        raw["supply"]["short_circuit"]["assumed_level_ka"] = 20
        p = parameters.parse(raw)
        self.assertEqual((p.supply.short_circuit_ka, p.supply.short_circuit_assumed), (20, True))
        self.assertTrue(DesignBasisModule().blockers(p, p))
        self.assertEqual(mismatches("design-basis", raw), [])

    def test_the_cable_list_does_not_need_the_protection(self):
        manifest = read_json(ROOT / "src" / "lvharness" / "modules" / "cable_list" / "manifest.json")
        self.assertNotIn("protection.devices", manifest["requires"])
        self.assertIn("protection.devices", manifest["optional"])

    def test_every_incomer_reports_its_voltage_drop_and_sun_exposure_is_a_known_key(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
            by = {r.module_id: r for r in reports}
            incomers = by["board-incomers"].envelope.values()["incomers.sections"]
            self.assertTrue(all(isinstance(i["drop_pct"], float) and i["drop_pct"] > 0 for i in incomers))
            self.assertFalse([w for r in reports for w in r.warnings if "sun_exposed" in w])


if __name__ == "__main__":
    unittest.main()
