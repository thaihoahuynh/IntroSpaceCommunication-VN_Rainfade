"""Specific attenuation model for rain, ITU-R P.838-3.

Owner: A.
- eq. (1): gamma_R = k * R**alpha                                         (dB/km)
- eq. (2): log10 k = sum_{j=1..4} a_j exp(-((log10 f - b_j)/c_j)^2) + m_k log10 f + c_k
- eq. (3): alpha   = sum_{j=1..5} a_j exp(-((log10 f - b_j)/c_j)^2) + m_a log10 f + c_a
- eq. (4): k     = [kH + kV + (kH - kV) cos^2(theta) cos(2 tau)] / 2
- eq. (5): alpha = [kH aH + kV aV + (kH aH - kV aV) cos^2(theta) cos(2 tau)] / (2 k)
Coefficients: data/p838_coeffs.csv and data/p838_linear.csv (Tables 1-4, typed by hand).
Valid for 1 <= f <= 1000 GHz.
"""
import numpy as np

from vnrain.io import read_csv

_COEFS = read_csv("p838_coeffs.csv")                    # a_j, b_j, c_j for kH, kV, aH, aV
_LINEAR = read_csv("p838_linear.csv").set_index("coef")  # m and c for kH, kV, aH, aV


def _curve_fit(name, f_ghz):
    """Right-hand side of eq. (2) or (3) for one coefficient: Gaussian terms + linear term."""
    x = np.log10(f_ghz)
    total = 0.0
    for row in _COEFS[_COEFS["coef"] == name].itertuples():
        total = total + row.a * np.exp(-((x - row.b) / row.c) ** 2)
    return total + _LINEAR.loc[name, "m"] * x + _LINEAR.loc[name, "c"]


def hv_coefficients(f_ghz):
    """Return (kH, alphaH, kV, alphaV) for frequency f (GHz)."""
    kH = 10 ** _curve_fit("kH", f_ghz)    # eq. (2) gives log10 k, so raise 10 to that power
    kV = 10 ** _curve_fit("kV", f_ghz)
    aH = _curve_fit("aH", f_ghz)          # eq. (3) gives alpha directly
    aV = _curve_fit("aV", f_ghz)
    return kH, aH, kV, aV


def coefficients(f_ghz, elev_deg, tau_deg):
    """Return (k, alpha) for the path elevation (deg) and polarization tilt tau (deg).

    tau = 0 horizontal, 90 vertical, 45 circular polarization.
    """
    kH, aH, kV, aV = hv_coefficients(f_ghz)
    c = np.cos(np.radians(elev_deg)) ** 2 * np.cos(np.radians(2 * tau_deg))
    k = (kH + kV + (kH - kV) * c) / 2                                  # eq. (4)
    alpha = (kH * aH + kV * aV + (kH * aH - kV * aV) * c) / (2 * k)    # eq. (5)
    return k, alpha


def specific_attenuation(rain_rate, f_ghz, elev_deg, tau_deg):
    """gamma_R (dB/km) = k * R**alpha, eq. (1); rain_rate R in mm/h."""
    k, alpha = coefficients(f_ghz, elev_deg, tau_deg)
    return k * rain_rate ** alpha
