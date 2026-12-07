"""+/-50 % sensitivity of the two decisions that rest on assumed numbers.

1. Blade optimizer: which topology and flow win if a loss coefficient, the QD curves,
   the hose roughness, the cold-plate dp or the pump efficiency is off by +/-50 %?
2. Cold-plate hand calc: how much does theta move if an ASSUMED input is off by +/-50 %?

    python -m analysis.sensitivity
"""
from __future__ import annotations

import pandas as pd

from analysis import blade_optimizer as bo
from analysis.heatsink_model import Geometry, predict


def blade() -> list[dict]:
    sur = bo.Surrogate(bo.load_sweep3("report"), "scattered")
    base = bo.optimum(bo.sweep(sur))
    rows = [{"parameter": "baseline", "factor": 1.0, "config": base.config, "Qb_LPM": base.Qb_LPM,
             "P_mW": base.P_pump_W * 1e3}]
    for key in ("qd", "minor", "heat_sink_dp", "roughness"):
        for fac in (0.5, 1.5):
            bo.SCALE[key] = fac
            b = bo.optimum(bo.sweep(sur))
            rows.append({"parameter": key, "factor": fac, "config": b.config, "Qb_LPM": b.Qb_LPM, "P_mW": b.P_pump_W * 1e3})
            bo.SCALE[key] = 1.0
    for fac in (0.5, 1.5):
        eta = min(bo.ETA_PUMP * bo.ETA_MOTOR * fac, 0.99)
        b = bo.optimum(bo.sweep(sur, eta=eta))
        rows.append({"parameter": "pump x motor efficiency", "factor": fac, "config": b.config, "Qb_LPM": b.Qb_LPM,
                     "P_mW": b.P_pump_W * 1e3})
    for tin in (28.4, 30.4):
        b = bo.optimum(bo.sweep(sur, tin_blade=tin))
        rows.append({"parameter": "blade inlet temperature (C)", "factor": tin, "config": b.config, "Qb_LPM": b.Qb_LPM,
                     "P_mW": b.P_pump_W * 1e3})
    return rows


def cold_plate(q_lpm: float = 2.25) -> list[dict]:
    t0 = predict(Geometry(), q_lpm)["theta"]
    rows = []
    for name, make in (("base thickness 3 mm", lambda f: (Geometry(base_t=0.003 * f), {})),
                       ("hot-spot position x_ref 0.5", lambda f: (Geometry(), {"x_ref": 0.5 * f}))):
        for fac in (0.5, 1.5):
            g, kw = make(fac)
            rows.append({"parameter": name, "factor": fac, "theta": predict(g, q_lpm, **kw)["theta"],
                         "delta_K": predict(g, q_lpm, **kw)["theta"] - t0})
    return rows


def run() -> dict:
    return {"blade": blade(), "cold_plate": cold_plate()}


if __name__ == "__main__":
    r = run()
    print(pd.DataFrame(r["blade"]).to_string(index=False))
    print(pd.DataFrame(r["cold_plate"]).round(3).to_string(index=False))
