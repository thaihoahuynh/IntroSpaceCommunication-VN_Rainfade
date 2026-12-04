"""Look-angle tests against the worked examples of Lecture 3."""
import pytest

from vnrain.geometry import look_angles


def test_lecture3_example_3_1_azimuth():
    _, az, _ = look_angles(35.0, -100.0, sat_lon=-90.0)   # station 35°N 100°W, satellite 90°W
    assert az == pytest.approx(162.9, abs=0.1)


def test_lecture3_example_3_2_range_and_elevation():
    el, _, d = look_angles(35.0, -100.0, sat_lon=-90.0)
    assert d == pytest.approx(37215, abs=5)
    assert el == pytest.approx(48.0, abs=0.1)


def test_hanoi_and_hcmc():
    el, az, _ = look_angles(21.0286, 105.8334)
    assert el == pytest.approx(51.5, abs=0.1) and az == pytest.approx(126.1, abs=0.2)
    el, az, _ = look_angles(10.8777, 106.8016)
    assert el == pytest.approx(58.1, abs=0.1) and az == pytest.approx(111.9, abs=0.2)