import math
import unittest

from lasermelt import physics
from tests.helpers import C01, STEEL, close4


class PhysicsTests(unittest.TestCase):
    def setUp(self):
        self.r = physics.compute(C01, STEEL)

    def test_alpha(self):
        close4(self, self.r["alpha_m2_s"], 5.063e-6)

    def test_interaction_time(self):
        close4(self, self.r["t_i_s"], 1.000e-4)

    def test_tau_and_ratio(self):
        close4(self, self.r["tau_s"], 7.900e-5)
        close4(self, self.r["ti_over_tau"], 1.266)

    def test_diffusion_length(self):
        close4(self, self.r["l_d_um"], 45.00)

    def test_peclet(self):
        close4(self, self.r["pe"], 6.320)

    def test_absorbed_power(self):
        close4(self, self.r["p_abs_W"], 70.00)

    def test_peak_intensity(self):
        close4(self, self.r["i0_W_cm2"], 7.958e6)
        close4(self, self.r["i0_MW_cm2"], 7.958)

    def test_mean_intensity(self):
        expected = (1 - math.exp(-2)) * 200 / (math.pi * (40e-4) ** 2)
        self.assertAlmostEqual(self.r["i_mean_W_cm2"] / expected, 1.0, places=9)

    def test_line_energy(self):
        close4(self, self.r["e_line_J_mm"], 0.2500)

    def test_areal_and_track(self):
        close4(self, self.r["e_areal_J_mm2"], 2.500)
        close4(self, self.r["e_track_J_mm2"], 3.125)

    def test_ved(self):
        close4(self, self.r["ved_J_mm3"], 83.33)

    def test_melt_enthalpy_and_ratio(self):
        close4(self, self.r["h_m_J_mm3"], 7.683)
        close4(self, self.r["r_m"], 3.796)

    def test_normalized_enthalpy(self):
        close4(self, self.r["nh"], 13.98)

    def test_nh_dimensionless(self):
        # cm, g, s units: P in erg/s, rho in g/cm3, cp in erg/(g K), k in erg/(s cm K)
        rho, cp, k = 7900e-3, 500e4, 20e5
        alpha = k / (rho * cp)
        h_s = rho * cp * (1430 - 25)
        nh = physics.normalized_enthalpy(0.35, 200e7, h_s, alpha, 80.0, 40e-4)
        self.assertAlmostEqual(nh / self.r["nh"], 1.0, places=9)
