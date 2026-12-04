"""Regenerate every table and figure of the report with one command:  python run_all.py

Each step prints [ok] when it ran, or [todo] while its module is still a stub.
Outputs go to outputs/tables/*.csv and outputs/figures/*.png.
"""
import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from vnrain import acm, geometry, io, maps, p618_rain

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


def check_acm():
    acm.best_modcod(8.0)


if __name__ == "__main__":
    io.OUT_FIG.mkdir(parents=True, exist_ok=True)
    io.OUT_TAB.mkdir(parents=True, exist_ok=True)
    step("Fig 1.1 sites map", fig_sites)
    step("Table look angles (geometry.py)", table_look_angles)
    step("Table R0.01 and hR from ITU maps (maps.py)", table_rain_inputs)
    step("Table fade margins 11 sites x 3 bands x 3 availabilities (p618_rain.py)", table_fade_margins)
    step("Fig 5.2 attenuation vs time percentage", fig_attenuation_vs_p)
    step("DVB-S2 ACM (acm.py)", check_acm)
