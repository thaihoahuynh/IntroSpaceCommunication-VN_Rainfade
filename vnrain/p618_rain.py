"""Long-term rain attenuation on an Earth-space path, ITU-R P.618-14 section 2.2.1.1.

Owner: A.  Must NOT import itur (ITU-Rpy is used for validation only).

Inputs (scalars or numpy arrays):
    lat      station latitude (deg)             hs   station height above sea level (km)
    f        frequency (GHz)                    hr   rain height hR = h0 + 0.36 (km), ITU-R P.839-4
    el       elevation angle theta (deg)        r001 rain rate exceeded 0.01 % of an average year,
    tau      polarization tilt (deg)                 1-minute integration (mm/h), ITU-R P.837-8
    p        time percentage (%), 0.001 <= p <= 5
Valid for f <= 55 GHz.  Step numbers below follow the Recommendation.
"""
import numpy as np

from vnrain import p838


def rain_attenuation_steps(lat, f, el, hs, hr, r001, p, tau):
    """Return a dict with every intermediate quantity of steps 2-10 (for validation tables)."""
    lat, f, el, hs, hr, r001, p, tau = np.broadcast_arrays(
        *[np.asarray(v, dtype=float) for v in (lat, f, el, hs, hr, r001, p, tau)])
    th = np.radians(el)
    with np.errstate(invalid="ignore", divide="ignore"):   # dry paths give NaN here; set to 0 below
        out = _steps(lat, f, el, hs, hr, r001, p, tau, th)
    dry = (hr - hs <= 0) | (r001 <= 0)   # Steps 1 and 4: no rain above the station, or no rain
    out["A001"] = np.where(dry, 0.0, out["A001"])
    out["Ap"] = np.where(dry, 0.0, out["Ap"])
    return out


def _steps(lat, f, el, hs, hr, r001, p, tau, th):
    """Steps 2-10 of P.618-14 sec. 2.2.1.1."""

    # Step 2: slant-path length below the rain height (theta >= 5 deg)
    ls = (hr - hs) / np.sin(th)
    # Step 3: horizontal projection of the slant path
    lg = ls * np.cos(th)
    # Step 5: specific attenuation gamma_R = k * R0.01^alpha (ITU-R P.838-3)
    gamma = p838.specific_attenuation(r001, f, el, tau)
    # Step 6: horizontal reduction factor for 0.01 % of the time
    r = 1.0 / (1.0 + 0.78 * np.sqrt(lg * gamma / f) - 0.38 * (1.0 - np.exp(-2.0 * lg)))
    # Step 7: vertical adjustment factor for 0.01 % of the time
    zeta = np.degrees(np.arctan2(hr - hs, lg * r))
    lr = np.where(zeta > el, lg * r / np.cos(th), (hr - hs) / np.sin(th))
    chi = np.where(np.abs(lat) < 36.0, 36.0 - np.abs(lat), 0.0)
    nu = 1.0 / (1.0 + np.sqrt(np.sin(th)) *
                (31.0 * (1.0 - np.exp(-el / (1.0 + chi))) * np.sqrt(lr * gamma) / f**2 - 0.45))
    # Step 8: effective path length
    le = lr * nu
    # Step 9: attenuation exceeded for 0.01 % of an average year
    a001 = gamma * le
    # Step 10: scale to the required time percentage p
    beta = np.where((p >= 1.0) | (np.abs(lat) >= 36.0), 0.0,
                    np.where(el >= 25.0, -0.005 * (np.abs(lat) - 36.0),
                             -0.005 * (np.abs(lat) - 36.0) + 1.8 - 4.25 * np.sin(th)))
    exponent = -(0.655 + 0.033 * np.log(p) - 0.045 * np.log(a001) - beta * (1.0 - p) * np.sin(th))
    ap = a001 * (p / 0.01) ** exponent
    return dict(Ls=ls, LG=lg, gammaR=gamma, r001=r, nu001=nu, LR=lr, LE=le, A001=a001, beta=beta, Ap=ap)


def rain_attenuation(lat, f, el, hs, hr, r001, p, tau):
    """Ap (dB): rain attenuation exceeded for p % of an average year."""
    return rain_attenuation_steps(lat, f, el, hs, hr, r001, p, tau)["Ap"]
