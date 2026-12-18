"""CHG-040: boards allocated to supply sources, each with its capacity and the load already on it."""
import tempfile
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.source_allocation import domain, parameters
from lvharness.modules.source_allocation.module import SourceAllocationModule
from tests.integration.test_examples import run

LOADS = {"loads.boards": [{"id": "B1", "current_a": 100.0}, {"id": "B2", "current_a": 60.0}, {"id": "B3", "current_a": 10.0}]}
DEVICES = {"protection.devices": [{"board": "B1", "type": "mccb", "in_a": 125}, {"board": "B2", "type": "mccb", "in_a": 80}]}
RAW = {"sources": [{"id": "S1", "kind": "busway", "capacity_a": 200, "existing_ib_a": 30, "existing_in_a": 40}],
       "allocation": [{"board": "B1", "source": "S1"}, {"board": "B2", "source": "S1"}]}


def compute(raw=RAW, devices=DEVICES):
    module = SourceAllocationModule()
    return module, module.compute(module.parse(raw), {**LOADS, **devices})


class AllocationTest(unittest.TestCase):
    def test_design_currents_and_rated_currents_are_summed_with_the_existing_load(self):
        module, r = compute()
        s = r.sources[0]
        self.assertEqual((s["ib_a"], s["in_a"], s["ib_ok"], s["in_ok"]), (190.0, 245.0, True, False))
        self.assertEqual(r.unallocated, ("B3",))
        self.assertEqual(module.blockers(None, r), [])
        self.assertEqual(len(module.warnings(None, r)), 1)

    def test_an_overloaded_source_blocks_and_missing_protections_leave_the_sum_unknown(self):
        raw = {**RAW, "sources": [{**RAW["sources"][0], "capacity_a": 150}]}
        module, r = compute(raw, {})
        self.assertFalse(r.sources[0]["ib_ok"])
        self.assertIsNone(r.sources[0]["in_ok"])
        self.assertEqual(len(module.blockers(None, r)), 1)
        self.assertEqual(domain.source_load(100, 0, 0, [])["ib_a"], 0)

    def test_inputs_are_checked(self):
        for bad in ({**RAW, "allocation": [{"board": "B1", "source": "S9"}]},
                    {**RAW, "allocation": [{"board": "B1", "source": "S1"}, {"board": "B1", "source": "S1"}]},
                    {**RAW, "sources": [{**RAW["sources"][0], "kind": "solar"}]}):
            with self.assertRaises(ParameterError):
                parameters.parse(bad)
        with self.assertRaises(ParameterError):
            compute({**RAW, "allocation": [{"board": "B9", "source": "S1"}]})

    def test_the_example_allocates_its_main_board(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
        values = next(r for r in reports if r.module_id == "source-allocation").envelope.values()
        source = values["sources.allocation"][0]
        self.assertEqual([b["board"] for b in source["boards"]], ["TG"])
        self.assertTrue(source["ib_ok"])


if __name__ == "__main__":
    unittest.main()
