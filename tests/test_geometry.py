"""Check look angles against hand calculation / an online dish-pointing calculator."""
import pytest

from vnrain.geometry import look_angles


def test_hanoi():
    el, az, _ = look_angles(21.0286, 105.8334)
    assert el == pytest.approx(51.5, abs=0.2)
    assert az == pytest.approx(126.1, abs=0.5)


def test_hcmc_iu():
    el, az, _ = look_angles(10.8777, 106.8016)
    assert el == pytest.approx(58.1, abs=0.2)
    assert az == pytest.approx(111.9, abs=0.5)
