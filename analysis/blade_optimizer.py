"""Blade-level plumbing optimizer: Python port of the MATLAB script in the report appendix.

For each of four topologies (8P, 8S, 4Px2S, 2Px4S) and each blade flow 2..16 LPM:
  1. split the flow into branches, get per-chip flow and the coolant temperature rise per chip,
  2. inlet temperature of the LAST chip in a series string (the worst case),
  3. T_max of that chip from the CFD surrogate (sweep 3: TIM + manifold included),
  4. reject anything above 73 C or outside the CFD data (no extrapolation),
  5. blade pressure drop = quick-disconnects + cold plates in series + fittings + pipe friction,
  6. pumping power = dp * V / (eta_pump * eta_motor); keep the minimum.

Two surrogates for step 3:
  "scattered": linear interpolation on a Delaunay triangulation of (T_in, Q) - what the
               report used (MATLAB scatteredInterpolant).
  "physics":   T_max = T_in + theta(Q). The sweep data show theta does not depend on T_in
               (constant-property flow: the temperature field just shifts with the inlet),
               so a 1-D monotone fit of theta against log Q is enough.

The 4Px2S friction block is cut off at a page break in the report appendix; the missing
segments are completed as the mirror image of the inlet side (0.7 m header + 0.05 m QD
stub), which reproduces the report's 19.9 Pa friction term exactly.

    python -m analysis.blade_optimizer
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import LinearNDInterpolator, PchipInterpolator

ROOT = Path(__file__).resolve().parents[1]
RHO, CP, MU, EPS = 997.0, 4180.0, 8.9e-4, 1.0e-4
Q_CHIP, T_LIMIT = 350.0, 73.0
ETA_PUMP, ETA_MOTOR = 0.70, 0.92
D_BRANCH = 20e-3
PSI = 6894.757
# Multipliers used only by the sensitivity study (1.0 = report model).
SCALE = {"qd": 1.0, "minor": 1.0, "heat_sink_dp": 1.0, "roughness": 1.0}

CONFIGS = {"8P": (8, 1), "8S": (1, 8), "4Px2S": (4, 2), "2Px4S": (2, 4)}


def load_sweep3(rows: str = "report") -> pd.DataFrame:
    """rows='report': the 46 rows the MATLAB run used (Excel range B4:E49, i.e. without the
    three later verification runs DP0, DP41, DP48). rows='all': all 49 rows."""
    d = pd.read_csv(ROOT / "data" / "sweep3_final_module.csv")
    if rows == "report":
        d = d[d.used_in_blade_optimizer == "yes"]
    d = d.copy()
    d["Tin_C"] = d.inlet_temp_K - 273.15
    d["Tmax_C"] = d.max_chip_temp_K - 273.15
    return d


@dataclass
class Surrogate:
    data: pd.DataFrame
    kind: str = "scattered"

    def __post_init__(self) -> None:
        d = self.data
        q = d.flow_per_chip_LPM.round(5).values
        uq = np.unique(q)
        self._dp = PchipInterpolator(uq, [d.pressure_drop_Pa.values[q == x].mean() for x in uq], extrapolate=False)
        self._qmin, self._qmax = uq.min(), uq.max()
        self._tmin, self._tmax = d.Tin_C.min(), d.Tin_C.max()
        if self.kind == "scattered":
            self._T = LinearNDInterpolator(np.c_[d.Tin_C.values, d.flow_per_chip_LPM.values], d.Tmax_C.values)
        else:
            theta = d.Tmax_C - d.Tin_C
            med = [np.median(theta.values[q == x]) for x in uq]
            self._theta = PchipInterpolator(np.log(uq), med, extrapolate=False)

    def tmax(self, tin: float, q: float) -> float:
        if self.kind == "scattered":
            return float(self._T(tin, q))
        if not (self._qmin <= q <= self._qmax and self._tmin <= tin <= self._tmax):
            return math.nan
        return tin + float(self._theta(math.log(q)))

    def dp(self, q: float) -> float:
        return float(self._dp(q))


def haaland(v: float, D: float) -> tuple[float, float]:
    Re = RHO * abs(v) * D / MU
    return (-1.8 * math.log10(((EPS * SCALE['roughness'] / D) / 3.7) ** 1.11 + 6.9 / Re)) ** -2, Re


def fric(f: float, L: float, D: float, v: float) -> float:
    return f * (L / D) * 0.5 * RHO * v**2


def k_elbow(D: float) -> float:
    return float(np.interp(D / 0.0254, [1, 2, 4], [0.5, 0.39, 0.30]))


def quick_disconnect(qb: float) -> tuple[float, float]:
    """Per-QD pressure drop (Pa) and bore (m), piecewise vendor curves in psi vs LPM [report ref 7]."""
    if qb < 1.58:
        return 500.0, 6e-3
    if qb < 2.88:
        return PSI * 0.0042 * qb**1.9113, 10e-3          # SCG06
    if qb < 6.84:
        return PSI * 0.0016 * qb**1.7082, 13e-3          # SCG09
    return PSI * 0.0003 * qb**1.7946, 25.279e-3          # SCG12 / G3/4


def blade_point(cfg: str, qb: float, sur: Surrogate, tin_blade: float = 29.4, eta: float = ETA_PUMP * ETA_MOTOR) -> dict:
    m_par, n_ser = CONFIGS[cfg]
    vb = qb / 60000.0
    qc = qb / m_par
    vc = vb / m_par
    dT = Q_CHIP / (RHO * vc * CP)
    tin_last = tin_blade + (n_ser - 1) * dT
    out = {"config": cfg, "Qb_LPM": qb, "Qchip_LPM": qc, "dT_chip": dT, "Tin_last": tin_last,
           "Tmax": sur.tmax(tin_last, qc), "feasible": False}
    dpc = sur.dp(qc)
    if math.isnan(out["Tmax"]) or math.isnan(dpc) or out["Tmax"] > T_LIMIT:
        return out

    dqd, DQ = quick_disconnect(qb)
    vQ = vb / (math.pi * DQ**2 / 4)
    Ab = math.pi * D_BRANCH**2 / 4
    if cfg == "8P":
        Ah, Dh, Vh = 4 * Ab, 2 * D_BRANCH, vb / 2
    elif cfg == "4Px2S":
        Ah, Dh, Vh = 4 * Ab, 2 * D_BRANCH, vb
    elif cfg == "2Px4S":
        Ah, Dh, Vh = 2 * Ab, math.sqrt(2) * D_BRANCH, vb
    else:
        Ah, Dh, Vh = Ab, D_BRANCH, vb
    vh, vbr = Vh / Ah, vc / Ab
    fQ, ReQ = haaland(vQ, DQ)
    fh, Reh = haaland(vh, Dh)
    fb, Reb = haaland(vbr, D_BRANCH)
    qbr, qh, qQ = 0.5 * RHO * vbr**2, 0.5 * RHO * vh**2, 0.5 * RHO * vQ**2

    QD = 2 * dqd * SCALE['qd']
    HS = n_ser * dpc * SCALE['heat_sink_dp']
    if cfg == "8P":
        kel = k_elbow(Dh)
        minor = 4 * 1.0 * qbr + 2 * kel * qh + 2 * 0.4 * qbr
        fr = 2 * (fric(fQ, .05, DQ, vQ) + fric(fh, .11, Dh, vh) + fric(fh, .70, Dh, vh) + fric(fb, .05, D_BRANCH, vbr))
    elif cfg == "8S":
        if DQ < D_BRANCH:
            s = (DQ / D_BRANCH) ** 2
            minor = (1 - s) ** 2 * qbr + 0.42 * (1 - s) * qbr
        else:
            s = (D_BRANCH / DQ) ** 2
            minor = 0.42 * (1 - s) * qQ + (1 - s) ** 2 * qQ
        minor += 2 * 0.4 * qbr + 7 * 0.4 * qbr
        fr = 2 * fric(fQ, .05, DQ, vQ) + fric(fb, .05 + .10 * 6 + .30 + .05, D_BRANCH, vbr)
    elif cfg == "4Px2S":
        s = (DQ / Dh) ** 2
        minor = (1 - s) ** 2 * qh + 2 * 1.0 * qbr + 3 * 0.4 * qbr + 0.42 * (1 - s) * qQ
        fr = (fric(fQ, .05, DQ, vQ) + fric(fh, .70, Dh, vh) + fric(fb, .05 + .10 + .05, D_BRANCH, vbr)
              + fric(fh, .70, Dh, vh) + fric(fQ, .05, DQ, vQ))   # last two: completed (page break)
    else:  # 2Px4S
        kel = k_elbow(Dh)
        minor = 3 * 1.0 * qbr + kel * qh + 2 * 0.4 * qbr + 3 * 0.4 * qbr
        fr = (fric(fQ, .05, DQ, vQ) + fric(fh, .11, Dh, vh) + fric(fb, .05 + .10 * 3 + .05, D_BRANCH, vbr)
              + fric(fh, .30, Dh, vh) + fric(fQ, .75, DQ, vQ))
    minor *= SCALE['minor']
    dp_tot = QD + HS + minor + fr
    out.update(feasible=True, dp_QD=QD, dp_HS=HS, dp_minor=minor, dp_fric=fr, dp_total=dp_tot,
               P_pump_W=dp_tot * vb / eta, Re_QD=ReQ, Re_header=Reh, Re_branch=Reb,
               f_QD=fQ, f_header=fh, f_branch=fb, D_QD=DQ, D_header=Dh)
    return out


def sweep(sur: Surrogate, tin_blade: float = 29.4, qmin: float = 2.0, qmax: float = 16.0, step: float = 0.5,
          eta: float = ETA_PUMP * ETA_MOTOR) -> pd.DataFrame:
    flows = np.round(np.arange(qmin, qmax + 1e-9, step), 3)
    return pd.DataFrame([blade_point(c, q, sur, tin_blade, eta) for c in CONFIGS for q in flows])


def optimum(df: pd.DataFrame) -> pd.Series:
    feas = df[df.feasible]
    return feas.loc[feas.P_pump_W.idxmin()]


def run() -> dict:
    res = {}
    for rows in ("report", "all"):
        for kind in ("scattered", "physics"):
            sur = Surrogate(load_sweep3(rows), kind)
            best = optimum(sweep(sur))
            res[f"{rows}_{kind}"] = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                                    for k, v in best.items()}
    return res


if __name__ == "__main__":
    for k, b in run().items():
        print(f"{k:18s} {b['config']:6s} {b['Qb_LPM']:5.1f} LPM  Tmax {b['Tmax']:.2f} C  dp {b['dp_total']:.1f} Pa  "
              f"P {b['P_pump_W'] * 1e3:.1f} mW  (QD {b['dp_QD']:.1f}, HS {b['dp_HS']:.1f}, minor {b['dp_minor']:.1f}, fric {b['dp_fric']:.1f})")
