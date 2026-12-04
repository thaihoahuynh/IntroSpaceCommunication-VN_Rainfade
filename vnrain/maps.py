"""ITU-R digital maps: read them straight from the downloaded ZIP files and interpolate.

Owner: B.
- ITU-R P.837-8: R0.01 (mm/h, 1-min integration), 0.125 deg grid; monthly mean totals MT (mm), 0.25 deg grid
- ITU-R P.839-4: h0 (km above mean sea level), 1.5 deg grid; rain height hR = h0 + 0.36 km (eq. 1)
- Interpolation: bilinear, as in ITU-R P.1144 Annex 1.

The maps are read from data/raw/*.zip (nested ZIPs) the first time and cached as .npy files in
data/maps/ (ignored by git), so later runs take well under a second.
"""
import io
import zipfile

import numpy as np
import pandas as pd

from vnrain.io import DATA

ZIP_837 = DATA / "raw" / "R-REC-P.837-8-202509-I!!ZIP-E.zip"
ZIP_839 = DATA / "raw" / "R-REC-P.839-4-201309-I!!ZIP-E.zip"
CACHE = DATA / "maps"

# name -> (outer zip, chain of inner zips, file name)
_SOURCES = {
    "R001": (ZIP_837, ["R-REC-P.837-8-Maps.zip", "P.837_R001_Maps.zip"], "R001.TXT"),
    "LAT_R001": (ZIP_837, ["R-REC-P.837-8-Maps.zip", "P.837_R001_Maps.zip"], "LAT_R001.TXT"),
    "LON_R001": (ZIP_837, ["R-REC-P.837-8-Maps.zip", "P.837_R001_Maps.zip"], "LON_R001.TXT"),
    "LAT_MT": (ZIP_837, ["R-REC-P.837-8-Maps.zip", "P.837_MT_Maps.zip"], "LAT_MT.TXT"),
    "LON_MT": (ZIP_837, ["R-REC-P.837-8-Maps.zip", "P.837_MT_Maps.zip"], "LON_MT.TXT"),
    "h0": (ZIP_839, [], "h0.txt"),
    "LAT_h0": (ZIP_839, [], "Lat.txt"),
    "LON_h0": (ZIP_839, [], "Lon.txt"),
}
for _m in range(1, 13):
    _SOURCES[f"MT_{_m:02d}"] = (ZIP_837, ["R-REC-P.837-8-Maps.zip", "P.837_MT_Maps.zip"],
                                f"MT_Month{_m:02d}.TXT")


def _load(name):
    """Return one map file as a 2-D numpy array (from the cache, or from the ZIP the first time)."""
    cached = CACHE / f"{name}.npy"
    if cached.exists():
        return np.load(cached)
    outer, chain, member = _SOURCES[name]
    z = zipfile.ZipFile(outer)
    for inner in chain:                                    # open the nested ZIPs one by one
        z = zipfile.ZipFile(io.BytesIO(z.read(inner)))
    values = pd.read_csv(io.BytesIO(z.read(member)), sep=r"\s+", header=None).to_numpy(float)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(cached, values)
    return values


def _bilinear(values, lat_grid, lon_grid, lat, lon):
    """Bilinear interpolation on a regular lat/lon grid (ITU-R P.1144 Annex 1).

    lat_grid: one latitude per row (ascending or descending); lon_grid: one longitude per column.
    Longitudes of the query are wrapped into the range covered by the grid.
    """
    lat = np.asarray(lat, dtype=float)
    lon = np.asarray(lon, dtype=float)
    lon = (lon - lon_grid[0]) % 360.0 + lon_grid[0]        # e.g. -180..180 or 0..360
    dlat = lat_grid[1] - lat_grid[0]                       # negative if the grid runs north->south
    dlon = lon_grid[1] - lon_grid[0]
    r = (lat - lat_grid[0]) / dlat                         # fractional row index
    c = (lon - lon_grid[0]) / dlon                         # fractional column index
    r0 = np.clip(np.floor(r).astype(int), 0, len(lat_grid) - 2)
    c0 = np.clip(np.floor(c).astype(int), 0, len(lon_grid) - 2)
    fr, fc = r - r0, c - c0
    return ((1 - fr) * (1 - fc) * values[r0, c0] + (1 - fr) * fc * values[r0, c0 + 1]
            + fr * (1 - fc) * values[r0 + 1, c0] + fr * fc * values[r0 + 1, c0 + 1])


def rain_rate_001(lat, lon):
    """R0.01 (mm/h) exceeded for 0.01 % of an average year, ITU-R P.837-8 map."""
    return _bilinear(_load("R001"), _load("LAT_R001")[:, 0], _load("LON_R001")[0, :], lat, lon)


def isotherm_height(lat, lon):
    """h0 (km), mean annual 0 deg C isotherm height, ITU-R P.839-4 map."""
    return _bilinear(_load("h0"), _load("LAT_h0")[:, 0], _load("LON_h0")[0, :], lat, lon)


def rain_height(lat, lon):
    """hR = h0 + 0.36 (km), ITU-R P.839-4 eq. (1)."""
    return isotherm_height(lat, lon) + 0.36


def monthly_total(lat, lon, month):
    """MT (mm): long-term monthly mean total rainfall for month 1..12, ITU-R P.837-8 map."""
    return _bilinear(_load(f"MT_{month:02d}"), _load("LAT_MT")[:, 0], _load("LON_MT")[0, :], lat, lon)


def annual_total(lat, lon):
    """Sum of the 12 monthly mean totals (mm/year), for comparison with NSO station records."""
    return sum(monthly_total(lat, lon, m) for m in range(1, 13))
