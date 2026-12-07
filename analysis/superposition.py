"""Post-project observation: with constant fluid properties the temperature field is
linear in the inlet temperature, so theta = T_max - T_in depends on flow only.

Energy equation with constant rho, cp, k, mu and a flow field that does not depend on T:
    rho cp u.grad(T) = k lap(T) (+ viscous heating, independent of T)
Shift T -> T + c: every term is unchanged and the boundary conditions (fixed heat flux,
adiabatic walls) are unchanged, so T(x; T_in + c) = T(x; T_in) + c. One run per flow is
enough; inlet temperature can be added afterwards.

    python -m analysis.superposition
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def spread(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    df = df.copy()
    df["theta"] = df.max_chip_temp_K - df.inlet_temp_K
    g = df.groupby(keys).agg(n_runs=("theta", "size"), theta_mean=("theta", "mean"),
                             theta_min=("theta", "min"), theta_max=("theta", "max"),
                             dp_min=("pressure_drop_Pa", "min"), dp_max=("pressure_drop_Pa", "max"))
    g["theta_spread_K"] = g.theta_max - g.theta_min
    return g.reset_index()


def run() -> dict:
    s1 = pd.read_csv(ROOT / "data" / "sweep1_fin_geometry.csv")
    s2 = pd.read_csv(ROOT / "data" / "sweep2_flow_inlet_temp.csv")
    s3 = pd.read_csv(ROOT / "data" / "sweep3_final_module.csv")
    s3 = s3[s3.used_in_blade_optimizer == "yes"]
    out = {}
    for name, df, keys in (("sweep1", s1, ["fin_thickness_mm", "fin_gap_mm", "flow_per_chip_LPM"]),
                           ("sweep2", s2, ["flow_per_chip_LPM"]),
                           ("sweep3", s3, ["flow_per_chip_LPM"])):
        if "note" in df:
            df = df[~df.note.fillna("").str.startswith("outputs repeat")]
        g = spread(df, keys)
        multi = g[g.n_runs > 1]
        out[name] = {"runs": int(len(df)) + (1 if name == "sweep3" else 0), "unique_operating_points": int(len(g)),
                     "median_spread_K": float(multi.theta_spread_K.median()),
                     "max_spread_K": float(multi.theta_spread_K.max()),
                     "table": g.round(3).to_dict(orient="records")}
    out["total_runs"] = sum(out[k]["runs"] for k in ("sweep1", "sweep2", "sweep3"))
    out["runs_needed"] = sum(out[k]["unique_operating_points"] for k in ("sweep1", "sweep2", "sweep3"))
    return out


if __name__ == "__main__":
    r = run()
    for k in ("sweep1", "sweep2", "sweep3"):
        print(f"{k}: {r[k]['runs']} runs -> {r[k]['unique_operating_points']} needed; theta spread median "
              f"{r[k]['median_spread_K']:.3f} K, max {r[k]['max_spread_K']:.3f} K")
    print(f"total {r['total_runs']} -> {r['runs_needed']}")
