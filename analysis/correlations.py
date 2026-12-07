"""Textbook correlations used by the hand calculations. Each one is tested against
its known limit in tests/test_correlations.py.

References
----------
[SL]  Shah & London (1978), Laminar Flow Forced Convection in Ducts.
[ST]  Stephan (1959), via VDI Heat Atlas: mean Nu for simultaneously developing
      laminar flow between parallel plates, constant wall temperature.
[LEE] Lee, Song, Au & Moran (1995), Constriction/spreading resistance model
      for electronics packaging, ASME/JSME Thermal Eng. Conf.
[BJ]  Bejan & Sciubba (1992) / Bejan, Convection Heat Transfer (4th ed.), optimal
      plate spacing for forced convection at fixed pressure drop.
[HA]  Haaland (1983), explicit Darcy friction factor.
[IN]  Incropera et al., Fundamentals of Heat and Mass Transfer (fin efficiency).
"""
from __future__ import annotations

import math


# --------------------------------------------------------------------------- ducts
def fRe_rect(alpha: float) -> float:
    """Fully developed laminar Fanning f*Re in a rectangular duct, aspect ratio alpha = short/long [SL]."""
    a = min(alpha, 1.0 / alpha)
    return 24.0 * (1 - 1.3553 * a + 1.9467 * a**2 - 1.7012 * a**3 + 0.9564 * a**4 - 0.2537 * a**5)


def nu_T_rect(alpha: float) -> float:
    """Fully developed laminar Nu, constant wall temperature, all four walls heated [SL]."""
    a = min(alpha, 1.0 / alpha)
    return 7.541 * (1 - 2.610 * a + 4.970 * a**2 - 5.119 * a**3 + 2.702 * a**4 - 0.548 * a**5)


def f_app_fanning(Re: float, L: float, Dh: float, fRe_fd: float, K_inf: float = 0.686, C: float = 2.9e-5) -> float:
    """Apparent Fanning friction factor for hydrodynamically developing laminar flow [SL, Shah 1978].

    K_inf and C default to the parallel-plate values (tall, narrow fin channels).
    """
    Lp = L / (Dh * Re)  # L+
    a = 3.44 / math.sqrt(Lp)
    return (a + (fRe_fd + K_inf / (4 * Lp) - a) / (1 + C / Lp**2)) / Re


def nu_stephan_plates(X: float, Pr: float) -> float:
    """Mean Nu, simultaneously developing laminar flow between plates, constant wall T [ST].

    X = L / (Dh Re Pr) with Dh = 2 * gap. Tends to 7.55 for X -> infinity.
    """
    return 7.55 + 0.024 * X**-1.14 / (1 + 0.0358 * Pr**0.17 * X**-0.64)


def haaland_f(Re: float, rel_rough: float) -> float:
    """Darcy friction factor, turbulent pipe flow [HA]."""
    return (-1.8 * math.log10((rel_rough / 3.7) ** 1.11 + 6.9 / Re)) ** -2


# --------------------------------------------------------------------------- fins
def fin_efficiency(h: float, k: float, t: float, H: float) -> float:
    """Straight rectangular fin, convecting both faces, corrected length Lc = H + t/2 [IN]."""
    m = math.sqrt(2 * h / (k * t))
    Lc = H + t / 2
    mL = m * Lc
    return math.tanh(mL) / mL if mL > 1e-12 else 1.0


def fin_m(h: float, k: float, t: float) -> float:
    return math.sqrt(2 * h / (k * t))


# --------------------------------------------------------------------------- spreading
def spreading_psi_max(eps: float, tau: float, Bi: float) -> float:
    """Dimensionless maximum spreading resistance of a centred circular source on a
    circular plate cooled by h on the far face [LEE]. R_sp = psi / (sqrt(pi) k a)."""
    lam = math.pi + 1.0 / (math.sqrt(math.pi) * eps)
    th = math.tanh(lam * tau)
    phi = (th + lam / Bi) / (1 + (lam / Bi) * th)
    return eps * tau / math.sqrt(math.pi) + (1 - eps) * phi / math.sqrt(math.pi)


def plate_resistance_max(q_area_src: float, area_plate: float, t: float, k: float, h_eff: float) -> float:
    """Total source-to-coolant resistance (K/W) of a plate: spreading + 1-D conduction + film [LEE]."""
    a = math.sqrt(q_area_src / math.pi)
    b = math.sqrt(area_plate / math.pi)
    eps, tau, Bi = a / b, t / b, h_eff * b / k
    r_sp = spreading_psi_max(eps, tau, Bi) / (math.sqrt(math.pi) * k * a)
    r_1d = t / (k * area_plate) + 1.0 / (h_eff * area_plate)
    return r_sp + r_1d


# --------------------------------------------------------------------------- optimal spacing
def bejan_optimal_gap(L: float, dp: float, mu: float, alpha_th: float) -> float:
    """Plate gap that maximises heat transfer from a stack at fixed pressure drop [BJ]."""
    Be = dp * L**2 / (mu * alpha_th)
    return 2.7 * L * Be**-0.25
