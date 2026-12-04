import csv
import unittest

from lasermelt import checks, materials
from tests.helpers import C01, ROOT

MATS, BAD = materials.load_materials()


def ids(case, mats=MATS, bad=None):
    return [c.id for c in checks.check_case(case, mats, bad)]


def rows(name):
    with open(ROOT / "samples" / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def case_from(row):
    from lasermelt.cli import parse_case
    return parse_case(row)


class CheckTests(unittest.TestCase):
    def defect(self, name):
        return ids(case_from([r for r in rows("defects.csv") if r["case"] == name][0]))

    def test_in001(self):
        self.assertEqual(self.defect("D02"), ["IN001"])

    def test_in002(self):
        self.assertEqual(self.defect("D03"), ["IN002"])

    def test_in003(self):
        self.assertEqual(self.defect("D01"), ["IN003"])

    def test_in004(self):
        self.assertEqual(self.defect("D04"), ["IN004"])

    def test_in005(self):
        self.assertIn("IN005", ids(dict(C01, hatch_um=-5.0)))
        self.assertIn("IN005", ids(dict(C01, layer_um=0.0)))

    def test_in006(self):
        bad = {"DEMO-STEEL-LIKE": "cp_J_kgK must be greater than 0"}
        self.assertIn("IN006", ids(C01, {}, bad))

    def test_in006_loader(self):
        import tempfile, os
        fd, path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(fd, "w", newline="") as fh:
            fh.write("name,density_kg_m3,cp_J_kgK,k_W_mK,t_melt_C,latent_J_kg,note\n"
                     "X,7000,0,20,1400,1000,zero cp\nY,7000,500,,1400,1000,missing k\n"
                     "Z,7000,500,20,1400,1000,ok\n")
        try:
            good, bad = materials.load_materials(path)
        finally:
            os.remove(path)
        self.assertEqual(sorted(bad), ["X", "Y"])
        self.assertEqual(list(good), ["Z"])

    def test_in007(self):
        self.assertEqual(self.defect("D05"), ["IN007"])

    def test_in008(self):
        self.assertEqual(self.defect("D06"), ["IN008"])

    def test_in009(self):
        self.assertEqual(self.defect("D07"), ["IN009"])
        self.assertIn("IN009", ids(dict(C01, speed_mm_s=12000.0)))

    def test_in010(self):
        self.assertIn("IN010", ids(dict(C01, t0_C=800.0)))
        self.assertNotIn("IN010", ids(C01))

    def test_no_sample_row_fires(self):
        for row in rows("cases.csv"):
            self.assertEqual(ids(case_from(row)), [], row["case"])

    def test_levels(self):
        levels = {c.id: c.level for c in checks.check_case(
            dict(C01, hatch_um=None, t0_C=800.0), MATS)}
        self.assertEqual(levels["IN007"], "warning")
        self.assertEqual(levels["IN010"], "info")
