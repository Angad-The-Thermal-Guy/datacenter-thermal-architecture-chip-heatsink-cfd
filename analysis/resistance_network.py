"""Section 3.2: 1-D thermal resistance network above and below the GPU junction.

Reproduces report Table 2 from R = L/(kA) and R = 1/(hA), then solves the two-branch
network to show how the 350 W actually splits between the coolant and the board.

    python -m analysis.resistance_network
"""
from __future__ import annotations

Q = 350.0

# layer: (thickness m, area m2, k W/mK)  - report Table 2
DOWN = {
    "C4 bumps": (0.1e-3, 0.000625, 100.0),
    "Substrate": (0.8e-3, 0.000625, 1.0),
    "BGA": (0.8e-3, 0.000625, 100.0),
    "PCB": (1.2e-3, 0.002025, 1.0),
}
H_AMBIENT, A_AMBIENT = 10.0, 0.01      # natural convection to blade air (report note b)
TIM = (0.3e-3, 0.000625, 15.0)
R_HEAT_SINK = 0.092                    # report 4.1.10.1 (from the final CFD run)
T_COOLANT = 29.4                       # blade inlet; the report referenced R_up = 0.124 K/W to it
T_AIR = 35.0                           # ASSUMED blade air temperature (see assumptions.yaml)


def layers() -> dict:
    down = {k: L / (k_ * A) for k, (L, A, k_) in DOWN.items()}
    down["Ambient convection"] = 1.0 / (H_AMBIENT * A_AMBIENT)
    up = {"TIM (PG150A)": TIM[0] / (TIM[2] * TIM[1]), "Heat sink (CFD)": R_HEAT_SINK}
    return {"down": down, "up": up, "R_down": sum(down.values()), "R_up": sum(up.values())}


def split(R_up: float, R_down: float, T_c: float = T_COOLANT, T_a: float = T_AIR, q: float = Q) -> dict:
    """Junction node with two paths: (Tj - Tc)/R_up + (Tj - Ta)/R_down = q."""
    Tj = (q + T_c / R_up + T_a / R_down) / (1 / R_up + 1 / R_down)
    q_up = (Tj - T_c) / R_up
    q_down = (Tj - T_a) / R_down
    return {"Tj": Tj, "q_up": q_up, "q_down": q_down, "frac_down": q_down / q}


def run() -> dict:
    L = layers()
    s = split(L["R_up"], L["R_down"])
    return {**L, **s, "ratio_down_over_up": L["R_down"] / L["R_up"],
            "tim_dT": Q * L["up"]["TIM (PG150A)"], "tim_share_of_R_up": L["up"]["TIM (PG150A)"] / L["R_up"]}


if __name__ == "__main__":
    r = run()
    for side in ("down", "up"):
        for k, v in r[side].items():
            print(f"{side:4s} {k:20s} {v:8.4f} K/W")
    print(f"R_down {r['R_down']:.3f} K/W, R_up {r['R_up']:.3f} K/W, ratio {r['ratio_down_over_up']:.0f}x")
    print(f"Tj {r['Tj']:.2f} C, q_up {r['q_up']:.1f} W, q_down {r['q_down']:.2f} W ({100 * r['frac_down']:.2f} %)")
