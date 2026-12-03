"""Long-term rain attenuation statistics on a slant path, ITU-R P.618-14 sec. 2.2.1.1.

Owner: A.  Ten steps: hR, Ls, LG, R0.01, gamma_R, r0.01, nu0.01, LE, A0.01, Ap (with beta).
Valid for f <= 55 GHz and 0.001 % <= p <= 5 %.  Must NOT import itur.
"""


def rain_attenuation(lat, f_ghz, elev_deg, hs_km, hr_km, r001, p_percent, tau_deg):
    """Ap (dB) exceeded for p % of an average year."""
    raise NotImplementedError("p618_rain.rain_attenuation - A writes this")
