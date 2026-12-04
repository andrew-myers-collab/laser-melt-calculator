"""Input checks IN001 to IN010. An error blocks the results for that case."""

from collections import namedtuple

Check = namedtuple("Check", "id level message")


def has_error(checks):
    return any(c.level == "error" for c in checks)


def check_case(case, mats, bad=None):
    out = []
    bad = bad or {}
    name = case.get("material")
    mat = mats.get(name)
    if name in bad:
        out.append(Check("IN006", "error", "material row invalid: " + bad[name]))
    elif mat is None:
        out.append(Check("IN001", "error", "material not in materials file: %s" % name))
    p, v, d = case["power_W"], case["speed_mm_s"], case["spot_um"]
    if not (p > 0 and v > 0 and d > 0):
        out.append(Check("IN002", "error", "power, speed, and spot must be greater than 0"))
    a = case["absorptivity"]
    a_ok = 0 < a <= 1
    if not a_ok:
        out.append(Check("IN003", "error", "absorptivity must be in (0, 1]"))
    t0 = case.get("t0_C")
    t0 = 25.0 if t0 is None else t0
    t_ok = False
    if mat is not None:
        t_ok = mat["t_melt_C"] > t0
        if not t_ok:
            out.append(Check("IN004", "error", "melt temperature must be above T0"))
    hatch, layer = case.get("hatch_um"), case.get("layer_um")
    if (hatch is not None and hatch <= 0) or (layer is not None and layer <= 0):
        out.append(Check("IN005", "error", "hatch and layer must be greater than 0"))
    if (hatch is None) != (layer is None):
        out.append(Check("IN007", "warning", "only one of hatch and layer given; VED is n/a"))
    if a_ok and (a > 0.95 or a < 0.02):
        out.append(Check("IN008", "warning",
                         "absorptivity outside the usual range for metals; check the source"))
    if (d > 0 and (d < 10 or d > 2000)) or v > 10000:
        out.append(Check("IN009", "warning",
                         "spot or speed outside the range the README discusses"))
    if t_ok and t0 >= 0.5 * mat["t_melt_C"]:
        out.append(Check("IN010", "info",
                         "preheat case; constant properties are less valid"))
    return out
