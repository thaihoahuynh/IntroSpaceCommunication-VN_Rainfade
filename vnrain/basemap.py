"""Background map of Viet Nam for Fig. 1.1 and Fig. 5.3 (matplotlib only, no GIS library).

Data (public domain, Natural Earth, https://www.naturalearthdata.com):
  data/geo/vn_provinces_63.geojson - 1:10m admin-1: the 63 provinces before the 2025 merger
  data/geo/neighbours.geojson      - 1:50m admin-0: neighbouring countries
The Hoang Sa (Paracel) and Truong Sa (Spratly) archipelagos of Viet Nam are drawn as
marker groups at approximate positions, because they are too small for the 1:10m data.
"""
import json

import numpy as np

from matplotlib.patches import Polygon

from vnrain import io

GEO = io.DATA / "geo"

# approximate positions (lon, lat) of a few islands in each archipelago
HOANG_SA = [(112.33, 16.83), (111.60, 16.53), (112.73, 16.67), (111.20, 15.78),
            (111.75, 16.45), (112.20, 16.95)]
TRUONG_SA = [(111.92, 8.64), (114.36, 10.38), (114.33, 11.43), (114.33, 9.88),
             (114.36, 10.18), (112.58, 8.83), (113.80, 8.85), (114.90, 10.95)]


def _polygons(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for p in polys:
        yield p[0]          # outer ring only


def _draw(ax, path, face, edge, lw, z):
    for f in json.load(open(path, encoding="utf-8"))["features"]:
        for ring in _polygons(f["geometry"]):
            ax.add_patch(Polygon(ring, closed=True, facecolor=face, edgecolor=edge,
                                 linewidth=lw, zorder=z))


def draw_vietnam(ax, extent=(101.5, 117.5, 7.5, 23.8), islands=True):
    """Draw the sea, neighbouring countries and the 63 provinces of Viet Nam on ax."""
    ax.set_facecolor("#dbeaf5")                                    # sea
    _draw(ax, GEO / "neighbours.geojson", "#eeeeee", "#9a9a9a", 0.4, 0)
    _draw(ax, GEO / "vn_provinces_63.geojson", "#fbf6e6", "#8c8c8c", 0.25, 1)
    if islands:
        for pts, name, (dx, dy) in [(HOANG_SA, "Hoang Sa\n(Viet Nam)", (0.35, 0.35)),
                                    (TRUONG_SA, "Truong Sa\n(Viet Nam)", (0.4, 0.9))]:
            xs, ys = zip(*pts)
            ax.scatter(xs, ys, s=3, color="#555555", zorder=2)
            ax.text(max(xs) - 1.2 + dx, max(ys) + dy, name, fontsize=6, style="italic",
                    color="#333333", zorder=2)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[2], extent[3])
    ax.set_aspect(1 / np.cos(np.radians((extent[2] + extent[3]) / 2)))  # keep shapes true at ~15 N
