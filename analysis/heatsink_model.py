"""First-principles model of the bare skived-fin cold plate (no TIM, idealised inlet/outlet faces).

Predicts the two numbers the CFD sweeps report: the pressure drop across the fin block and
theta = T_max - T_in (the rise of the hottest chip point above the coolant inlet).

Resistance chain, chip to coolant (all in K/W, Q = 350 W):

    theta = Q * [ R_die + R_plate(spreading + base + film) ] + x_ref * Q / (m_dot * c_p)

    R_die   = t_die / (k_Si * A_die)                       1-D conduction through the silicon
    R_plate = Lee et al. spreading resistance of a 25x25 mm source on the W x L x 3 mm copper
              base, cooled on top by an effective film h_eff = G_fins / (W L)
    G_fins  = h * (A_base,exposed + eta_f * A_fins)        finned-surface conductance
    h       = Nu * k / Dh,  Nu from Stephan (developing laminar flow between plates)
    x_ref   = 0.5: the hot spot sits over the chip centre, where the coolant has picked up
              about half of the heat (ASSUMED, varied in the sensitivity study)

Pressure drop: inlet contraction + developing-flow friction (Shah apparent f) + exit expansion.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from analysis import correlations as c
from analysis.props import K_COPPER, K_SILICON, WATER_CFD, prandtl

Q_CHIP = 350.0
DIE = 0.025
DIE_T = 0.5e-3


@dataclass
class Geometry:
    W: float = 0.050       # m, across the fins
    L: float = 0.050       # m, along the flow
    H: float = 0.022       # m, fin height
    t: float = 0.001       # m, fin thickness
    gap: float = 0.003     # m, fin gap
    base_t: float = 0.003  # m, ASSUMED base thickness
    k_solid: float = K_COPPER

    @property
    def n_fins(self) -> int:
        return math.floor((self.W - self.gap) / (self.t + self.gap))

    @property
    def open_width(self) -> float:
        return self.W - self.n_fins * self.t

    @property
    def A_flow(self) -> float:
        return self.open_width * self.H

    @property
    def Dh(self) -> float:
        return 4 * self.gap * self.H / (2 * (self.gap + self.H))

    @property
    def A_fins(self) -> float:
        return self.n_fins * 2 * self.H * self.L

    @property
    def A_base_exposed(self) -> float:
        return self.open_width * self.L


def predict(g: Geometry, Q_LPM: float, fluid: dict = WATER_CFD, x_ref: float = 0.5, q: float = Q_CHIP) -> dict:
    rho, cp, k, mu = fluid["rho"], fluid["cp"], fluid["k"], fluid["mu"]
    Pr = prandtl(fluid)
    V = Q_LPM / 60000.0
    u = V / g.A_flow
    Re = rho * u * g.Dh / mu

    # ---------------- hydraulics
    alpha = g.gap / g.H
    fRe = c.fRe_rect(alpha)
    f_app = c.f_app_fanning(Re, g.L, g.Dh, fRe)
    q_dyn = 0.5 * rho * u**2
    sigma = g.open_width / g.W
    K_c = 0.42 * (1 - sigma)            # abrupt contraction (same form as the blade algorithm)
    K_e = (1 - sigma) ** 2              # abrupt (Borda-Carnot) expansion
    dp_fric = 4 * f_app * (g.L / g.Dh) * q_dyn
    dp = dp_fric + (K_c + K_e) * q_dyn

    # ---------------- heat transfer
    Dh_pl = 2 * g.gap
    X = g.L / (Dh_pl * (rho * u * Dh_pl / mu) * Pr)
    Nu = c.nu_stephan_plates(X, Pr)
    h = Nu * k / Dh_pl
    eta = c.fin_efficiency(h, g.k_solid, g.t, g.H)
    G = h * (g.A_base_exposed + eta * g.A_fins)
    h_eff = G / (g.W * g.L)
    R_die = DIE_T / (K_SILICON * DIE**2)
    R_plate = c.plate_resistance_max(DIE**2, g.W * g.L, g.base_t, g.k_solid, h_eff)
    m_dot = rho * V
    dT_fluid = q / (m_dot * cp)
    theta = q * (R_die + R_plate) + x_ref * dT_fluid
    return {
        "Q_LPM": Q_LPM, "u_channel": u, "Re": Re, "X_star": X, "Nu": Nu, "h": h, "eta_fin": eta,
        "mL": c.fin_m(h, g.k_solid, g.t) * (g.H + g.t / 2), "G_W_K": G, "R_die": R_die, "R_plate": R_plate,
        "dT_fluid": dT_fluid, "theta": theta, "dp": dp, "dp_fric": dp_fric,
    }
