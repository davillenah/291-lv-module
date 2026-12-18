"""CHG-037: residual-current devices in series must discriminate by sensitivity and by delay."""
import tempfile
import unittest

from lvharness.core.errors import ParameterError
from lvharness.modules.protection_selectivity import domain, parameters
from tests.integration.test_examples import run

DEVICE = {"id": "Q1", "circuit": "C1", "type": "mcb", "curve": "C", "in_a": 16, "icu_ka": 10, "let_through_i2t_a2s": 1000, "rcd_ma": 30}


class DiscriminationTest(unittest.TestCase):
    def test_the_upper_device_must_be_less_sensitive_and_wait_longer(self):
        self.assertTrue(domain.rcd_discrimination(300, 130, 30, 0, 3)["ok"])
        self.assertEqual(domain.rcd_discrimination(300, 0, 30, 0, 3), dict(ratio_ok=True, delay_ok=False, ok=False))
        self.assertEqual(domain.rcd_discrimination(30, 130, 30, 0, 3), dict(ratio_ok=False, delay_ok=True, ok=False))
        self.assertFalse(domain.rcd_discrimination(1000, 130, 300, 130, 3)["ok"])  # two type S in series

    def test_the_delay_of_each_kind(self):
        self.assertEqual(domain.rcd_delay_ms("", 130), 0)
        self.assertEqual(domain.rcd_delay_ms("S", 130), 130)
        self.assertEqual(domain.rcd_delay_ms(300.0, 130), 300)

    def test_the_delay_is_read_and_checked(self):
        parse = lambda **extra: parameters.parse({"devices": [dict(DEVICE, **extra)]}).devices[0]  # noqa: E731
        self.assertEqual(parse().rcd_delay, "")
        self.assertEqual(parse(rcd_delay="S").rcd_delay, "S")
        self.assertEqual(parse(rcd_delay=300).rcd_delay, 300.0)
        for wrong in ({"rcd_delay": "T"}, {"rcd_delay": -5}, {"rcd_delay": "S", "rcd_ma": 0}):
            with self.assertRaises(ParameterError):
                parse(**wrong)


class ExampleTest(unittest.TestCase):
    def test_the_main_device_of_the_example_discriminates_with_every_device_below(self):
        with tempfile.TemporaryDirectory() as temp:
            _, reports = run("commercial-building", "es", temp)
            devices = next(r.envelope.values() for r in reports if r.module_id == "protection-selectivity")["protection.devices"]
            chained = [d for d in devices if "rcd_selectivity" in d]
            self.assertTrue(chained)
            self.assertTrue(all(d["rcd_selectivity"]["upstream"] == "Q-MAIN" and d["rcd_selectivity"]["ok"] for d in chained))


if __name__ == "__main__":
    unittest.main()
