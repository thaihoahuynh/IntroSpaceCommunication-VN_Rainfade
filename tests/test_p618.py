"""ITU-R P.618-14 rain attenuation: all 64 rows of the ITU-R SG3 validation workbook."""
import numpy as np
import pandas as pd
import pytest

from vnrain import p618_rain
from vnrain.io import DATA

VALEX = DATA / "raw" / "CG-3M3J-13-ValEx-Rev8.3.0.xlsx"
COLS = ["lat", "lon", "sat_lon", "hs", "f", "el", "tau", "p", "hR", "R001",
        "Ls", "LG", "gammaR", "r001", "nu001", "LE", "A001", "beta", "Ap"]


@pytest.fixture(scope="module")
def valex():
    if not VALEX.exists():
        pytest.skip("ValEx workbook not downloaded - run scripts/fetch_data.py")
    v = pd.read_excel(VALEX, sheet_name="P.618-14 A_Rain", header=None, skiprows=22, usecols="C:U")
    v.columns = COLS
    return v.dropna()


def test_valex_has_64_rows(valex):
    assert len(valex) == 64


@pytest.mark.parametrize("name", ["Ls", "LG", "gammaR", "r001", "nu001", "LE", "A001", "beta", "Ap"])
def test_valex_every_step(valex, name):
    """Each intermediate quantity (steps 2-10) must match the ITU values."""
    v = valex
    out = p618_rain.rain_attenuation_steps(v["lat"], v["f"], v["el"], v["hs"], v["hR"],
                                           v["R001"], v["p"], v["tau"])
    assert np.allclose(out[name], v[name], rtol=1e-6, atol=1e-9)


def test_no_rain_above_station():
    assert p618_rain.rain_attenuation(10.0, 20.0, 50.0, 5.0, 4.8, 100.0, 0.01, 0.0) == 0.0


def test_more_availability_needs_more_margin():
    a = [p618_rain.rain_attenuation(10.88, 20.0, 58.1, 0.04, 4.9, 100.0, p, 45.0) for p in (0.5, 0.1, 0.01)]
    assert a[0] < a[1] < a[2]
