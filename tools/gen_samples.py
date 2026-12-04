"""Write the synthetic sample files. Standard library only, no random numbers.

Expected values come from the formulas typed again here, apart from lasermelt.
The C01 values are typed constants.
"""

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE = "illustrative, not for design"
MATERIALS = [
    ("DEMO-STEEL-LIKE", 7900, 500, 20, 1430, 270000),
    ("DEMO-AL-LIKE", 2700, 900, 150, 660, 397000),
    ("DEMO-TI-LIKE", 4400, 550, 7, 1650, 370000),
]
CASE_COLS = ["case", "material", "power_W", "speed_mm_s", "spot_um", "absorptivity",
             "hatch_um", "layer_um", "t0_C"]
CASES = [
    ("C01", "DEMO-STEEL-LIKE", 200, 800, 80, 0.35, 100, 30, 25),
    ("C02", "DEMO-STEEL-LIKE", 200, 1600, 80, 0.35, 100, 30, 25),
    ("C03", "DEMO-AL-LIKE", 300, 1000, 100, 0.10, 120, 40, 25),
    ("C04", "DEMO-AL-LIKE", 300, 2000, 100, 0.10, 120, 40, 25),
    ("C05", "DEMO-TI-LIKE", 150, 700, 70, 0.40, 90, 30, 25),
    ("C06", "DEMO-TI-LIKE", 150, 1400, 70, 0.40, "", "", 25),
]
DEFECTS = [
    ("D01", "DEMO-STEEL-LIKE", 200, 800, 80, 1.2, 100, 30, 25),
    ("D02", "DEMO-UNKNOWN", 200, 800, 80, 0.35, 100, 30, 25),
    ("D03", "DEMO-STEEL-LIKE", 200, 0, 80, 0.35, 100, 30, 25),
    ("D04", "DEMO-STEEL-LIKE", 200, 800, 80, 0.35, 100, 30, 2000),
    ("D05", "DEMO-STEEL-LIKE", 200, 800, 80, 0.35, 100, "", 25),
    ("D06", "DEMO-STEEL-LIKE", 200, 800, 80, 0.99, 100, 30, 25),
    ("D07", "DEMO-STEEL-LIKE", 200, 800, 5, 0.35, 100, 30, 25),
]
DEFECT_CHECKS = {"D01": ["IN003"], "D02": ["IN001"], "D03": ["IN002"], "D04": ["IN004"],
                 "D05": ["IN007"], "D06": ["IN008"], "D07": ["IN009"]}
C01_EXPECTED = {
    "alpha_m2_s": 5.063e-6, "t_i_s": 1.000e-4, "tau_s": 7.900e-5, "ti_over_tau": 1.266,
    "l_d_um": 45.00, "pe": 6.320, "p_abs_W": 70.00, "i0_W_cm2": 7.958e6,
    "e_line_J_mm": 0.2500, "ved_J_mm3": 83.33, "h_m_J_mm3": 7.683, "r_m": 3.796, "nh": 13.98,
}


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def expected_case(case, mats):
    """Independent calculation for C02 to C06 (alpha, VED, NH)."""
    _, name, p, v, d, a, h, t, t0 = case
    _, rho, cp, k, tm, lf = mats[name]
    alpha = k / (rho * cp)
    w = d * 1e-6 / 2
    hs = rho * cp * (tm - t0)
    nh = a * p / (hs * math.sqrt(math.pi * alpha * v * 1e-3 * w ** 3))
    ved = None if h == "" or t == "" else p / (v * h * 1e-3 * t * 1e-3)
    return {"alpha_m2_s": alpha, "ved_J_mm3": ved, "nh": nh}


def main():
    write_csv(ROOT / "lasermelt" / "data" / "materials.csv",
              ["name", "density_kg_m3", "cp_J_kgK", "k_W_mK", "t_melt_C", "latent_J_kg", "note"],
              [m + (NOTE,) for m in MATERIALS])
    write_csv(ROOT / "samples" / "cases.csv", CASE_COLS, CASES)
    write_csv(ROOT / "samples" / "defects.csv", CASE_COLS, DEFECTS)
    mats = {m[0]: m for m in MATERIALS}
    expected = {"C01": C01_EXPECTED}
    for c in CASES[1:]:
        expected[c[0]] = {k: (float("%.5g" % v) if v is not None else None)
                          for k, v in expected_case(c, mats).items()}
    for k, ids in DEFECT_CHECKS.items():
        expected[k] = {"checks": ids}
    (ROOT / "samples" / "expected.json").write_text(
        json.dumps(expected, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
