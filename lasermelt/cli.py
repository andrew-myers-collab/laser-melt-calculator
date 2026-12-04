"""Command line interface. Exit 0 = ok, 1 = error check or demo mismatch, 2 = usage or file error."""

import argparse
import csv
import json
import sys
from pathlib import Path

from . import checks, materials, physics, report

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["power_W", "speed_mm_s", "spot_um", "absorptivity"]
OPTIONAL = ["hatch_um", "layer_um", "t0_C"]
REL_TOL = 1e-3  # expected values hold 4 significant figures


def _num(raw):
    if raw is None or str(raw).strip() == "":
        return None
    return float(raw)


def parse_case(row):
    """Build a case dict from string fields. Raise ValueError on bad input."""
    case = {"case": (row.get("case") or "CASE").strip(),
            "material": (row.get("material") or "").strip()}
    for key in REQUIRED:
        value = _num(row.get(key))
        if value is None:
            raise ValueError("missing value: " + key)
        case[key] = value
    for key in OPTIONAL:
        case[key] = _num(row.get(key))
    return case


def run_case(case, mats, bad):
    found = checks.check_case(case, mats, bad)
    result = None
    if not checks.has_error(found):
        result = physics.compute(case, mats[case["material"]])
    return case, result, found


def read_cases(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return [parse_case(r) for r in csv.DictReader(fh)]


def render(items, fmt):
    return {"text": report.text_report, "json": report.json_report,
            "csv": report.csv_report}[fmt](items)


def exit_code(items):
    return 1 if any(checks.has_error(c) for _, _, c in items) else 0


def cmd_calc(a):
    mats, bad = materials.load_materials(a.materials)
    row = {"case": "C01", "material": a.material, "power_W": a.power,
           "speed_mm_s": a.speed, "spot_um": a.spot, "absorptivity": a.absorptivity,
           "hatch_um": a.hatch, "layer_um": a.layer, "t0_C": a.t0}
    items = [run_case(parse_case(row), mats, bad)]
    sys.stdout.write(render(items, a.format))
    return exit_code(items)


def cmd_batch(a):
    mats, bad = materials.load_materials(a.materials)
    items = [run_case(c, mats, bad) for c in read_cases(a.cases)]
    text = render(items, a.format)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return exit_code(items)


def cmd_materials(a):
    mats, bad = materials.load_materials(a.materials)
    sys.stdout.write(report.materials_report(mats, bad, "text"))
    return 1 if bad else 0


def close(actual, expected):
    if expected is None or actual is None:
        return expected is None and actual is None
    return abs(actual - expected) <= REL_TOL * abs(expected)


def cmd_demo(a):
    mats, bad = materials.load_materials()
    cases = read_cases(ROOT / "samples" / "cases.csv")
    expected = json.loads((ROOT / "samples" / "expected.json").read_text(encoding="utf-8"))
    items = [run_case(c, mats, bad) for c in cases]
    out = [report.text_case(*items[0]), ""]
    ok = 0
    for case, result, found in items:
        want = expected.get(case["case"], {})
        good = result is not None and all(
            close(result.get(k), v) for k, v in want.items() if k != "checks")
        good = good and [c.id for c in found] == want.get("checks", [])
        ok += good
        out.append("%s  %s  VED %s J/mm^3  NH %s  expected %s" % (
            case["case"], case["material"],
            report.sig4(result["ved_J_mm3"]) if result else "n/a",
            report.sig4(result["nh"]) if result else "n/a", "OK" if good else "MISMATCH"))
    out.append("%d case(s): %d OK, %d mismatch" % (len(items), ok, len(items) - ok))
    out += ["", report.NOTICE]
    print("\n".join(out))
    return 0 if ok == len(items) else 1


def build_parser():
    p = argparse.ArgumentParser(prog="lasermelt", description="Education-only laser melting "
                                "calculator. " + report.NOTICE)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("calc", help="calculate one case")
    c.add_argument("--material", required=True)
    c.add_argument("--power", type=float, required=True, help="laser power, W")
    c.add_argument("--speed", type=float, required=True, help="scan speed, mm/s")
    c.add_argument("--spot", type=float, required=True, help="1/e^2 (D4sigma) diameter, um")
    c.add_argument("--absorptivity", type=float, required=True)
    c.add_argument("--hatch", type=float, help="hatch spacing, um")
    c.add_argument("--layer", type=float, help="layer thickness, um")
    c.add_argument("--t0", type=float, default=25.0, help="start temperature, C")
    c.add_argument("--materials")
    c.add_argument("--format", choices=["text", "json"], default="text")
    c.set_defaults(func=cmd_calc)
    b = sub.add_parser("batch", help="calculate many cases from a CSV file")
    b.add_argument("cases")
    b.add_argument("--materials")
    b.add_argument("--format", choices=["text", "csv", "json"], default="text")
    b.add_argument("--out")
    b.set_defaults(func=cmd_batch)
    m = sub.add_parser("materials", help="list materials")
    m.add_argument("--materials")
    m.set_defaults(func=cmd_materials)
    d = sub.add_parser("demo", help="run the synthetic samples")
    d.set_defaults(func=cmd_demo)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, KeyError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
