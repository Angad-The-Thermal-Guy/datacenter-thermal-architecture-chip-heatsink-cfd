"""Predict-then-compare: first-principles hand calcs (heatsink_model.py) against every CFD sweep.

    python -m analysis.heatsink_hand_calcs
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from analysis import correlations as c
from analysis.heatsink_model import Geometry, predict
from analysis.props import K_ALUMINIUM, WATER_CFD, alpha

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"


def flow_map() -> pd.DataFrame:
    s2 = pd.read_csv(D / "sweep2_flow_inlet_temp.csv")
    s2["theta"] = s2.max_chip_temp_K - s2.inlet_temp_K
    g = s2.groupby("flow_per_chip_LPM").agg(theta_cfd=("theta", "mean"), dp_cfd=("pressure_drop_Pa", "mean")).reset_index()
    rows = []
    for _, r in g.iterrows():
        p = predict(Geometry(), r.flow_per_chip_LPM)
        rows.append({"Q_LPM": r.flow_per_chip_LPM, "theta_cfd": r.theta_cfd, "theta_hand": p["theta"],
                     "dp_cfd": r.dp_cfd, "dp_hand": p["dp"], "Re": p["Re"], "Nu": p["Nu"], "h": p["h"],
                     "eta_fin": p["eta_fin"], "G_W_K": p["G_W_K"], "dT_fluid": p["dT_fluid"]})
    df = pd.DataFrame(rows)
    df["theta_err_pct"] = 100 * (df.theta_hand - df.theta_cfd) / df.theta_cfd
    df["dp_err_pct"] = 100 * (df.dp_hand - df.dp_cfd) / df.dp_cfd
    return df


def fin_geometry() -> pd.DataFrame:
    s1 = pd.read_csv(D / "sweep1_fin_geometry.csv")
    s1["theta"] = s1.max_chip_temp_K - s1.inlet_temp_K
    g = s1.groupby(["fin_thickness_mm", "fin_gap_mm", "flow_per_chip_LPM"]).agg(
        theta_cfd=("theta", "mean"), dp_cfd=("pressure_drop_Pa", "mean")).reset_index()
    rows = []
    for _, r in g.iterrows():
        geo = Geometry(t=r.fin_thickness_mm / 1000, gap=r.fin_gap_mm / 1000)
        p = predict(geo, r.flow_per_chip_LPM)
        rows.append({**r.to_dict(), "n_fins": geo.n_fins, "theta_hand": p["theta"], "dp_hand": p["dp"]})
    df = pd.DataFrame(rows)
    df["dp_ratio_hand_over_cfd"] = df.dp_hand / df.dp_cfd
    return df


def height() -> pd.DataFrame:
    h = pd.read_csv(D / "height_sweep_digitized.csv")
    rows = []
    for _, r in h.iterrows():
        p = predict(Geometry(W=0.075, L=0.100, H=r.fin_height_mm / 1000, gap=0.001), 1.0)
        rows.append({"H_mm": r.fin_height_mm, "T_cfd": r.max_chip_temp_C, "T_hand": 25 + p["theta"],
                     "dp_cfd": r.pressure_drop_Pa, "dp_hand": p["dp"], "eta_fin": p["eta_fin"], "mL": p["mL"],
                     "h": p["h"]})
    return pd.DataFrame(rows)


def length() -> pd.DataFrame:
    rows = []
    for _, r in pd.read_csv(D / "length_sweep.csv").iterrows():
        p = predict(Geometry(W=0.050, L=r.fin_length_mm / 1000, gap=0.001), 1.0)
        rows.append({"L_mm": r.fin_length_mm, "T_cfd": r.max_chip_temp_C, "T_hand": 25 + p["theta"],
                     "dp_cfd": r.pressure_drop_Pa, "dp_hand": p["dp"]})
    return pd.DataFrame(rows)


def run() -> dict:
    fm = flow_map()
    fg = fin_geometry()
    ht = height()
    ln = length()
    # knee of the height curve: fin parameter m from the S0 channel h
    p22 = predict(Geometry(W=0.075, L=0.100, H=0.022, gap=0.001), 1.0)
    m = c.fin_m(p22["h"], 387.6, 0.001)
    # how conductance scales with flow (hand calc), Q = 0.25 -> 10 LPM
    k_exp = math.log(fm.G_W_K.iloc[-1] / fm.G_W_K.iloc[0]) / math.log(fm.Q_LPM.iloc[-1] / fm.Q_LPM.iloc[0])
    # Bejan optimal gap at the operating pressure drop of the chosen fins (0.5 LPM)
    s_opt = c.bejan_optimal_gap(0.050, 0.731, WATER_CFD["mu"], alpha(WATER_CFD))
    # width: hand-calc delta between 75 and 50 mm
    w75 = predict(Geometry(W=0.075, L=0.100, gap=0.001), 1.0)["theta"]
    w50 = predict(Geometry(W=0.050, L=0.100, gap=0.001), 1.0)["theta"]
    # material: copper vs aluminium at the preliminary optimum flow
    cu = predict(Geometry(), 0.856)["theta"]
    al = predict(Geometry(k_solid=K_ALUMINIUM), 0.856)["theta"]
    pick = fg[(fg.fin_thickness_mm == 1.0) & (fg.flow_per_chip_LPM == 0.5)]
    p4 = pick[pick.fin_gap_mm == 3.0].iloc[0]
    p2 = pick[pick.fin_gap_mm == 1.0].iloc[0]
    return {
        "flow_map": fm.round(4).to_dict(orient="records"),
        "flow_map_theta_err_pct_range": [float(fm.theta_err_pct.min()), float(fm.theta_err_pct.max())],
        "flow_map_dp_err_pct_range": [float(fm.dp_err_pct.min()), float(fm.dp_err_pct.max())],
        "conductance_flow_exponent": k_exp,
        "fin_geometry": fg.round(4).to_dict(orient="records"),
        "height": ht.round(4).to_dict(orient="records"),
        "height_knee_mm": 2.0 / m * 1000,
        "length": ln.round(4).to_dict(orient="records"),
        "width_hand_dT_K": w50 - w75,
        "bejan_gap_mm": s_opt * 1000,
        "material_hand_dT_K": al - cu,
        "pitch_choice": {"T_pitch4": 25 + p4.theta_cfd, "dp_pitch4": p4.dp_cfd,
                         "T_pitch2": 25 + p2.theta_cfd, "dp_pitch2": p2.dp_cfd,
                         "dp_ratio": p2.dp_cfd / p4.dp_cfd},
    }


if __name__ == "__main__":
    r = run()
    print(pd.DataFrame(r["flow_map"])[["Q_LPM", "theta_cfd", "theta_hand", "theta_err_pct", "dp_cfd", "dp_hand", "dp_err_pct", "Re", "eta_fin", "G_W_K"]].to_string(index=False))
    print("conductance ~ Q^%.3f" % r["conductance_flow_exponent"])
    print("height knee 2/m = %.1f mm" % r["height_knee_mm"], "| Bejan gap %.2f mm" % r["bejan_gap_mm"],
          "| width dT hand %.2f K" % r["width_hand_dT_K"], "| Al-Cu hand %.1f K" % r["material_hand_dT_K"])
    print(r["pitch_choice"])
    fg = pd.DataFrame(r["fin_geometry"])
    print(fg.groupby("fin_gap_mm").dp_ratio_hand_over_cfd.agg(["min", "max"]))
