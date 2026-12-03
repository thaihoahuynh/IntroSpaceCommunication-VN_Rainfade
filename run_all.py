"""Regenerate every table and figure of the report with one command:  python run_all.py

Each step prints [ok] when it ran, or [todo] while its module is still a stub.
"""
import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt

from vnrain import acm, geometry, io, maps, p618_rain, p838


def step(name, func):
    """Run one pipeline step; a stub (NotImplementedError) is reported, not fatal."""
    try:
        func()
        print(f"[ok]   {name}")
    except NotImplementedError as e:
        print(f"[todo] {name}: {e}")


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
    """Table 3.2 - R0.01 and hR at each site."""
    sites = io.load_sites()
    maps.rain_rate_001(sites["lat"].values, sites["lon"].values)


def check_p838():
    p838.coefficients(12.0, 45.0, 0.0)


def check_p618():
    p618_rain.rain_attenuation(10.88, 11.5, 58.1, 0.038, 4.9, 100.0, 0.01, 0.0)


def check_acm():
    acm.best_modcod(8.0)


if __name__ == "__main__":
    io.OUT_FIG.mkdir(parents=True, exist_ok=True)
    io.OUT_TAB.mkdir(parents=True, exist_ok=True)
    step("Fig 1.1 sites map", fig_sites)
    step("Look angles (geometry.py)", table_look_angles)
    step("R0.01 and hR from ITU maps (maps.py)", table_rain_inputs)
    step("P.838-3 coefficients (p838.py)", check_p838)
    step("P.618-14 rain attenuation (p618_rain.py)", check_p618)
    step("DVB-S2 ACM (acm.py)", check_acm)
