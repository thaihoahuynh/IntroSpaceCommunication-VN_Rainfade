"""Specific attenuation coefficients k and alpha, ITU-R P.838-3.

Owner: A.
- eq. (2): log10 k  = sum_{j=1..4} a_j exp(-((log10 f - b_j)/c_j)^2) + m_k log10 f + c_k
- eq. (3): alpha    = sum_{j=1..5} a_j exp(-((log10 f - b_j)/c_j)^2) + m_a log10 f + c_a
- eq. (4)-(5): combine H and V for elevation theta and tilt tau
- eq. (1): gamma_R = k * R**alpha   (dB/km)
Coefficients: data/p838_coeffs.csv and data/p838_linear.csv (Tables 1-4).
Check values: data/p838_table5.csv (Table 5).
"""


def coefficients(f_ghz, elev_deg, tau_deg):
    """Return (k, alpha) for frequency f (GHz), elevation (deg) and polarization tilt (deg)."""
    raise NotImplementedError("p838.coefficients - A writes this")


def specific_attenuation(rain_rate, f_ghz, elev_deg, tau_deg):
    """gamma_R (dB/km) = k * R**alpha."""
    raise NotImplementedError("p838.specific_attenuation - A writes this")
