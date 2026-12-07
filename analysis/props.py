"""Material and fluid properties. Report values unless marked ASSUMED (see assumptions.yaml)."""

# Coolant used inside the CFD model. The report says "constant thermophysical properties at a
# representative temperature" without listing them; ASSUMED to be Fluent's default water-liquid.
WATER_CFD = {"rho": 998.2, "cp": 4182.0, "k": 0.6, "mu": 1.003e-3}

# Coolant used in the blade-level algorithm (report 4.1.6.1, water at about 30 C).
WATER_BLADE = {"rho": 997.0, "cp": 4180.0, "mu": 8.9e-4}

# Solids (report Table 1, Table 2).
K_COPPER = 387.6
K_ALUMINIUM = 202.4
K_SILICON = 150.0
K_TIM = 15.0


def prandtl(f: dict) -> float:
    return f["mu"] * f["cp"] / f["k"]


def alpha(f: dict) -> float:
    return f["k"] / (f["rho"] * f["cp"])
