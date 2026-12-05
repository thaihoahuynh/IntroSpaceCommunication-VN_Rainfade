"""Downlink budget in clear sky and in rain (Lecture 10, The Space Link).

Owner: C.  Formulas and notation follow the Lecture 10 summary slide:
    G      = eta (10.472 f D)^2                    antenna gain (f in GHz, D in m)
    [FSL]  = 32.4 + 20 log r + 20 log f            free-space loss (r in km, f in MHz)
    Te     = (F - 1) 290 ;  TS = Tant + Te          LNB noise temperature, system temperature
    [C/N0] = EIRP - FSL - L + G/T + 228.6          (dBHz)
    [C/N]  = [C/N0] - 10 log B,  B = symbol rate   (= Es/N0 for DVB-S2)
Rain (Lecture 10, Examples 10.18 and 10.24):
    Train  = Ta (1 - 1/A),  Ta = 280 K             extra sky noise from the absorbing rain
    C/N(rain) = C/N(clear) - A - 10 log((TS + Train)/TS)
Check values: Lecture 10 Example 10.23 (C/N = 15.8 dB) and Example 10.24 (C/N = 8.8 dB).
"""
import numpy as np

K_DBW = -228.6   # Boltzmann's constant (dBW/K/Hz)


def antenna_gain_db(f_ghz, d_m, eta):
    """Parabolic antenna gain (dBi): G = eta (10.472 f D)^2."""
    return 10 * np.log10(eta * (10.472 * f_ghz * d_m) ** 2)


def fsl_db(range_km, f_ghz):
    """Free-space loss (dB): 32.4 + 20 log r(km) + 20 log f(MHz)."""
    return 32.4 + 20 * np.log10(range_km) + 20 * np.log10(f_ghz * 1000.0)


def system_temp_k(t_ant_k, nf_db):
    """System noise temperature (K): antenna temperature + LNB, Te = (F - 1) 290."""
    return t_ant_k + (10 ** (nf_db / 10) - 1) * 290.0


def clear_sky(eirp_dbw, f_ghz, range_km, d_m, eta, t_sky_k, nf_db, losses_db, rs_mbaud):
    """Clear-sky downlink budget. Returns a dict with every line of the budget."""
    g = antenna_gain_db(f_ghz, d_m, eta)
    ts = system_temp_k(t_sky_k, nf_db)
    gt = g - 10 * np.log10(ts)
    fsl = fsl_db(range_km, f_ghz)
    cn0 = eirp_dbw - fsl - losses_db + gt - K_DBW
    cn = cn0 - 10 * np.log10(rs_mbaud * 1e6)
    return dict(G_dBi=g, Ts_K=ts, GT_dBK=gt, FSL_dB=fsl, CN0_dBHz=cn0, CN_dB=cn)


def rain_noise_rise_db(a_db, ts_k, t_medium_k=280.0):
    """Increase of the noise floor (dB) when the rain attenuates by A dB: Train = Ta (1 - 1/A)."""
    t_rain = t_medium_k * (1 - 10 ** (-np.asarray(a_db) / 10))
    return 10 * np.log10((ts_k + t_rain) / ts_k)


def cn_in_rain_db(cn_clear_db, a_db, ts_k, t_medium_k=280.0):
    """C/N (dB) during a rain fade of A dB: signal drops by A and noise rises."""
    return cn_clear_db - np.asarray(a_db) - rain_noise_rise_db(a_db, ts_k, t_medium_k)
