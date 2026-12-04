"""Text, CSV, and JSON output. Every format carries the notice."""

import csv
import io
import json

NOTICE = "Education only. Not machine settings. Not a safety clearance."

# key, printed name, unit
QUANTITIES = [
    ("alpha_m2_s", "thermal_diffusivity", "m^2/s"),
    ("t_i_s", "interaction_time", "s"),
    ("tau_s", "thermal_time_constant", "s"),
    ("ti_over_tau", "t_i/tau", "-"),
    ("l_d_um", "diffusion_length", "um"),
    ("pe", "peclet_number", "-"),
    ("p_abs_W", "absorbed_power", "W"),
    ("i0_W_cm2", "peak_intensity", "W/cm^2"),
    ("i0_MW_cm2", "peak_intensity", "MW/cm^2"),
    ("i_mean_W_cm2", "mean_intensity", "W/cm^2"),
    ("e_line_J_mm", "line_energy", "J/mm"),
    ("e_track_J_mm2", "track_fluence", "J/mm^2"),
    ("e_areal_J_mm2", "areal_energy_density", "J/mm^2"),
    ("ved_J_mm3", "volumetric_energy_density", "J/mm^3"),
    ("h_m_J_mm3", "melt_enthalpy", "J/mm^3"),
    ("r_m", "melt_energy_ratio", "-"),
    ("nh", "normalized_enthalpy", "-"),
]


def sig4(x):
    """Format with 4 significant figures. None prints n/a."""
    return "n/a" if x is None else format(x, "#.4g")


def header_line(case):
    return "CASE %s  %s  P %.1f W  v %.1f mm/s  d %.1f um  A %g" % (
        case["case"], case["material"], case["power_W"], case["speed_mm_s"],
        case["spot_um"], case["absorptivity"])


def text_case(case, result, checks):
    lines = [header_line(case)]
    for c in checks:
        lines.append("CHECK %s %s: %s" % (c.id, c.level, c.message))
    if result is not None:
        for key, name, unit in QUANTITIES:
            lines.append("%-28s%12s  %s" % (name, sig4(result[key]), unit))
    return "\n".join(lines)


def text_report(items):
    """items is a list of (case, result, checks)."""
    blocks = [text_case(*i) for i in items]
    return "\n\n".join(blocks) + "\n\n" + NOTICE + "\n"


def json_report(items):
    rows = []
    for case, result, checks in items:
        row = {"case": case["case"], "material": case["material"]}
        row.update(result or {k: None for k, _, _ in QUANTITIES})
        row["checks"] = [c.id for c in checks]
        rows.append(row)
    return json.dumps({"results": rows, "notice": NOTICE}, indent=2) + "\n"


def csv_report(items):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    keys = [k for k, _, _ in QUANTITIES]
    w.writerow(["case", "material"] + keys + ["checks"])
    for case, result, checks in items:
        vals = [("n/a" if result[k] is None else repr(result[k])) if result else ""
                for k in keys]
        w.writerow([case["case"], case["material"]] + vals + [";".join(c.id for c in checks)])
    buf.write("# " + NOTICE + "\n")
    return buf.getvalue()


def materials_report(mats, bad, fmt="text"):
    if fmt == "json":
        return json.dumps({"materials": list(mats.values()), "invalid": bad,
                           "notice": NOTICE}, indent=2) + "\n"
    lines = ["%-20s %8s %8s %8s %8s %10s  %s" % (
        "name", "rho", "cp", "k", "Tm_C", "Lf", "note")]
    for m in mats.values():
        lines.append("%-20s %8g %8g %8g %8g %10g  %s" % (
            m["name"], m["density_kg_m3"], m["cp_J_kgK"], m["k_W_mK"],
            m["t_melt_C"], m["latent_J_kg"], m["note"]))
    for name, msg in bad.items():
        lines.append("CHECK IN006 error: %s: %s" % (name, msg))
    return "\n".join(lines) + "\n\n" + NOTICE + "\n"
