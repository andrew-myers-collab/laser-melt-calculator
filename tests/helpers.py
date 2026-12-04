import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEEL = {"name": "DEMO-STEEL-LIKE", "density_kg_m3": 7900.0, "cp_J_kgK": 500.0,
         "k_W_mK": 20.0, "t_melt_C": 1430.0, "latent_J_kg": 270000.0}
C01 = {"case": "C01", "material": "DEMO-STEEL-LIKE", "power_W": 200.0, "speed_mm_s": 800.0,
       "spot_um": 80.0, "absorptivity": 0.35, "hatch_um": 100.0, "layer_um": 30.0,
       "t0_C": 25.0}


def sig4(x):
    """Round to 4 significant figures."""
    return float("%.4g" % x)


def close4(test, actual, expected):
    test.assertAlmostEqual(sig4(actual) / expected, 1.0, places=9)
