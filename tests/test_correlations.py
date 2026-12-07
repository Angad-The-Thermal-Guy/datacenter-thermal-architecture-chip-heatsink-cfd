"""Every correlation must hit its textbook limit."""
import math

import pytest

from analysis import correlations as c


def test_fRe_limits():
    assert c.fRe_rect(1e-9) == pytest.approx(24.0, rel=1e-6)        # parallel plates
    assert c.fRe_rect(1.0) == pytest.approx(14.227, rel=2e-3)       # square duct


def test_nu_T_limits():
    assert c.nu_T_rect(1e-9) == pytest.approx(7.541, rel=1e-6)
    assert c.nu_T_rect(1.0) == pytest.approx(2.98, rel=1e-2)


def test_stephan_fully_developed_limit():
    assert c.nu_stephan_plates(10.0, 7.0) == pytest.approx(7.55, rel=1e-3)


def test_stephan_increases_in_entry_region():
    assert c.nu_stephan_plates(1e-3, 7.0) > c.nu_stephan_plates(1e-1, 7.0) > 7.55


def test_apparent_friction_tends_to_fully_developed():
    Re, Dh = 100.0, 0.005
    assert c.f_app_fanning(Re, 100.0, Dh, 24.0) * Re == pytest.approx(24.0, rel=1e-3)
    assert c.f_app_fanning(Re, 0.01, Dh, 24.0) * Re > 24.0


def test_fin_efficiency_limits():
    assert c.fin_efficiency(1e-6, 400, 1e-3, 0.02) == pytest.approx(1.0, abs=1e-6)
    mL = c.fin_m(5000, 400, 1e-3) * (0.5 + 0.5e-3)
    assert c.fin_efficiency(5000, 400, 1e-3, 0.5) == pytest.approx(1 / mL, rel=1e-3)   # infinitely long fin


def test_haaland_matches_colebrook():
    Re, rr = 1e5, 1e-4
    f = c.haaland_f(Re, rr)
    colebrook = (-2 * math.log10(rr / 3.7 + 2.51 / (Re * math.sqrt(f)))) ** -2
    assert f == pytest.approx(colebrook, rel=0.02)


def test_bejan_scaling():
    assert c.bejan_optimal_gap(0.05, 16 * 1.0, 1e-3, 1.4e-7) == pytest.approx(c.bejan_optimal_gap(0.05, 1.0, 1e-3, 1.4e-7) / 2)
