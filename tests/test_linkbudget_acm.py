"""Link budget and ACM, checked against the worked examples of Lecture 10."""
import numpy as np
import pytest

from vnrain import acm, linkbudget as lb


def ex_10_23():
    """Lecture 10, Example 10.23: Ku DTH link, clear sky."""
    return lb.clear_sky(eirp_dbw=52, f_ghz=11.7, range_km=38000, d_m=0.6, eta=0.65,
                        t_sky_k=50, nf_db=0.6, losses_db=0.8, rs_mbaud=27.5)


def test_example_10_23_clear_sky():
    b = ex_10_23()
    assert b["G_dBi"] == pytest.approx(35.5, abs=0.05)
    assert b["Ts_K"] == pytest.approx(93, abs=0.5)
    assert b["GT_dBK"] == pytest.approx(15.8, abs=0.05)
    assert b["FSL_dB"] == pytest.approx(205.4, abs=0.05)
    assert b["CN0_dBHz"] == pytest.approx(90.2, abs=0.1)
    assert b["CN_dB"] == pytest.approx(15.8, abs=0.1)


def test_example_10_24_rain_fade_and_acm():
    b = ex_10_23()
    assert lb.rain_noise_rise_db(3.0, b["Ts_K"]) == pytest.approx(4.0, abs=0.05)
    cn = lb.cn_in_rain_db(b["CN_dB"], 3.0, b["Ts_K"])
    assert cn == pytest.approx(8.8, abs=0.1)
    idx = acm.best_modcod(cn, margin_db=0.0)
    assert acm.modcod_name(idx) == "8PSK 3/4"
    assert acm.throughput_mbps(idx, 27.5) == pytest.approx(62, abs=1.0)   # lecture: about 62 Mb/s


def test_outage_when_cn_too_low():
    assert acm.best_modcod(-5.0) == -1


def test_acm_beats_ccm():
    p = np.logspace(-3, np.log10(5), 50)
    cn = 16 - 20 * np.exp(-np.log10(p / 1e-3))      # any C/N that improves with p
    s = acm.annual_statistics(p, cn, 27.5)
    assert s["acm_mean_mbps"] > s["ccm_mean_mbps"]
    assert sum(s["time_share_pct"].values()) == pytest.approx(100.0)
