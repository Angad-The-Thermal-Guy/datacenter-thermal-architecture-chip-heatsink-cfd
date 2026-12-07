"""Mesh study (report 3.4, Fig 3) and the Grid Convergence Index of Celik et al. (2008).

    python -m analysis.mesh_gci
"""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def gci(N1: float, N2: float, N3: float, phi1: float, phi2: float, phi3: float, dim: int = 3,
        Fs: float = 1.25, iters: int = 200) -> dict:
    """Celik et al. (2008) procedure. Index 1 = finest mesh. Returns p, phi_ext, e_a, e_ext, GCI_fine.

    Returns {'converged': False} when the solution is not in the asymptotic range
    (oscillatory, or differences not shrinking), where Richardson extrapolation is not valid.
    """
    r21 = (N1 / N2) ** (1 / dim)
    r32 = (N2 / N3) ** (1 / dim)
    e21, e32 = phi2 - phi1, phi3 - phi2
    if e21 == 0 or e32 / e21 <= 0:
        return {"converged": False, "reason": "oscillatory or zero difference", "r21": r21, "r32": r32}
    if abs(e21) >= abs(e32):
        return {"converged": False, "reason": "differences do not shrink with refinement", "r21": r21, "r32": r32}
    s = math.copysign(1, e32 / e21)
    p = 1.0
    for _ in range(iters):
        q = math.log((r21**p - s) / (r32**p - s))
        p_new = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
        if abs(p_new - p) < 1e-10:
            break
        p = p_new
    phi_ext = (r21**p * phi1 - phi2) / (r21**p - 1)
    e_a = abs((phi1 - phi2) / phi1)
    e_ext = abs((phi_ext - phi1) / phi_ext)
    return {"converged": True, "r21": r21, "r32": r32, "p": p, "phi_ext": phi_ext,
            "e_a": e_a, "e_ext": e_ext, "GCI_fine": Fs * e_a / (r21**p - 1)}


def run() -> dict:
    m = pd.read_csv(ROOT / "data" / "mesh_study_digitized.csv")
    N = m.elements_million.values * 1e6
    T = m.max_chip_temp_C.values
    steps = [{"from_M": float(N[i] / 1e6), "to_M": float(N[i + 1] / 1e6), "dT_K": float(T[i + 1] - T[i]),
              "rel_pct": float(100 * (T[i + 1] - T[i]) / T[i])} for i in range(len(N) - 1)]
    g = {k: (float(v) if isinstance(v, float) else v) for k, v in gci(*map(float, (N[3], N[2], N[1], T[3], T[2], T[1]))).items()}
    return {"steps": steps, "gci_finest_triplet": g,
            "adopted_mesh_M": 1.35, "change_adopted_to_finest_K": float(T[3] - T[1])}


if __name__ == "__main__":
    r = run()
    for s in r["steps"]:
        print(f"{s['from_M']:.2f}M -> {s['to_M']:.2f}M: {s['dT_K']:+.2f} K ({s['rel_pct']:+.2f} %)")
    print(r["gci_finest_triplet"])
