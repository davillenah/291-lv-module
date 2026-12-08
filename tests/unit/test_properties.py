"""Invariants of the pure formulas over many generated inputs (seeded, standard library only).

Ported from the property tests of EPC-291 (voltage drop, short circuit, section choice). No norm value is used:
every input is generated, and each test states a property that has to hold for all of them.
"""
import math
import random
import unittest

from lvharness.modules.short_circuit import domain as sc
from lvharness.shared import voltage
from lvharness.shared.backup import first_at_least

SAMPLES = 300
KAPPA_BASE, KAPPA_GAIN, KAPPA_EXP = 1.02, 0.98, -3.0  # the shape of the IEC 60909 curve, used only to test its behaviour


def drop_cases(seed):
    rng = random.Random(seed)
    for _ in range(SAMPLES):
        yield dict(ib_a=rng.uniform(0.5, 800), length_m=rng.uniform(1, 2000), r_ohm_km=rng.uniform(0.01, 20), x_ohm_km=rng.uniform(0, 0.2),
                   power_factor=rng.uniform(0.5, 0.999))


def fault_cases(seed):
    rng = random.Random(seed)
    for _ in range(SAMPLES):
        yield rng.uniform(100, 700), rng.uniform(0.95, 1.1), rng.uniform(0.0001, 0.5), rng.uniform(0.0001, 0.5)


class VoltageDropProperties(unittest.TestCase):
    def test_more_current_length_or_resistance_never_lowers_the_drop(self):
        for c in drop_cases(1):
            base = voltage.drop_v(phases=3, **c)
            for key in ("ib_a", "length_m", "r_ohm_km"):
                with self.subTest(case=c, grown=key):
                    self.assertGreaterEqual(voltage.drop_v(phases=3, **dict(c, **{key: c[key] * 1.5})), base)

    def test_the_drop_is_linear_in_current_and_length(self):
        for c in drop_cases(2):
            base = voltage.drop_v(phases=1, **c)
            for key in ("ib_a", "length_m"):
                with self.subTest(case=c, scaled=key):
                    self.assertAlmostEqual(voltage.drop_v(phases=1, **dict(c, **{key: c[key] * 3})), 3 * base, delta=base * 1e-9)

    def test_three_phase_over_single_phase_is_root_three_over_two(self):
        for c in drop_cases(3):
            with self.subTest(case=c):
                self.assertAlmostEqual(voltage.drop_v(phases=3, **c) / voltage.drop_v(phases=1, **c), math.sqrt(3) / 2, places=9)

    def test_parallel_conductors_share_the_drop(self):
        for c in drop_cases(4):
            with self.subTest(case=c):
                self.assertAlmostEqual(voltage.drop_v(phases=3, parallel=2, **c) * 2, voltage.drop_v(phases=3, **c), delta=1e-9)

    def test_the_percentage_is_the_volts_over_the_reference_voltage(self):
        self.assertAlmostEqual(voltage.drop_pct(12.0, 3, 400.0, 230.0), 3.0)
        self.assertAlmostEqual(voltage.drop_pct(6.9, 1, 400.0, 230.0), 3.0)


class FaultCurrentProperties(unittest.TestCase):
    def test_a_larger_impedance_never_raises_the_fault_current(self):
        for un, c, r, x in fault_cases(1):
            with self.subTest(un=un, r=r, x=x):
                self.assertLess(sc.ik_a(un, c, r * 2, x * 2), sc.ik_a(un, c, r, x))

    def test_the_current_is_linear_in_voltage_and_in_c(self):
        for un, c, r, x in fault_cases(2):
            base = sc.ik_a(un, c, r, x)
            with self.subTest(un=un):
                self.assertAlmostEqual(sc.ik_a(un * 3, c, r, x), 3 * base, delta=1e-9 * base)
                self.assertAlmostEqual(sc.ik_a(un, c * 2, r, x), 2 * base, delta=1e-9 * base)

    def test_scaling_both_parts_of_the_impedance_scales_the_current_inversely(self):
        for un, c, r, x in fault_cases(3):
            with self.subTest(r=r, x=x):
                self.assertAlmostEqual(sc.ik_a(un, c, r * 5, x * 5) * 5, sc.ik_a(un, c, r, x), delta=1e-9 * sc.ik_a(un, c, r, x))

    def test_kappa_stays_between_its_limits_and_falls_as_resistance_rises(self):
        rng = random.Random(4)
        for _ in range(SAMPLES):
            x, r = rng.uniform(0.001, 1.0), rng.uniform(0.0, 2.0)
            with self.subTest(r=r, x=x):
                k = sc.kappa(r, x, KAPPA_BASE, KAPPA_GAIN, KAPPA_EXP)
                self.assertTrue(1.02 <= k <= 2.0)
                self.assertGreaterEqual(k, sc.kappa(r * 1.5, x, KAPPA_BASE, KAPPA_GAIN, KAPPA_EXP))

    def test_the_network_impedance_gives_back_its_fault_current(self):
        rng = random.Random(5)
        for _ in range(SAMPLES):
            un, c, ik, x_r = rng.uniform(200, 700), rng.uniform(0.95, 1.1), rng.uniform(500, 60000), rng.uniform(0.1, 10)
            r, x = sc.network_impedance(un, c, ik, x_r)
            with self.subTest(un=un, ik=ik):
                self.assertAlmostEqual(sc.ik_a(un, c, r, x), ik, delta=1e-9 * ik)
                self.assertAlmostEqual(x / r, x_r, places=9)


class SectionChoiceProperties(unittest.TestCase):
    def lists(self, seed):
        rng = random.Random(seed)
        for _ in range(SAMPLES):
            sections = sorted({round(rng.uniform(0.5, 400), 1) for _ in range(rng.randint(1, 12))})
            rng.shuffle(sections)
            yield rng.uniform(0.1, max(sections)), sections

    def test_the_choice_is_listed_not_below_the_minimum_and_the_smallest_that_does(self):
        for s_min, sections in self.lists(1):
            chosen = first_at_least(sections, s_min)
            with self.subTest(s_min=s_min):
                self.assertIn(chosen, sections)
                self.assertGreaterEqual(chosen, s_min - 1e-9)
                self.assertFalse([s for s in sections if s_min <= s < chosen])

    def test_a_larger_minimum_never_gives_a_smaller_section_and_the_order_does_not_matter(self):
        for s_min, sections in self.lists(2):
            bigger = min(max(sections), s_min * 1.7)
            with self.subTest(s_min=s_min):
                self.assertGreaterEqual(first_at_least(sections, bigger), first_at_least(sections, s_min))
                self.assertEqual(first_at_least(sections, s_min), first_at_least(sorted(sections), s_min))


if __name__ == "__main__":
    unittest.main()


class HarmonicsAndVolumeTest(unittest.TestCase):
    def test_thd_and_d_convert_into_each_other(self):
        from lvharness.shared import conductors as c
        spectrum = {1: 100.0, 3: 30.0, 5: 20.0, 7: 10.0}
        thd, d = c.thd_pct(spectrum), c.distortion_d_pct(spectrum)
        self.assertAlmostEqual(c.thd_from_d(d / 100) * 100, thd, places=9)
        self.assertAlmostEqual(c.d_from_thd(thd / 100) * 100, d, places=9)
        self.assertLess(thd, d)

    def test_a_spectrum_needs_its_fundamental_and_a_thd_below_one(self):
        from lvharness.shared import conductors as c
        for bad in ({3: 10.0}, {}):
            with self.assertRaises(ValueError):
                c.thd_pct(bad)
        with self.assertRaises(ValueError):
            c.d_from_thd(1.0)

    def test_combustible_volume(self):
        from lvharness.shared import conductors as c
        self.assertAlmostEqual(c.combustible_volume_dm3_per_m(20, [4] * 4), math.pi * 400 / 4000 - 0.016)
        with self.assertRaises(ValueError):
            c.combustible_volume_dm3_per_m(0, [4])
