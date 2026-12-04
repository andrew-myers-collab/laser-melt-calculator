"""Unit conversions. Internal units are SI. Every conversion lives here."""

import math


def um_to_m(x):
    return x * 1e-6


def m_to_um(x):
    return x * 1e6


def mm_s_to_m_s(x):
    return x * 1e-3


def c_to_k_diff(x):
    """A Celsius difference equals a kelvin difference."""
    return x


def w_m2_to_w_cm2(x):
    return x * 1e-4


def w_m2_to_mw_cm2(x):
    return x * 1e-10


def j_m_to_j_mm(x):
    return x * 1e-3


def j_m2_to_j_mm2(x):
    return x * 1e-6


def j_m3_to_j_mm3(x):
    return x * 1e-9


def is_number(x):
    return isinstance(x, (int, float)) and math.isfinite(x)
