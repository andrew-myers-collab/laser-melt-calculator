import unittest

from lasermelt import units


class UnitTests(unittest.TestCase):
    def test_um_and_speed(self):
        self.assertAlmostEqual(units.um_to_m(80), 8e-5)
        self.assertAlmostEqual(units.mm_s_to_m_s(800), 0.8)

    def test_intensity(self):
        self.assertAlmostEqual(units.w_m2_to_w_cm2(1e10), 1e6)
        self.assertAlmostEqual(units.w_m2_to_mw_cm2(1e10), 1.0)

    def test_energy_density(self):
        self.assertAlmostEqual(units.j_m3_to_j_mm3(8.333e10), 83.33)
        self.assertAlmostEqual(units.j_m_to_j_mm(250), 0.25)
        self.assertAlmostEqual(units.j_m2_to_j_mm2(2.5e6), 2.5)

    def test_round_trip(self):
        self.assertAlmostEqual(units.m_to_um(units.um_to_m(45.0)), 45.0)
