"""Energy balances, machine-level totals and CAD/model consistency."""
import json
from pathlib import Path

import pytest
import yaml

from analysis.heatsink_model import Geometry

ROOT = Path(__file__).resolve().parents[1]


def test_machine_heat_load():
    assert 350 * 8 * 20 * 30 * 8 == pytest.approx(13.44e6)


def test_coolant_rise_per_chip():
    rho, cp = 997.0, 4180.0
    assert 350 / (rho * 2.25 / 60000 * cp) == pytest.approx(2.24, abs=0.01)     # final design
    assert 350 / (rho * 0.856 / 60000 * cp) == pytest.approx(5.89, abs=0.01)    # preliminary optimum


def test_heat_flux():
    assert 350 / (25e-3 * 25e-3) / 1e4 == pytest.approx(56.0)                  # W/cm2


def test_pumping_power_definition():
    assert 323.6 * 9 / 60000 / (0.7 * 0.92) * 1e3 == pytest.approx(75.4, abs=0.05)


def test_cad_and_model_agree_on_fins():
    p = yaml.safe_load((ROOT / "params" / "heatsink.yaml").read_text())
    f = p["final"]
    g = Geometry(W=f["base_w"] / 1e3, L=f["base_l"] / 1e3, H=f["fin_h"] / 1e3, t=f["fin_t"] / 1e3, gap=f["fin_gap"] / 1e3)
    v = json.loads((ROOT / "cad" / "verification.json").read_text())
    assert v["passed"]
    assert v["stages"]["S6"]["n_fins"] == g.n_fins == 11
