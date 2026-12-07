"""Hand calcs and the optimizer port against the report's numbers."""
import pytest

from analysis import blade_optimizer as bo
from analysis import heatsink_hand_calcs as hc
from analysis import mesh_gci, resistance_network, superposition


def test_table2_resistances():
    r = resistance_network.run()
    assert r["R_down"] == pytest.approx(11.887, abs=1e-3)
    assert r["R_up"] == pytest.approx(0.124, abs=1e-3)
    assert r["frac_down"] < 0.01


def test_pressure_drop_hand_calc_3mm_gaps():
    fm = hc.flow_map()
    low = fm[fm.Q_LPM <= 1.0]
    assert (low.dp_err_pct.abs() < 5).all()
    assert (fm.dp_err_pct.abs() < 15).all()


def test_theta_hand_calc_is_conservative_within_20pct():
    fm = hc.flow_map()
    assert ((fm.theta_err_pct > 0) & (fm.theta_err_pct < 20)).all()


def test_optimizer_port_reproduces_report():
    b = bo.optimum(bo.sweep(bo.Surrogate(bo.load_sweep3("report"), "scattered")))
    assert b.config == "4Px2S" and b.Qb_LPM == 9.0
    assert b.dp_total == pytest.approx(323.6, abs=0.5)
    assert b.dp_QD == pytest.approx(213.4, abs=0.1)
    assert b.dp_HS == pytest.approx(53.8, abs=0.1)
    assert b.dp_minor == pytest.approx(36.5, abs=0.1)
    assert b.dp_fric == pytest.approx(19.9, abs=0.1)
    assert b.P_pump_W * 1e3 == pytest.approx(75.4, abs=0.1)
    assert b.Tmax == pytest.approx(72.83, abs=0.1)


def test_theta_independent_of_inlet_temperature():
    r = superposition.run()
    assert r["sweep2"]["max_spread_K"] < 0.01
    assert r["sweep1"]["max_spread_K"] < 0.2


def test_gci_reproduces_celik_2008_example():
    g = mesh_gci.gci(18000, 8000, 4500, 6.063, 5.972, 5.863, dim=2)
    assert g["p"] == pytest.approx(1.53, abs=0.01)
    assert g["phi_ext"] == pytest.approx(6.1685, abs=1e-3)
    assert g["e_a"] == pytest.approx(0.015, abs=5e-4)
    assert g["GCI_fine"] == pytest.approx(0.022, abs=1e-3)
