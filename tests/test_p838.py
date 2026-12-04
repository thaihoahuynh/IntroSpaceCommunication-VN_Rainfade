"""P.838-3 tests: Table 5 of the Recommendation and the ITU-R SG3 validation workbook."""
import numpy as np
import pandas as pd
import pytest

from vnrain import p838
from vnrain.io import DATA

VALEX = DATA / "raw" / "CG-3M3J-13-ValEx-Rev8.3.0.xlsx"


def test_table5_all_frequencies():
    """Closed-form fits must reproduce Table 5 (printed to 4-5 significant figures)."""
    t5 = pd.read_csv(DATA / "p838_table5.csv")
    kH, aH, kV, aV = p838.hv_coefficients(t5["f_GHz"].values)
    for ours, ref in [(kH, t5["kH"]), (aH, t5["aH"]), (kV, t5["kV"]), (aV, t5["aV"])]:
        assert np.max(np.abs(ours / ref.values - 1)) < 2e-3   # 0.2 %: rounding of the printed table


def test_valex_sheet_p838():
    """All 64 rows of sheet 'P.838-3 Sp.Att' (columns F..P, data from row 20)."""
    if not VALEX.exists():
        pytest.skip("ValEx workbook not downloaded - run scripts/fetch_data.py")
    v = pd.read_excel(VALEX, sheet_name="P.838-3 Sp.Att", header=None, skiprows=19, usecols="F:P")
    v.columns = ["el", "f", "R", "tau", "kH", "kV", "aH", "aV", "k", "alpha", "gamma"]
    v = v.dropna()
    k, alpha = p838.coefficients(v["f"].values, v["el"].values, v["tau"].values)
    gamma = p838.specific_attenuation(v["R"].values, v["f"].values, v["el"].values, v["tau"].values)
    assert len(v) == 64
    assert np.allclose(k, v["k"], rtol=1e-4)
    assert np.allclose(alpha, v["alpha"], rtol=1e-4)
    assert np.allclose(gamma, v["gamma"], rtol=1e-4)
