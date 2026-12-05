"""The lecture's simplified method must reproduce the Lecture 4 numbers."""
import pytest

from vnrain import roddy


def test_lecture4_in_class_case():
    v = roddy.rain_attenuation(100, 20, "V", 4.8, 0.0, 60.0)
    assert v["gamma"] == pytest.approx(9.32, abs=0.01)
    assert v["r"] == pytest.approx(0.891, abs=0.001)
    assert v["A"] == pytest.approx(46, abs=0.5)
    cp = roddy.rain_attenuation(100, 12, "CP", 4.8, 0.0, 60.0)
    assert cp["gamma"] == pytest.approx(4.66, abs=0.01)
    assert cp["A"] == pytest.approx(23, abs=0.2)


def test_lecture4_example_cp_coefficients():
    a, b = roddy.coefficients(12, "CP")          # Lecture 4 worked example: ac = 0.0178, bc = 1.209
    assert a == pytest.approx(0.0178, abs=1e-4)
    assert b == pytest.approx(1.209, abs=1e-3)
