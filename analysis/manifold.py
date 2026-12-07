"""Section 4.1.7-4.1.8: why the inlet pipe size decides the flow distribution.

A cold plate fed from a header distributes flow evenly only when the fin array's own
pressure drop is large compared with the dynamic pressure of the jet arriving from the
pipe. If the jet's momentum dominates, the coolant goes wherever the jet points (the far
fins, or straight down the middle) and the rest recirculates.

    distribution number  N = dp_core / (0.5 * rho * v_pipe^2)
    N << 1: jet-dominated -> skewed flow, recirculation, extra loss
    N >~ 1: core-dominated -> fins see nearly equal flow

    python -m analysis.manifold
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator

from analysis.props import WATER_CFD

ROOT = Path(__file__).resolve().parents[1]
Q_STUDY = 0.856  # LPM per chip, the preliminary blade optimum the manifold was designed at


def core_dp(q_lpm: float) -> float:
    """Bare fin-array pressure drop from CFD sweep 2 (same fins, idealised faces)."""
    s2 = pd.read_csv(ROOT / "data" / "sweep2_flow_inlet_temp.csv")
    g = s2.groupby("flow_per_chip_LPM").pressure_drop_Pa.mean()
    return float(PchipInterpolator(np.log(g.index.values), g.values)(math.log(q_lpm)))


def run(q_lpm: float = Q_STUDY) -> dict:
    rho = WATER_CFD["rho"]
    dpc = core_dp(q_lpm)
    pipes = pd.read_csv(ROOT / "data" / "pipe_diameter_study.csv")
    rows = []
    for _, r in pipes.iterrows():
        d = r.pipe_diameter_mm / 1000
        v = q_lpm / 60000 / (math.pi * d**2 / 4)
        qj = 0.5 * rho * v**2
        rows.append({"pipe_d_mm": r.pipe_diameter_mm, "v_pipe_m_s": v, "jet_dynamic_pressure_Pa": qj,
                     "core_dp_Pa": dpc, "N": dpc / qj, "cfd_dp_Pa": r.pressure_drop_Pa,
                     "cfd_Tmax_C": r.max_chip_temp_C})
    man = pd.read_csv(ROOT / "data" / "manifold_architectures.csv")
    a = man.set_index("case")
    return {"q_lpm": q_lpm, "core_dp_Pa": dpc, "pipes": rows,
            "a_vs_g": {"dT_K": float(a.loc["a", "max_chip_temp_C"] - a.loc["g", "max_chip_temp_C"]),
                       "ddp_Pa": float(a.loc["g", "pressure_drop_Pa"] - a.loc["a", "pressure_drop_Pa"])},
            "vanes_vs_a": {"dT_K": float(a.loc["h", "max_chip_temp_C"] - a.loc["a", "max_chip_temp_C"]),
                           "ddp_Pa": float(a.loc["h", "pressure_drop_Pa"] - a.loc["a", "pressure_drop_Pa"])}}


if __name__ == "__main__":
    r = run()
    print(f"bare fin-array dp at {r['q_lpm']} LPM: {r['core_dp_Pa']:.2f} Pa")
    for p in r["pipes"]:
        print(f"d={p['pipe_d_mm']:4.0f} mm  v={p['v_pipe_m_s']:.3f} m/s  jet q={p['jet_dynamic_pressure_Pa']:6.2f} Pa  "
              f"N={p['N']:.2f}  CFD dp={p['cfd_dp_Pa']:.2f} Pa  Tmax={p['cfd_Tmax_C']:.2f} C")
    print(r["a_vs_g"], r["vanes_vs_a"])
