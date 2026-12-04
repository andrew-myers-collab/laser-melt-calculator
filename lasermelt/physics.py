"""Physics formulas, rules 1 to 12. Inputs are SI. Functions do not depend on unit system."""

import math

from . import units


def diffusivity(k, rho, cp):
    return k / (rho * cp)


def interaction_time(d, v):
    return d / v


def time_constant(w, alpha):
    return w * w / (4.0 * alpha)


def diffusion_length(alpha, t_i):
    return math.sqrt(4.0 * alpha * t_i)


def peclet(v, w, alpha):
    return v * w / alpha


def absorbed_power(a, p):
    return a * p


def peak_intensity(p, w):
    return 2.0 * p / (math.pi * w * w)


def mean_intensity(p, w):
    return (1.0 - math.exp(-2.0)) * p / (math.pi * w * w)


def line_energy(p, v):
    return p / v


def track_fluence(p, v, d):
    return p / (v * d)


def areal_energy(p, v, h):
    return p / (v * h)


def volumetric_energy(p, v, h, t):
    return p / (v * h * t)


def melt_enthalpy(rho, cp, t_melt, t0, latent):
    return rho * (cp * (t_melt - t0) + latent)


def sensible_enthalpy(rho, cp, t_melt, t0):
    return rho * cp * (t_melt - t0)


def normalized_enthalpy(a, p, h_s, alpha, v, w):
    return a * p / (h_s * math.sqrt(math.pi * alpha * v * w ** 3))


def compute(case, mat):
    """Return a dict of results in the print units. case holds user units."""
    p = case["power_W"]
    v = units.mm_s_to_m_s(case["speed_mm_s"])
    d = units.um_to_m(case["spot_um"])
    a = case["absorptivity"]
    t0 = case.get("t0_C")
    t0 = 25.0 if t0 is None else t0
    w = d / 2.0
    alpha = diffusivity(mat["k_W_mK"], mat["density_kg_m3"], mat["cp_J_kgK"])
    t_i = interaction_time(d, v)
    tau = time_constant(w, alpha)
    i0 = peak_intensity(p, w)
    hatch, layer = case.get("hatch_um"), case.get("layer_um")
    h = units.um_to_m(hatch) if hatch is not None else None
    t = units.um_to_m(layer) if layer is not None else None
    h_m = melt_enthalpy(mat["density_kg_m3"], mat["cp_J_kgK"], mat["t_melt_C"], t0,
                        mat["latent_J_kg"])
    h_s = sensible_enthalpy(mat["density_kg_m3"], mat["cp_J_kgK"], mat["t_melt_C"], t0)
    ved = volumetric_energy(p, v, h, t) if h is not None and t is not None else None
    areal = areal_energy(p, v, h) if h is not None else None
    return {
        "alpha_m2_s": alpha,
        "t_i_s": t_i,
        "tau_s": tau,
        "ti_over_tau": t_i / tau,
        "l_d_um": units.m_to_um(diffusion_length(alpha, t_i)),
        "pe": peclet(v, w, alpha),
        "p_abs_W": absorbed_power(a, p),
        "i0_W_cm2": units.w_m2_to_w_cm2(i0),
        "i0_MW_cm2": units.w_m2_to_mw_cm2(i0),
        "i_mean_W_cm2": units.w_m2_to_w_cm2(mean_intensity(p, w)),
        "e_line_J_mm": units.j_m_to_j_mm(line_energy(p, v)),
        "e_track_J_mm2": units.j_m2_to_j_mm2(track_fluence(p, v, d)),
        "e_areal_J_mm2": None if areal is None else units.j_m2_to_j_mm2(areal),
        "ved_J_mm3": None if ved is None else units.j_m3_to_j_mm3(ved),
        "h_m_J_mm3": units.j_m3_to_j_mm3(h_m),
        "r_m": None if ved is None else a * ved / h_m,
        "nh": normalized_enthalpy(a, p, h_s, alpha, v, w),
    }
