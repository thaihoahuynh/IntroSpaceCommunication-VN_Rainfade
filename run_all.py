"""Regenerate every table and figure of the report with one command:  python run_all.py

Each step prints [ok] when it ran, or [todo] while its module is still a stub.
Outputs go to outputs/tables/*.csv and outputs/figures/*.png.
"""
import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from vnrain import acm, geometry, io, linkbudget, maps, p618_rain

AVAILABILITY = {99.5: 0.5, 99.9: 0.1, 99.99: 0.01}   # availability (%) -> time percentage p (%)
BANDS = ["C", "Ku", "Ka"]


def step(name, func):
    """Run one pipeline step; a stub (NotImplementedError) is reported, not fatal."""
    try:
        func()
        print(f"[ok]   {name}")
    except NotImplementedError as e:
        print(f"[todo] {name}: {e}")


def link_params():
    """data/link_params.csv as a table: one row per band, one column per parameter."""
    lp = io.read_csv("link_params.csv").set_index("parameter")[BANDS].T
    return lp   # values are text; convert with float() where needed


def site_inputs():
    """Sites with look angles (Lecture 3) and rain inputs from the ITU maps (P.837-8, P.839-4)."""
    s = io.load_sites()
    s["elev_deg"], s["az_deg"], s["range_km"] = geometry.look_angles(s["lat"].values, s["lon"].values)
    s["R001_mmh"] = maps.rain_rate_001(s["lat"].values, s["lon"].values)
    s["h0_km"] = maps.isotherm_height(s["lat"].values, s["lon"].values)
    s["hR_km"] = s["h0_km"] + 0.36
    s["MT_annual_mm"] = maps.annual_total(s["lat"].values, s["lon"].values)
    return s


def fig_sites():
    """Fig. 1.1 - the earth-station sites."""
    sites = io.load_sites()
    fig, ax = plt.subplots(figsize=(4, 6))
    ax.scatter(sites["lon"], sites["lat"], s=25, color="tab:blue")
    for _, s in sites.iterrows():
        ax.annotate(s["name"], (s["lon"], s["lat"]), xytext=(4, 0),
                    textcoords="offset points", fontsize=7, va="center")
    ax.set_xlabel("Longitude (°E)")
    ax.set_ylabel("Latitude (°N)")
    ax.set_title("Earth-station sites")
    ax.set_xlim(102, 112)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(io.OUT_FIG / "fig1_1_sites.png", dpi=200)
    plt.close(fig)


def table_look_angles():
    """Table 5.4 - look angles to VINASAT-1 (132 deg E)."""
    sites = io.load_sites()
    el, az, d = geometry.look_angles(sites["lat"].values, sites["lon"].values)
    out = sites[["name", "lat", "lon"]].assign(elev_deg=el, az_deg=az, range_km=d)
    out.round(2).to_csv(io.OUT_TAB / "look_angles.csv", index=False)


def table_rain_inputs():
    """Table 3.2 - R0.01, h0, hR and ITU annual rainfall at each site."""
    s = site_inputs()
    cols = ["name", "lat", "lon", "hs_km", "elev_deg", "R001_mmh", "h0_km", "hR_km", "MT_annual_mm"]
    s[cols].round(3).to_csv(io.OUT_TAB / "rain_inputs.csv", index=False)


def table_fade_margins():
    """Table 5.5 - rain fade margin (dB) for 11 sites x 3 bands x 3 availabilities (P.618-14)."""
    s = site_inputs()
    lp = link_params()
    rows = []
    for band in BANDS:
        f = float(lp.loc[band, "f_down_GHz"])
        tau = float(lp.loc[band, "polarization_tilt_deg"])
        for avail, p in AVAILABILITY.items():
            ap = p618_rain.rain_attenuation(s["lat"].values, f, s["elev_deg"].values, s["hs_km"].values,
                                            s["hR_km"].values, s["R001_mmh"].values, p, tau)
            for name, a in zip(s["name"], np.atleast_1d(ap)):
                rows.append(dict(site=name, band=band, f_GHz=f, tau_deg=tau,
                                 availability_pct=avail, p_pct=p, margin_dB=round(float(a), 2)))
    long = pd.DataFrame(rows)
    long.to_csv(io.OUT_TAB / "fade_margins_long.csv", index=False)
    wide = long.pivot_table(index="site", columns=["band", "availability_pct"], values="margin_dB",
                            sort=False)[[(b, a) for b in BANDS for a in AVAILABILITY]]
    wide.columns = [f"{b} {a}%" for b, a in wide.columns]
    wide.loc[s["name"]].to_csv(io.OUT_TAB / "fade_margins.csv")


def fig_attenuation_vs_p():
    """Fig. 5.2 - rain attenuation exceeded vs time percentage, Ha Noi and HCMC, C/Ku/Ka."""
    s = site_inputs().set_index("name")
    lp = link_params()
    p = np.logspace(-3, np.log10(5), 60)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    for ax, site in zip(axes, ["Ha Noi", "HCMC (IU campus)"]):
        r = s.loc[site]
        for band, color in zip(BANDS, ["tab:green", "tab:blue", "tab:red"]):
            ap = p618_rain.rain_attenuation(r["lat"], float(lp.loc[band, "f_down_GHz"]), r["elev_deg"],
                                            r["hs_km"], r["hR_km"], r["R001_mmh"], p,
                                            float(lp.loc[band, "polarization_tilt_deg"]))
            ax.loglog(p, ap, color=color, label=f"{band} ({lp.loc[band, 'f_down_GHz']} GHz)")
        for a, pp in AVAILABILITY.items():
            ax.axvline(pp, color="grey", lw=0.6, ls=":")
        ax.set_title(f"{site}: R0.01 = {r['R001_mmh']:.0f} mm/h, El = {r['elev_deg']:.1f}°", fontsize=9)
        ax.set_xlabel("Time percentage p (%)")
        ax.grid(alpha=0.3, which="both")
    axes[0].set_ylabel("Rain attenuation exceeded (dB)")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(io.OUT_FIG / "fig5_2_attenuation_vs_p.png", dpi=200)
    plt.close(fig)


P_GRID = np.logspace(-3, np.log10(5), 200)   # 0.001 % ... 5 % of an average year


def link_vs_p(site_row, band, lp):
    """Clear-sky budget and C/N(p) for one site and one band over P_GRID."""
    par = {k: float(v) for k, v in lp.loc[band].items() if k != "scenario"}
    b = linkbudget.clear_sky(par["sat_eirp_dBW"], par["f_down_GHz"], site_row["range_km"],
                             par["dish_diameter_m"], par["antenna_efficiency"], par["t_sky_clear_K"],
                             par["lnb_noise_figure_dB"], par["other_losses_dB"], par["symbol_rate_Mbaud"])
    a = p618_rain.rain_attenuation(site_row["lat"], par["f_down_GHz"], site_row["elev_deg"],
                                   site_row["hs_km"], site_row["hR_km"], site_row["R001_mmh"],
                                   P_GRID, par["polarization_tilt_deg"])
    cn = linkbudget.cn_in_rain_db(b["CN_dB"], a, b["Ts_K"], par["t_medium_rain_K"])
    return b, cn, par


def table_acm():
    """Table 5.6 - clear-sky budget, ACM vs CCM annual throughput for every site and band."""
    s = site_inputs()
    lp = link_params()
    rows, shares = [], []
    for _, r in s.iterrows():
        for band in BANDS:
            b, cn, par = link_vs_p(r, band, lp)
            st = acm.annual_statistics(P_GRID, cn, par["symbol_rate_Mbaud"],
                                       par["implementation_margin_dB"], ccm_availability=99.9)
            st5 = acm.annual_statistics(P_GRID, cn, par["symbol_rate_Mbaud"],
                                        par["implementation_margin_dB"], ccm_availability=99.5)
            rows.append(dict(site=r["name"], band=band, range_km=round(r["range_km"], 1),
                             GT_dBK=round(b["GT_dBK"], 2), CN_clear_dB=round(b["CN_dB"], 2),
                             CN_99_9_dB=round(float(np.interp(0.1, P_GRID, cn)), 2),
                             clear_modcod=st["clear_modcod"], ccm_modcod_99_9=st["ccm_modcod"],
                             acm_mean_Mbps=round(st["acm_mean_mbps"], 1),
                             ccm_mean_Mbps=round(st["ccm_mean_mbps"], 1),
                             acm_gain_vs_ccm99_9_pct=(round(st["acm_gain_pct"], 1)
                                                     if np.isfinite(st["acm_gain_pct"]) else None),
                             ccm_modcod_99_5=st5["ccm_modcod"],
                             ccm99_5_mean_Mbps=round(st5["ccm_mean_mbps"], 1),
                             acm_gain_vs_ccm99_5_pct=(round(st5["acm_gain_pct"], 1)
                                                     if np.isfinite(st5["acm_gain_pct"]) else None),
                             acm_availability_pct=round(100 - st["acm_outage_pct"], 3),
                             acm_outage_pct=round(st["acm_outage_pct"], 4)))
            for m, pct in st["time_share_pct"].items():
                shares.append(dict(site=r["name"], band=band, modcod=m, time_pct=round(pct, 4)))
    pd.DataFrame(rows).to_csv(io.OUT_TAB / "acm_summary.csv", index=False)
    pd.DataFrame(shares).to_csv(io.OUT_TAB / "acm_modcod_time_share.csv", index=False)


def fig_throughput_vs_p():
    """Fig. 5.7 - ACM throughput available vs time percentage, HCMC, C/Ku/Ka."""
    s = site_inputs().set_index("name")
    lp = link_params()
    r = s.loc["HCMC (IU campus)"]
    fig, ax = plt.subplots(figsize=(6, 4))
    for band, color in zip(BANDS, ["tab:green", "tab:blue", "tab:red"]):
        b, cn, par = link_vs_p(r, band, lp)
        thr = acm.throughput_mbps(acm.best_modcod(cn, par["implementation_margin_dB"]),
                                  par["symbol_rate_Mbaud"])
        ax.semilogx(P_GRID, thr, color=color, drawstyle="steps-post", label=f"{band} (ACM)")
    for pp in AVAILABILITY.values():
        ax.axvline(pp, color="grey", lw=0.6, ls=":")
    ax.set_xlabel("Time percentage p (%) of an average year")
    ax.set_ylabel("Throughput still available (Mbit/s)")
    ax.set_title("DVB-S2 ACM throughput, HCMC (IU campus), 27.5 Mbaud", fontsize=9)
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(io.OUT_FIG / "fig5_7_acm_throughput_vs_p.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    io.OUT_FIG.mkdir(parents=True, exist_ok=True)
    io.OUT_TAB.mkdir(parents=True, exist_ok=True)
    step("Fig 1.1 sites map", fig_sites)
    step("Table look angles (geometry.py)", table_look_angles)
    step("Table R0.01 and hR from ITU maps (maps.py)", table_rain_inputs)
    step("Table fade margins 11 sites x 3 bands x 3 availabilities (p618_rain.py)", table_fade_margins)
    step("Fig 5.2 attenuation vs time percentage", fig_attenuation_vs_p)
    step("Table ACM vs CCM, all sites and bands (linkbudget.py, acm.py)", table_acm)
    step("Fig 5.7 ACM throughput vs time percentage", fig_throughput_vs_p)
