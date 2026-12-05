"""Validation and sensitivity studies (Chapter 5 of the report).

This is the ONLY module that imports itur (ITU-Rpy 0.4.0), and only to cross-check our own code.
ITU-Rpy 0.4.0 implements ITU-R P.618-13 and P.837-7, i.e. older editions than the P.618-14 and
P.837-8 used in vnrain, so small differences are expected and are decomposed here.
"""
import warnings

import numpy as np
import pandas as pd

from vnrain import io, maps, p618_rain, roddy

warnings.filterwarnings("ignore")


def _itur():
    import itur  # noqa: F401  (imported lazily so the core code never depends on it)
    import itur.models.itu618 as itu618
    import itur.models.itu837 as itu837
    import itur.models.itu839 as itu839
    return itu618, itu837, itu839


def itur_comparison(sites, lp, bands, availability):
    """Our P.618-14 vs ITU-Rpy (P.618-13) at every site, band and availability.

    Runs:  ours                  - vnrain, P.618-14 + P.837-8 map
           itur_same_inputs      - ITU-Rpy with OUR R0.01, hs and tau  -> isolates P.618-13 vs -14
           itur_own_R001         - ITU-Rpy own R0.01 (P.837-7 map)     -> adds the map-version effect
           itur_defaults         - ITU-Rpy defaults (own R0.01, own hs from P.1511, tau = 45 deg)
    """
    itu618, itu837, _ = _itur()
    rows = []
    for _, s in sites.iterrows():
        for band in bands:
            f = float(lp.loc[band, "f_down_GHz"])
            tau = float(lp.loc[band, "polarization_tilt_deg"])
            for avail, p in availability.items():
                ours = float(p618_rain.rain_attenuation(s["lat"], f, s["elev_deg"], s["hs_km"], s["hR_km"],
                                                        s["R001_mmh"], p, tau))
                kw = dict(lat=s["lat"], lon=s["lon"], f=f, el=s["elev_deg"], p=p)
                same = itu618.rain_attenuation(hs=s["hs_km"], R001=s["R001_mmh"], tau=tau, **kw).value
                own_r = itu618.rain_attenuation(hs=s["hs_km"], tau=tau, **kw).value
                dflt = itu618.rain_attenuation(**kw).value
                rows.append(dict(site=s["name"], band=band, availability_pct=avail, ours_dB=ours,
                                 itur_same_inputs_dB=float(same), itur_own_R001_dB=float(own_r),
                                 itur_defaults_dB=float(dflt),
                                 R001_p837_8=s["R001_mmh"],
                                 R001_p837_7=float(itu837.rainfall_rate(s["lat"], s["lon"], 0.01).value)))
    df = pd.DataFrame(rows)
    df["diff_edition_dB"] = df["itur_same_inputs_dB"] - df["ours_dB"]          # P.618-13 vs -14
    df["diff_map_dB"] = df["itur_own_R001_dB"] - df["itur_same_inputs_dB"]     # P.837-7 vs -8 map
    df["diff_defaults_dB"] = df["itur_defaults_dB"] - df["itur_own_R001_dB"]   # hs (P.1511) and tau
    df["diff_total_dB"] = df["itur_defaults_dB"] - df["ours_dB"]
    return df


def lecture_example():
    """Lecture 4 in-class case (HCMC, R0.01 = 100 mm/h, hR = 4.8 km, h0 = 0, El = 60 deg, p = 0.01 %).

    Lecture method (Roddy/Ippolito) vs ITU-R P.618-14 (our code), every intermediate quantity.
    """
    rows = []
    for f, pol, tau, lecture_a in [(20, "V", 90.0, 46.0), (12, "CP", 45.0, 23.0)]:
        rd = roddy.rain_attenuation(100.0, f, pol, 4.8, 0.0, 60.0)
        st = p618_rain.rain_attenuation_steps(10.76, f, 60.0, 0.0, 4.8, 100.0, 0.01, tau)
        rows.append(dict(case=f"{f} GHz {pol}", method="Lecture 4 slide", gamma_dBkm=None, Ls_km=5.53,
                         r=0.891, nu=None, L_eff_km=None, A001_dB=lecture_a))
        rows.append(dict(case=f"{f} GHz {pol}", method="Lecture method (our re-computation)",
                         gamma_dBkm=rd["gamma"], Ls_km=rd["Ls"], r=rd["r"], nu=None,
                         L_eff_km=rd["Ls"] * rd["r"], A001_dB=rd["A"]))
        rows.append(dict(case=f"{f} GHz {pol}", method="ITU-R P.618-14 (vnrain)",
                         gamma_dBkm=float(st["gammaR"]), Ls_km=float(st["Ls"]), r=float(st["r001"]),
                         nu=float(st["nu001"]), L_eff_km=float(st["LE"]), A001_dB=float(st["A001"])))
    return pd.DataFrame(rows)


def nso_comparison(sites):
    """ITU-R P.837-8 annual rainfall (sum of 12 MT maps) vs NSO station records 2019-2025."""
    nso = io.read_csv("nso_rainfall_annual.csv")
    nso = nso[nso["nearest_site"].notna() & (nso["nearest_site"] != "")]
    g = nso.groupby(["nearest_site", "station", "site_match"])["total_mm"]
    stats = g.agg(nso_mean_mm="mean", nso_min_mm="min", nso_max_mm="max", n_years="count").reset_index()
    itu = sites[["name", "MT_annual_mm", "R001_mmh"]].rename(columns={"name": "nearest_site"})
    out = stats.merge(itu, on="nearest_site", how="left")
    out["itu_over_nso"] = out["MT_annual_mm"] / out["nso_mean_mm"]
    return out


def sensitivity(site, f, tau, p, factors):
    """One-at-a-time sensitivity of Ap (dB). factors: name -> (low_kwargs, high_kwargs) overrides."""
    base = dict(lat=site["lat"], f=f, el=site["elev_deg"], hs=site["hs_km"], hr=site["hR_km"],
                r001=site["R001_mmh"], p=p, tau=tau)
    a0 = float(p618_rain.rain_attenuation(**base))
    rows = []
    for name, (lo, hi) in factors.items():
        a_lo = float(p618_rain.rain_attenuation(**{**base, **lo}))
        a_hi = float(p618_rain.rain_attenuation(**{**base, **hi}))
        rows.append(dict(factor=name, base_dB=a0, low_dB=a_lo, high_dB=a_hi,
                         swing_dB=abs(a_hi - a_lo)))
    return pd.DataFrame(rows).sort_values("swing_dB")
