import contextlib
import csv
import io
import json
import re
import unittest

from lasermelt import cli, report
from tests.helpers import ROOT

CASES = str(ROOT / "samples" / "cases.csv")
DEFECTS = str(ROOT / "samples" / "defects.csv")
BANNED = ["recommended settings", "safe to", "certified", "compliant", "approved",
          "guaranteed", "optimal parameters"]


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        try:
            code = cli.main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, buf.getvalue()


class CliTests(unittest.TestCase):
    def test_exit0_on_samples(self):
        self.assertEqual(run("batch", CASES)[0], 0)

    def test_exit1_on_defects(self):
        code, out = run("batch", DEFECTS)
        self.assertEqual(code, 1)
        for i in ["IN001", "IN002", "IN003", "IN004", "IN007", "IN008", "IN009"]:
            self.assertIn(i, out)

    def test_exit2_on_missing_file(self):
        self.assertEqual(run("batch", "no-such-file.csv")[0], 2)

    def test_exit2_on_bad_usage(self):
        self.assertEqual(run("calc")[0], 2)

    def test_csv_header_and_footer(self):
        _, out = run("batch", CASES, "--format", "csv")
        head = out.splitlines()[0].split(",")
        self.assertEqual(head[:3], ["case", "material", "alpha_m2_s"])
        self.assertEqual(head[-1], "checks")
        self.assertIn(report.NOTICE, out)

    def test_json_keys_and_notice(self):
        _, out = run("batch", CASES, "--format", "json")
        data = json.loads(out)
        self.assertEqual(data["notice"], report.NOTICE)
        self.assertEqual(len(data["results"]), 6)
        self.assertIn("ved_J_mm3", data["results"][0])

    def test_text_footer(self):
        _, out = run("batch", CASES)
        self.assertTrue(out.rstrip().endswith(report.NOTICE))

    def test_calc_all_formats_have_notice(self):
        args = ["calc", "--material", "DEMO-STEEL-LIKE", "--power", "200", "--speed", "800",
                "--spot", "80", "--absorptivity", "0.35"]
        self.assertIn(report.NOTICE, run(*args)[1])
        self.assertEqual(json.loads(run(*args, "--format", "json")[1])["notice"], report.NOTICE)

    def test_na_path(self):
        code, out = run("calc", "--material", "DEMO-STEEL-LIKE", "--power", "200",
                        "--speed", "800", "--spot", "80", "--absorptivity", "0.35")
        self.assertEqual(code, 0)
        self.assertRegex(out, r"volumetric_energy_density\s+n/a")
        self.assertRegex(out, r"areal_energy_density\s+n/a")

    def test_calc_text_header(self):
        _, out = run("calc", "--material", "DEMO-STEEL-LIKE", "--power", "200",
                     "--speed", "800", "--spot", "80", "--absorptivity", "0.35")
        self.assertTrue(out.startswith(
            "CASE C01  DEMO-STEEL-LIKE  P 200.0 W  v 800.0 mm/s  d 80.0 um  A 0.35"))

    def test_materials_command(self):
        code, out = run("materials")
        self.assertEqual(code, 0)
        self.assertIn("DEMO-TI-LIKE", out)

    def test_demo(self):
        code, out = run("demo")
        self.assertEqual(code, 0)
        self.assertIn("6 case(s): 6 OK, 0 mismatch", out)
        self.assertIn("C01  DEMO-STEEL-LIKE  VED 83.33 J/mm^3  NH 13.98  expected OK", out)
        self.assertTrue(out.rstrip().endswith(report.NOTICE))

    def test_defect_expected_checks(self):
        expected = json.loads((ROOT / "samples" / "expected.json").read_text(encoding="utf-8"))
        _, out = run("batch", DEFECTS, "--format", "csv")
        rows = {r["case"]: r for r in csv.DictReader(
            [l for l in out.splitlines() if not l.startswith("#")])}
        for name in ["D01", "D02", "D03", "D04", "D05", "D06", "D07"]:
            self.assertEqual(rows[name]["checks"].split(";"), expected[name]["checks"])

    def test_readme_warning_first(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(
            "> **WARNING:** This is a teaching calculator. It gives no laser settings and no "
            "safety clearance. Laser\n> melting uses Class 4 lasers that cause eye and skin "
            "injury and fire. Use a laser only under your site's\n> laser safety program and "
            "a qualified laser safety officer."))

    def test_no_banned_phrase(self):
        files = [ROOT / "README.md"] + list((ROOT / "lasermelt").glob("*.py")) + \
            list((ROOT / "lasermelt" / "data").glob("*.csv"))
        for f in files:
            text = f.read_text(encoding="utf-8").lower()
            for phrase in BANNED:
                self.assertNotIn(phrase, text, "%s in %s" % (phrase, f.name))

    def test_no_inverse_option(self):
        text = " ".join(f.read_text(encoding="utf-8") for f in (ROOT / "lasermelt").glob("*.py"))
        self.assertIsNone(re.search(r"def (solve|required|recommend|target)\w*", text))
