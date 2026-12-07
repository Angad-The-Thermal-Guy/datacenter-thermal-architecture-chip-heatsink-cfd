"""Standalone SVG diagrams (inline styles, hard colours, white background) for the README.

    python -m analysis.make_diagrams
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "diagrams"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#dc3c3d"
COPPER, WATER, WATER_D = "#c97b45", "#cce3fd", "#84b9f3"
FONT = "font-family:system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def svg(w: int, h: int, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker>'
            f'<marker id="arb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>'
            f'<marker id="aro" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker></defs>'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/><g style="{FONT}">{body}</g></svg>')


def t(x, y, s, size=13, fill=INK, anchor="start", weight="normal"):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def box(x, y, w, h, fill="#ffffff", stroke=INK2, rx=8, sw=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def line(x1, y1, x2, y2, c=INK2, sw=1.6, marker="ar", dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d}{m}/>'


# ----------------------------------------------------------------------------- 1. hierarchy
def hierarchy():
    levels = [("GPU chip", "350 W", "25 x 25 mm die, 56 W/cm2", "x 8"),
              ("Blade", "2.8 kW", "8 cold plates, 4P x 2S at 9 LPM", "x 20"),
              ("Rack", "56 kW", "20 blades on one manifold", "x 30"),
              ("Row", "1.68 MW", "30 racks", "x 8"),
              ("Machine", "13.44 MW", "8 rows, rejected by cooling towers", "")]
    b = t(30, 36, "From chip to chiller: every watt the GPU makes has to reach the outside air", 17, weight="bold")
    b += t(30, 58, "This repo is the bottom of the stack. Decisions made on one 50 mm cold plate are multiplied 38,400 times.", 13, INK2)
    x = 30
    for i, (name, p, sub, mult) in enumerate(levels):
        hl = i < 2
        b += box(x, 85, 168, 120, "#eef5fe" if hl else "#ffffff", BLUE if hl else INK2, sw=2 if hl else 1.5)
        b += t(x + 84, 115, name, 15, anchor="middle", weight="bold")
        b += t(x + 84, 148, p, 22, BLUE if hl else INK, anchor="middle", weight="bold")
        for k, part in enumerate(sub.split(", ")):
            b += t(x + 84, 172 + 16 * k, part, 11.5, INK2, anchor="middle")
        if mult:
            b += line(x + 170, 145, x + 196, 145)
            b += t(x + 183, 136, mult, 12, INK2, anchor="middle")
        x += 200
    b += box(30, 230, 968, 74, "#f9f9f9", GRID, rx=8)
    b += t(48, 256, "Warm-water loop: cooling tower -> heat exchanger -> 29.4 C supply to every blade -> back at about 34 C", 13.5)
    b += t(48, 280, "No chiller in normal operation, so the running cost that is left to fight is pumping power: dp x flow / efficiency.", 13, INK2)
    b += t(30, 330, "Highlighted: the levels designed in this repo (report sections 2.1, 2.2, 3.2, 3.3 and 4.1).", 12, INK2)
    return svg(1030, 345, b)


# ----------------------------------------------------------------------------- 2. resistance network
def resistor(x, y, label, val, color=INK2, w=150):
    return box(x, y, w, 34, "#ffffff", color, rx=6) + t(x + w / 2, y + 15, label, 12, anchor="middle") + \
        t(x + w / 2, y + 29, val, 11.5, INK2, anchor="middle")


def resistance():
    b = t(30, 34, "Where can 350 W go? Two paths out of the junction", 17, weight="bold")
    b += t(30, 56, "R = L / kA for each layer, R = 1 / hA for the films (report Table 2)", 13, INK2)
    cx = 460
    # up path
    b += box(cx - 100, 80, 200, 40, "#eef5fe", BLUE) + t(cx, 106, "Coolant, 29.4 C", 14, anchor="middle", weight="bold")
    b += resistor(cx - 75, 140, "Cold plate (CFD)", "0.092 K/W", BLUE)
    b += resistor(cx - 75, 190, "TIM pad PG150A", "0.032 K/W", BLUE)
    b += line(cx, 188, cx, 176, BLUE, marker="arb") + line(cx, 138, cx, 122, BLUE, marker="arb")
    b += f'<circle cx="{cx}" cy="262" r="26" fill="{ORANGE}"/>' + t(cx, 258, "GPU", 12, "#ffffff", "middle", "bold") + \
        t(cx, 273, "350 W", 11, "#ffffff", "middle")
    b += line(cx, 236, cx, 226, BLUE, marker="arb")
    # down path
    ys = [(300, "C4 bumps", "0.0016 K/W"), (345, "Package substrate", "1.28 K/W"), (390, "BGA", "0.013 K/W"),
          (435, "PCB", "0.593 K/W"), (480, "Natural convection", "10.0 K/W")]
    b += line(cx, 288, cx, 298)
    for y, lab, v in ys:
        b += resistor(cx - 75, y, lab, v)
        if y < 480:
            b += line(cx, y + 34, cx, y + 44)
    b += line(cx, 514, cx, 526)
    b += box(cx - 100, 528, 200, 40, "#f9f9f9", INK2) + t(cx, 554, "Blade air, about 35 C", 14, anchor="middle", weight="bold")
    # summaries
    b += box(620, 120, 360, 110, "#eef5fe", BLUE)
    b += t(640, 148, "Up: R = 0.124 K/W", 15, BLUE, weight="bold")
    b += t(640, 172, "346.9 W (99.1 %) goes to the water", 13.5)
    b += t(640, 196, "This is the only path the CFD has to resolve.", 12.5, INK2)
    b += t(640, 216, "The TIM alone costs 11.2 K.", 12.5, INK2)
    b += box(620, 380, 360, 110, "#ffffff", INK2)
    b += t(640, 408, "Down: R = 11.887 K/W", 15, weight="bold")
    b += t(640, 432, "96 times more resistive: 3.2 W (0.9 %)", 13.5)
    b += t(640, 456, "Safe to drop the package, PCB and air from", 12.5, INK2)
    b += t(640, 476, "the model and put the full 350 W into the base.", 12.5, INK2)
    b += t(30, 300, "Why bother?", 14, weight="bold")
    for k, s in enumerate(["Meshing the C4 bumps, substrate,", "BGA and PCB for every one of the", "~190 design runs would have cost",
                           "more than the cold plate itself.", "", "Ten minutes of 1-D arithmetic", "removed them with a quantified",
                           "error of under 1 % of the heat."]):
        b += t(30, 324 + 20 * k, s, 13, INK2)
    return svg(1010, 590, b)


# ----------------------------------------------------------------------------- 3. boundary conditions
def boundary():
    b = t(30, 34, "Boundary conditions of the conjugate model (side section along the flow)", 17, weight="bold")
    x0, y0 = 170, 190
    # fluid domain
    b += f'<path d="M{x0},{y0 + 40} L{x0 + 60},{y0} L{x0 + 440},{y0} L{x0 + 500},{y0 + 40} L{x0 + 500},{y0 + 200} L{x0},{y0 + 200} z" fill="{WATER}" stroke="{WATER_D}" stroke-width="1.5"/>'
    b += box(x0 + 20, y0 - 70, 50, 72, WATER, WATER_D, rx=0) + box(x0 + 430, y0 - 70, 50, 72, WATER, WATER_D, rx=0)
    # fins (side view: one fin silhouette) and base
    b += box(x0 + 100, y0 + 30, 300, 170, "#e9b892", COPPER, rx=0)
    b += t(x0 + 250, y0 + 110, "copper fins (seen edge-on)", 13, INK, "middle")
    b += box(x0 + 100, y0 + 200, 300, 26, COPPER, COPPER, rx=0) + t(x0 + 250, y0 + 218, "3 mm copper base", 12, "#ffffff", "middle")
    b += box(x0 + 175, y0 + 226, 150, 8, "#9a9a9a", "#9a9a9a", rx=0)
    b += box(x0 + 175, y0 + 234, 150, 10, "#3a3a44", "#3a3a44", rx=0)
    # arrows and labels
    b += line(x0 + 45, y0 - 110, x0 + 45, y0 - 74, BLUE, 2.5, "arb")
    b += t(x0 + 45, y0 - 118, "Inlet: fixed volume flow, fixed T_in", 13, BLUE, "middle", "bold")
    b += line(x0 + 455, y0 - 74, x0 + 455, y0 - 110, ORANGE, 2.5, "aro")
    b += t(x0 + 455, y0 - 118, "Outlet: 0 Pa gauge", 13, ORANGE, "middle", "bold")
    for k in range(6):
        xx = x0 + 185 + 26 * k
        b += line(xx, y0 + 290, xx, y0 + 250, RED, 2, None) + f'<path d="M{xx - 5},{y0 + 256} L{xx},{y0 + 246} L{xx + 5},{y0 + 256} z" fill="{RED}"/>'
    b += t(x0 + 250, y0 + 312, "Uniform heat flux: 350 W over 25 x 25 mm = 560 kW/m2 (56 W/cm2)", 13, RED, "middle", "bold")
    b += t(x0 + 250, y0 + 332, "applied under the die; TIM added as 0.032 K/W in the final model", 12, INK2, "middle")
    notes = [("All other outer walls: adiabatic (Section 3.2 shows < 1 % of heat leaves another way)", INK),
             ("Every wetted wall: no slip; solid-fluid faces: coupled (conjugate heat transfer)", INK),
             ("Laminar, steady, incompressible, constant properties; Re < 2300 in the fins", INK),
             ("SIMPLE, PRESTO! pressure, first-order upwind; residuals 1e-3 (flow), 1e-6 (energy)", INK2)]
    for k, (s, c) in enumerate(notes):
        b += t(30, 570 + 22 * k, s, 13, c)
    b += t(x0 + 520, y0 + 60, "fluid domain", 12, INK2) + t(x0 + 520, y0 + 76, "(water)", 12, INK2)
    return svg(860, 670, b)


# ----------------------------------------------------------------------------- 4. manifold architectures
def mani_cell(x, y, case, shape, ports, T, dp, verdict, hl=False):
    W, L, H = 120, 120, 34   # fin block and header sizes (drawing units)
    cx = x + 90
    top, bot = y + 44, y + 44 + H + L + H
    b = box(x, y, 180, 300, "#eef5fe" if hl else "#ffffff", BLUE if hl else GRID, rx=10, sw=2 if hl else 1.2)
    b += t(x + 12, y + 22, f"({case}) {shape}", 13, BLUE if hl else INK, weight="bold")
    # header outline
    def header(y_edge, sign):
        ye = y_edge + sign * H
        if shape.startswith("isosceles"):
            return f'M{cx - W / 2},{y_edge} L{cx - 25},{ye} L{cx + 25},{ye} L{cx + W / 2},{y_edge}'
        if shape.startswith("trapezoidal"):
            return f'M{cx - W / 2},{y_edge} L{cx - W / 2},{y_edge + sign * 12} L{cx + W / 2},{ye} L{cx + W / 2},{y_edge}'
        return f'M{cx - W / 2},{y_edge} L{cx - W / 2},{ye} L{cx + W / 2},{ye} L{cx + W / 2},{y_edge}'
    yt, yb = top + H, top + H + L
    for ye, sg in ((yt, -1), (yb, 1)):
        b += f'<path d="{header(ye, sg)} z" fill="{WATER}" stroke="{WATER_D}" stroke-width="1.2"/>'
    b += f'<rect x="{cx - W / 2}" y="{yt}" width="{W}" height="{L}" fill="{WATER}" stroke="{WATER_D}" stroke-width="1.2"/>'
    for k in range(11):
        fx = cx - W / 2 + 6 + k * 10.8
        b += f'<rect x="{fx}" y="{yt}" width="3" height="{L}" fill="{COPPER}"/>'
    b += f'<rect x="{cx - 30}" y="{yt + 30}" width="60" height="60" fill="none" stroke="{RED}" stroke-dasharray="4 3" stroke-width="1.3"/>'
    # ports
    def circ(px, py, c):
        return f'<circle cx="{px}" cy="{py}" r="10" fill="#ffffff" stroke="{c}" stroke-width="2.2"/><circle cx="{px}" cy="{py}" r="3" fill="{c}"/>'
    if ports == "TCIO":
        b += circ(cx, yt - H / 2, BLUE) + circ(cx, yb + H / 2, ORANGE)
    elif ports == "TRILO":
        b += circ(cx + W / 2 - 14, yt - H / 2 + 2, BLUE) + circ(cx - W / 2 + 14, yb + H / 2 - 2, ORANGE)
    elif ports == "FIFO":
        b += line(cx, yt - H - 6, cx, yt - H + 14, BLUE, 3, "arb") + line(cx, yb + H - 14, cx, yb + H + 6, ORANGE, 3, "aro")
    else:  # SISO: side entry along the header
        b += line(cx + W / 2 + 26, yt - H / 2, cx + W / 2 - 2, yt - H / 2, BLUE, 3, "arb")
        b += line(cx - W / 2 + 2, yb + H / 2, cx - W / 2 - 26, yb + H / 2, ORANGE, 3, "aro")
    if case == "h":
        for k in range(3):
            yy = yt - H + 9 + k * 9
            b += f'<path d="M{cx + W / 2 - 4},{yy} L{cx - W / 2 + 30 + 18 * k},{yy} q-8,0 -8,8" fill="none" stroke="{INK}" stroke-width="1.4"/>'
    b += t(x + 12, bot + 22, f"{T:.2f} C   {dp:.2f} Pa", 13, INK, weight="bold")
    b += t(x + 12, bot + 40, verdict, 11.5, BLUE if hl else INK2)
    return b


def manifolds():
    data = [("a", "isosceles", "TCIO", 64.27, 45.45, "selected"), ("b", "trapezoidal", "SISO", 76.57, 39.50, "jet starves near fins"),
            ("c", "rectangular", "SISO", 74.64, 46.60, "skew + recirculation"), ("d", "isosceles", "FIFO", 73.96, 36.84, "centre jet, sides starved"),
            ("e", "trapezoidal", "TRILO", 66.66, 49.79, "flow hugs the diagonal"), ("f", "rectangular", "TRILO", 69.43, 50.00, "diagonal + swirl"),
            ("g", "rectangular", "TCIO", 63.43, 49.80, "runner-up: +4.35 Pa"), ("h", "rect. + vanes", "SISO", 69.00, 18.54, "uniform, but +4.7 K")]
    b = t(20, 32, "Eight ways to get water in and out of the same fins (top view, 0.856 LPM, 10 mm pipes)", 17, weight="bold")
    b += t(20, 54, "Blue = inlet, orange = outlet. Circle = vertical pipe on top; arrow = horizontal pipe. Dashed red square = the 25 mm chip.", 12.5, INK2)
    for i, d in enumerate(data):
        b += mani_cell(20 + (i % 4) * 196, 72 + (i // 4) * 318, *d, hl=d[0] == "a")
    b += t(20, 718, "SISO single side inlet/outlet | FIFO face inlet, face outlet | TRILO top-right inlet, left outlet | TCIO top-centre inlet and outlet", 12, INK2)
    return svg(810, 732, b)


# ----------------------------------------------------------------------------- 5. jet vs core
def jet_vs_core():
    b = t(20, 32, "Who decides where the water goes: the jet or the fins?", 17, weight="bold")
    for k, (title, sub, N, skew) in enumerate([("10 mm pipe: jet-dominated", "0.5 rho v^2 = 16.5 Pa vs 1.3 Pa through the fins", "N = 0.08", True),
                                               ("20 mm pipe: fin-dominated", "0.5 rho v^2 = 1.0 Pa vs 1.3 Pa through the fins", "N = 1.27", False)]):
        x0 = 20 + k * 420
        b += box(x0, 50, 400, 330, "#ffffff", GRID, rx=10)
        b += t(x0 + 16, 76, title, 14.5, ORANGE if skew else BLUE, weight="bold")
        b += t(x0 + 16, 96, sub, 12, INK2)
        b += f'<rect x="{x0 + 60}" y="140" width="280" height="40" fill="{WATER}" stroke="{WATER_D}"/>'
        b += f'<rect x="{x0 + 60}" y="180" width="280" height="140" fill="{WATER}" stroke="{WATER_D}"/>'
        for i in range(10):
            b += f'<rect x="{x0 + 74 + i * 27}" y="182" width="5" height="136" fill="{COPPER}"/>'
        pw = 14 if skew else 30
        b += f'<rect x="{x0 + 200 - pw / 2}" y="104" width="{pw}" height="36" fill="{WATER}" stroke="{WATER_D}"/>'
        for i in range(9):
            xc = x0 + 89 + i * 27
            if skew:
                wdt = 1.2 + 4.5 * max(0, 1 - abs(i - 4) / 2.2)
                b += line(xc, 190, xc, 300, BLUE, wdt, None)
            else:
                b += line(xc, 190, xc, 300, BLUE, 2.6, None)
        if skew:
            b += f'<path d="M{x0 + 200},{140} q-50,30 -110,8 q-20,-8 0,-6" fill="none" stroke="{ORANGE}" stroke-width="2" marker-end="url(#aro)"/>'
            b += f'<path d="M{x0 + 200},{140} q50,30 110,8 q20,-8 0,-6" fill="none" stroke="{ORANGE}" stroke-width="2" marker-end="url(#aro)"/>'
            b += t(x0 + 200, 350, "fast jet punches through; side channels starve;", 12, INK2, "middle")
            b += t(x0 + 200, 366, "header recirculates -> 55.5 Pa in CFD", 12, INK2, "middle")
        else:
            b += t(x0 + 200, 350, "slow inflow spreads in the header; every channel", 12, INK2, "middle")
            b += t(x0 + 200, 366, "gets a similar share -> 5.0 Pa in CFD (-91 %)", 12, INK2, "middle")
        b += t(x0 + 360, 128, N, 14, ORANGE if skew else BLUE, "end", "bold")
    b += t(20, 405, "N = (pressure drop of the fin array) / (dynamic pressure of the incoming jet). Design rule: keep N near or above 1.", 13)
    return svg(860, 420, b)


# ----------------------------------------------------------------------------- 6. blade topologies
def topologies():
    cfgs = [("8 parallel", 8, 1, "each plate gets 1/8 of the flow", "under 73 C from 12.5 LPM: 142 mW"),
            ("4 parallel x 2 series", 4, 2, "2 plates share each branch", "9 LPM, 72.8 C: 75.4 mW (selected)"),
            ("2 parallel x 4 series", 2, 4, "water warms 4 times per branch", "under 73 C from 7.5 LPM: 117 mW"),
            ("8 series", 1, 8, "all flow through every plate", "under 73 C from 7 LPM: 453 mW")]
    b = t(20, 32, "Same eight GPUs, four ways to plumb them", 17, weight="bold")
    for k, (name, mp, ns, sub, res) in enumerate(cfgs):
        x0 = 20 + k * 245
        hl = mp == 4
        b += box(x0, 50, 230, 340, "#eef5fe" if hl else "#ffffff", BLUE if hl else GRID, rx=10, sw=2 if hl else 1.2)
        b += t(x0 + 14, 74, name, 14, BLUE if hl else INK, weight="bold")
        b += line(x0 + 30, 100, x0 + 200, 100, BLUE, 4, None) + line(x0 + 30, 330, x0 + 200, 330, ORANGE, 4, None)
        cols = mp
        span = 170 / cols
        for c in range(cols):
            xc = x0 + 30 + span * (c + 0.5)
            b += line(xc, 100, xc, 330, INK2, 1.6, None)
            for s in range(ns):
                h = 200 / ns
                yc = 110 + h * s + h / 2
                bw, bh = min(18, span * 0.6), min(16, h * 0.55)
                b += f'<rect x="{xc - bw / 2}" y="{yc - bh / 2}" width="{bw}" height="{bh}" fill="{COPPER}" rx="2"/>'
        b += t(x0 + 14, 352, sub, 11, INK2)
        b += t(x0 + 14, 372, res, 11, BLUE if hl else INK, weight="bold" if hl else "normal")
    b += t(20, 412, "Blue = 29.4 C supply header, orange = return header. Brown = one cold plate on one GPU. Numbers from the optimizer port.", 12, INK2)
    return svg(1010, 425, b)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in (("hierarchy", hierarchy), ("resistance_network", resistance), ("boundary_conditions", boundary),
                     ("manifold_architectures", manifolds), ("jet_vs_core", jet_vs_core), ("blade_topologies", topologies)):
        (OUT / f"{name}.svg").write_text(fn())
    print(sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()
