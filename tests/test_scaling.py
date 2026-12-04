import unittest

from lasermelt import physics
from tests.helpers import C01, STEEL


def run(**kw):
    return physics.compute(dict(C01, **kw), STEEL)


class ScalingTests(unittest.TestCase):
    def test_ved_halves_when_speed_doubles(self):
        self.assertAlmostEqual(run(speed_mm_s=1600.0)["ved_J_mm3"] * 2,
                               run()["ved_J_mm3"])

    def test_intensity_quarters_when_spot_doubles(self):
        self.assertAlmostEqual(run(spot_um=160.0)["i0_W_cm2"] * 4, run()["i0_W_cm2"])

    def test_tau_scales_with_d_squared(self):
        self.assertAlmostEqual(run(spot_um=160.0)["tau_s"], 4 * run()["tau_s"])

    def test_absorbed_power_linear_in_a(self):
        self.assertAlmostEqual(run(absorptivity=0.7)["p_abs_W"], 2 * run()["p_abs_W"])
