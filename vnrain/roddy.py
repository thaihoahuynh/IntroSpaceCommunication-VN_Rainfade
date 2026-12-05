"""Simplified rain-attenuation method taught in Lecture 4 (Roddy, Table 4.2/4.3; Ippolito, 1986).

Owner: A.  Used only to reproduce the lecture's in-class Ka-band case and to explain how it differs
from ITU-R P.618-14.
    gamma = a R^b                         (a, b from Roddy Table 4.2; CP: ac = (ah+av)/2,
                                           bc = (ah bh + av bv) / (2 ac))
    LS = (hR - h0) / sin El ;  LG = LS cos El
    r(0.01 %) = 90 / (90 + 4 LG)          (Roddy Table 4.3)
    A = gamma * LS * r                    (Eq. 4.7)
"""
import numpy as np

# Roddy Table 4.2 subset shown in Lecture 4: f (GHz) -> (ah, av, bh, bv)
TABLE_4_2 = {4: (0.00065, 0.000591, 1.121, 1.075), 6: (0.00175, 0.00155, 1.308, 1.265),
             10: (0.0101, 0.00887, 1.276, 1.264), 12: (0.0188, 0.0168, 1.217, 1.200),
             15: (0.0367, 0.0335, 1.154, 1.128), 20: (0.0751, 0.0691, 1.099, 1.065),
             30: (0.187, 0.167, 1.021, 1.000)}

REDUCTION = {0.001: lambda lg: 10 / (10 + lg), 0.01: lambda lg: 90 / (90 + 4 * lg),
             0.1: lambda lg: 180 / (180 + lg), 1.0: lambda lg: 1.0}


def coefficients(f_ghz, pol):
    """(a, b) for pol = 'H', 'V' or 'CP' at one of the tabulated frequencies."""
    ah, av, bh, bv = TABLE_4_2[f_ghz]
    if pol == "H":
        return ah, bh
    if pol == "V":
        return av, bv
    ac = (ah + av) / 2
    return ac, (ah * bh + av * bv) / (2 * ac)


def rain_attenuation(rain_rate, f_ghz, pol, hr_km, h0_km, el_deg, p=0.01):
    """Return a dict with gamma, LS, LG, r and A (dB) for the lecture method."""
    a, b = coefficients(f_ghz, pol)
    gamma = a * rain_rate ** b
    ls = (hr_km - h0_km) / np.sin(np.radians(el_deg))
    lg = ls * np.cos(np.radians(el_deg))
    r = REDUCTION[p](lg)
    return dict(a=a, b=b, gamma=gamma, Ls=ls, LG=lg, r=r, A=gamma * ls * r)
