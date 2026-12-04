"""Map reading and bilinear interpolation, checked against the ITU-R SG3 validation workbook."""
import numpy as np
import pandas as pd
import pytest

from vnrain import maps
from vnrain.io import DATA

VALEX = DATA / "raw" / "CG-3M3J-13-ValEx-Rev8.3.0.xlsx"
need_maps = pytest.mark.skipif(not (maps.ZIP_837.exists() and maps.ZIP_839.exists()),
                               reason="ITU map ZIPs not downloaded - run scripts/fetch_data.py")
need_valex = pytest.mark.skipif(not VALEX.exists(), reason="ValEx workbook not downloaded")


@need_maps
@need_valex
def test_p839_h0_and_hr_valex():
    """Sheet 'P.839-4 Rain_Height': 8 sites, h0 and hR."""
    v = pd.read_excel(VALEX, sheet_name="P.839-4 Rain_Height", header=None, skiprows=21,
                      usecols="C:D,F:G").dropna()
    v.columns = ["lat", "lon", "h0", "hR"]
    assert np.allclose(maps.isotherm_height(v["lat"], v["lon"]), v["h0"], rtol=1e-6)
    assert np.allclose(maps.rain_height(v["lat"], v["lon"]), v["hR"], rtol=1e-6)


@need_maps
@need_valex
def test_r001_matches_valex_p618_inputs():
    """R0.01 used as input in sheet 'P.618-14 A_Rain' (column L) at each site (columns C, D).

    The workbook's R0.01 differs from the P.837-8 map by at most 0.03 % (0.02 mm/h): the map is a
    precomputed version of the P.837 Annex 1 method (difference < 0.3 mm/h, P.837-8 Annex 1).
    """
    v = pd.read_excel(VALEX, sheet_name="P.618-14 A_Rain", header=None, skiprows=22,
                      usecols="C:D,L").dropna().drop_duplicates()
    v.columns = ["lat", "lon", "R001"]
    assert np.allclose(maps.rain_rate_001(v["lat"], v["lon"]), v["R001"], rtol=5e-4)


@need_maps
@need_valex
def test_monthly_totals_match_valex_p837():
    """Monthly mean totals MT_ii in sheet 'P.837-7 Rp' (columns F..Q)."""
    v = pd.read_excel(VALEX, sheet_name="P.837-7 Rp", header=None, skiprows=21,
                      usecols="C:D,F:Q")
    v = v.apply(pd.to_numeric, errors="coerce").dropna().drop_duplicates(subset=[2, 3])
    for month in range(1, 13):
        ours = maps.monthly_total(v[2], v[3], month)
        assert np.allclose(ours, v[4 + month], rtol=1e-6, atol=1e-6)
