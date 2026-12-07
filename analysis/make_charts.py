"""All README charts, each rendered twice (light and dark) for GitHub's <picture> element.

Palette: validated categorical slots (blue, orange, aqua, yellow), one axis per panel,
two quantities with different units go in side-by-side panels, never a dual axis.

    python -m analysis.make_charts
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import blade_optimizer as bo
from analysis.heatsink_model import Geometry, predict

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "charts"
D = ROOT / "data"

THEMES = {
    "light": {"surface": "#ffffff", "ink": "#191919", "ink2": "#666666", "grid": "#e7e7e7", "axis": "#c2c2c2",
              "s": ["#257de0", "#f47230", "#00b894", "#f2a600"], "neg": "#257de0", "pos": "#ec4647",
              "limit": "#dc3c3d", "muted": "#c2c2c2"},
    "dark": {"surface": "#191919", "ink": "#efefef", "ink2": "#9c9c9c", "grid": "#303030", "axis": "#474747",
             "s": ["#338ced", "#e76624", "#00a888", "#d28e05"], "neg": "#338ced", "pos": "#eb6263",
             "limit": "#dc3c3d", "muted": "#5a5a5a"},
}
T = THEMES["light"]


def style(mode: str) -> None:
    global T
    T = THEMES[mode]
    plt.rcParams.update({
        "figure.facecolor": T["surface"], "axes.facecolor": T["surface"], "savefig.facecolor": T["surface"],
        "text.color": T["ink"], "axes.labelcolor": T["ink2"], "xtick.color": T["ink2"], "ytick.color": T["ink2"],
        "axes.edgecolor": T["axis"], "axes.grid": True, "grid.color": T["grid"], "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans", "font.size": 11,
        "axes.titlesize": 12.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 10,
        "legend.frameon": False, "legend.labelcolor": T["ink2"], "lines.linewidth": 2, "lines.markersize": 7,
    })


def save(fig, name: str, mode: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}-{mode}.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


def note(ax, text: str) -> None:
    ax.text(0, -0.2, text, transform=ax.transAxes, fontsize=9, color=T["ink2"], va="top")


# ----------------------------------------------------------------------------- charts
def flow_map(mode):
    r = json.loads((ROOT / "results" / "hand_calcs.json").read_text())["cold_plate"]
    fm = pd.DataFrame(r["flow_map"])
    q = np.geomspace(0.25, 10, 80)
    hand = [predict(Geometry(), x) for x in q]
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    a = ax[0]
    a.plot(q, [h["theta"] for h in hand], color=T["s"][0], label="Hand calc (predicted first)")
    a.plot(fm.Q_LPM, fm.theta_cfd, "o", color=T["s"][1], mec=T["surface"], mew=2, ms=8, label="CFD, Fluent")
    a.set_xscale("log"); a.set_xticks([0.25, 0.5, 1, 2, 4, 10]); a.set_xticklabels(["0.25", "0.5", "1", "2", "4", "10"])
    a.set_xlabel("Coolant flow per chip (LPM)"); a.set_ylabel("Hottest chip point above inlet (K)")
    a.set_title("Temperature rise: diminishing returns")
    a.annotate("40x more flow,\nonly 1.8x more conductance", xy=(6, 38.5), xytext=(1.2, 52), color=T["ink2"], fontsize=9.5,
               arrowprops=dict(arrowstyle="->", color=T["ink2"]))
    a.legend(loc="upper right")
    b = ax[1]
    b.plot(q, [h["dp"] for h in hand], color=T["s"][0], label="Hand calc")
    b.plot(fm.Q_LPM, fm.dp_cfd, "o", color=T["s"][1], mec=T["surface"], mew=2, ms=8, label="CFD")
    b.set_xscale("log"); b.set_yscale("log"); b.set_xticks([0.25, 0.5, 1, 2, 4, 10]); b.set_xticklabels(["0.25", "0.5", "1", "2", "4", "10"])
    b.set_xlabel("Coolant flow per chip (LPM)"); b.set_ylabel("Fin-array pressure drop (Pa)")
    b.set_title("Pressure drop: laminar, rising faster than linear")
    b.legend(loc="upper left")
    note(a, "Bare cold plate: 1 mm copper fins, 3 mm gaps, 50 x 50 x 22 mm, 350 W. CFD = report sweep 2 (60 runs).")
    fig.tight_layout(); save(fig, "flow_map", mode)


def height(mode):
    r = pd.DataFrame(json.loads((ROOT / "results" / "hand_calcs.json").read_text())["cold_plate"]["height"])
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2))
    a = ax[0]
    a.plot(r.H_mm, r.T_cfd, "o-", color=T["s"][1], mec=T["surface"], mew=2)
    a.axvline(22, color=T["ink2"], lw=1, ls="--")
    a.text(22.4, 57.2, "chosen: 22 mm\n55.03 C", color=T["ink"], fontsize=9.5)
    a.set_xlabel("Fin height (mm)"); a.set_ylabel("Max chip temperature (C)"); a.set_title("CFD: chip temperature bottoms out at 22 mm")
    b = ax[1]
    b.plot(r.H_mm, r.eta_fin, "-", color=T["s"][0])
    b.axvspan(18.3, 30, color=T["grid"], alpha=0.7, lw=0)
    b.text(18.8, 0.62, "mH > 2: extra height\nadds almost nothing", color=T["ink"], fontsize=9.5)
    b.set_xlabel("Fin height (mm)"); b.set_ylabel("Fin efficiency, hand calc (-)"); b.set_title("Why: tall fins stop conducting heat to their tips")
    note(a, "Fixed 1 LPM, 25 C inlet, 100 x 75 mm base, 1 mm fins and gaps. CFD digitised from report Fig 9. Hand-calc knee at 2/m = 18.3 mm.")
    fig.tight_layout(); save(fig, "height", mode)


def length(mode):
    l = pd.read_csv(D / "length_sweep.csv")
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.0))
    ax[0].plot(l.fin_length_mm, l.max_chip_temp_C, "o-", color=T["s"][1], mec=T["surface"], mew=2)
    ax[0].set_ylabel("Max chip temperature (C)"); ax[0].set_title("Temperature flattens past 50-75 mm")
    ax[1].plot(l.fin_length_mm, l.pressure_drop_Pa, "o-", color=T["s"][0], mec=T["surface"], mew=2)
    ax[1].set_ylabel("Pressure drop (Pa)"); ax[1].set_title("Pressure drop keeps climbing linearly")
    for a in ax:
        a.axvline(50, color=T["ink2"], lw=1, ls="--"); a.set_xlabel("Heat-sink length along the flow (mm)")
    ax[0].text(52, 61.5, "chosen: 50 mm", color=T["ink"], fontsize=9.5)
    ax[1].text(52, 13.5, "chosen: 50 mm", color=T["ink"], fontsize=9.5)
    note(ax[0], "1 LPM, 25 C, width 50 mm, height 22 mm. Data labels from report Fig 12.")
    fig.tight_layout(); save(fig, "length", mode)


def fin_choice(mode):
    fg = pd.DataFrame(json.loads((ROOT / "results" / "hand_calcs.json").read_text())["cold_plate"]["fin_geometry"])
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    markers = {0.5: "o", 0.7: "s", 1.0: "D"}
    for i, gap in enumerate((1.0, 2.0, 3.0)):
        d = fg[fg.fin_gap_mm == gap]
        for t, m in markers.items():
            dd = d[d.fin_thickness_mm == t]
            ax.plot(dd.dp_cfd, 25 + dd.theta_cfd, m, color=T["s"][i], mec=T["surface"], mew=1.5, ms=8,
                    label=f"{gap:g} mm gap" if t == 1.0 else None)
    ax.axhline(73, color=T["limit"], lw=1.5, ls="--")
    ax.text(4.0, 73.5, "73 C design limit", color=T["ink"], fontsize=9.5)
    ax.annotate("Chosen: 1 mm fin, 3 mm gap\n71.9 C at 0.73 Pa", xy=(0.731, 71.88), xytext=(1.6, 76.5),
                color=T["ink"], fontsize=9.5, arrowprops=dict(arrowstyle="->", color=T["ink2"]))
    ax.annotate("1 mm gap: 56.9 C\nbut 3.49 Pa (4.8x)", xy=(3.49, 56.89), xytext=(4.2, 62),
                color=T["ink"], fontsize=9.5, arrowprops=dict(arrowstyle="->", color=T["ink2"]))
    ax.set_xscale("log"); ax.set_xlabel("Pressure drop across the cold plate (Pa, log scale)")
    ax.set_ylabel("Max chip temperature at 25 C inlet (C)")
    ax.set_title("The 15 C I chose not to buy: 27 fin geometries x flow combinations")
    leg = ax.legend(loc="lower left", title="colour = fin gap\nmarker = thickness 0.5 / 0.7 / 1.0 mm", title_fontsize=8.5)
    leg.get_title().set_color(T["ink2"])
    note(ax, "Report sweep 1 at 25 C inlet; 0.5, 0.75 and 1 LPM per chip. Below the limit, lower pressure drop wins.")
    fig.tight_layout(); save(fig, "fin_choice", mode)


def manifold(mode):
    m = pd.read_csv(D / "manifold_architectures.csv")
    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    for _, r in m.iterrows():
        c = T["s"][0] if r.case == "a" else (T["s"][1] if r.case in ("g", "h") else T["muted"])
        ax.plot(r.pressure_drop_Pa, r.max_chip_temp_C, "o", color=c, ms=11 if r.case == "a" else 9, mec=T["surface"], mew=2)
        lab = f"({r.case}) {r.header_shape.replace(' + guide vanes', '')} {r.port_layout}" + (" + vanes" if r.case == "h" else "")
        ax.annotate(lab, (r.pressure_drop_Pa, r.max_chip_temp_C),
                    xytext=(7, -3), textcoords="offset points", fontsize=9.5,
                    color=T["ink"] if c != T["muted"] else T["ink2"], fontweight="bold" if r.case == "a" else None)
    ax.axhline(73, color=T["limit"], lw=1.5, ls="--")
    ax.text(15, 73.4, "73 C design limit", color=T["ink"], fontsize=9.5)
    ax.set_xlim(14, 58); ax.set_xlabel("Pressure drop through the cold plate (Pa)"); ax.set_ylabel("Max chip temperature (C)")
    ax.set_title("Eight inlet/outlet manifolds, same fins, same 0.856 LPM")
    note(ax, "Vanes (h) gave the most uniform flow and lowest dp, yet ran 4.7 K hotter than (a): flow over the chip matters, not uniformity.")
    fig.tight_layout(); save(fig, "manifold", mode)


def pipe(mode):
    r = json.loads((ROOT / "results" / "hand_calcs.json").read_text())["manifold"]
    p = pd.DataFrame(r["pipes"])
    x = np.arange(len(p)); w = 0.36
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    b1 = ax.bar(x - w / 2 - 0.01, p.jet_dynamic_pressure_Pa, w, color=T["s"][1], label="Jet dynamic pressure, 0.5 rho v^2 (hand calc)")
    b2 = ax.bar(x + w / 2 + 0.01, p.cfd_dp_Pa, w, color=T["s"][0], label="Cold-plate pressure drop (CFD)")
    ax.axhline(r["core_dp_Pa"], color=T["ink2"], lw=1.2, ls="--", label=f"Fin array alone (CFD sweep 2): {r['core_dp_Pa']:.1f} Pa")
    for bars in (b1, b2):
        for bb in bars:
            ax.text(bb.get_x() + bb.get_width() / 2, bb.get_height() * 1.08, f"{bb.get_height():.1f}", ha="center", fontsize=9, color=T["ink"])
    ax.set_yscale("log"); ax.set_ylim(0.5, 400)
    ax.set_xticks(x); ax.set_xticklabels([f"{d:.0f} mm pipe\nN = {n:.2f}" for d, n in zip(p.pipe_d_mm, p.N)])
    ax.set_ylabel("Pa (log scale)"); ax.set_title("Once the jet stops out-shouting the fins, the losses collapse")
    ax.legend(loc="upper right")
    note(ax, "N = fin-array dp / jet dynamic pressure. N << 1: the jet decides where the coolant goes. N ~ 1: the fins do.")
    fig.tight_layout(); save(fig, "pipe_diameter", mode)


def blade(mode):
    sur = bo.Surrogate(bo.load_sweep3("report"), "scattered")
    df = bo.sweep(sur)
    names = {"8P": "8 parallel", "4Px2S": "4 parallel x 2 series", "2Px4S": "2 parallel x 4 series", "8S": "8 series"}
    order = ["8P", "4Px2S", "2Px4S", "8S"]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    for i, c in enumerate(order):
        d = df[df.config == c]
        ax[0].plot(d.Qb_LPM, d.Tmax, "o-", color=T["s"][i], ms=5, lw=1.5, label=names[c])
        f = d[d.feasible]
        ax[1].plot(f.Qb_LPM, f.P_pump_W * 1e3, "o-", color=T["s"][i], ms=5, lw=1.5, label=names[c])
    ax[0].axhline(73, color=T["limit"], lw=1.5, ls="--"); ax[0].text(13.2, 73.5, "73 C limit", color=T["ink"], fontsize=9.5)
    ax[0].set_ylim(66, 92); ax[0].set_xlabel("Blade flow (LPM)"); ax[0].set_ylabel("Worst chip on the blade (C)")
    ax[0].set_title("Thermal: more chips in series = more flow per chip")
    best = bo.optimum(df)
    ax[1].plot(best.Qb_LPM, best.P_pump_W * 1e3, "o", ms=14, mfc="none", mec=T["ink"], mew=2)
    ax[1].annotate("selected: 4P x 2S, 9 LPM\n75.4 mW per blade", (best.Qb_LPM, best.P_pump_W * 1e3), xytext=(12.0, 76),
                   color=T["ink"], fontsize=9.5, arrowprops=dict(arrowstyle="->", color=T["ink2"]))
    ax[1].set_yscale("log"); ax[1].set_ylim(60, 2500); ax[1].set_xlabel("Blade flow (LPM)"); ax[1].set_ylabel("Pumping power per blade (mW, log)")
    ax[1].set_title("Hydraulic: only designs under 73 C are shown")
    ax[0].legend(loc="upper right", fontsize=9.5)
    note(ax[0], "8 x 350 W GPUs per blade, 29.4 C warm-water supply. CFD surrogate includes TIM and manifold (report sweep 3).")
    fig.tight_layout(); save(fig, "blade_topologies", mode)


def budgets(mode):
    fig, ax = plt.subplots(1, 2, figsize=(12, 3.6))
    pr = [("Quick-disconnects (2)", 213.4), ("Cold plates (2 in series)", 53.8), ("Tees and bends", 36.5), ("Pipe friction", 19.9)]
    th = [("Water warm-up in plate 1", 2.2), ("TIM pad (PG150A)", 11.2), ("Cold plate: spreading + convection", 30.0)]
    for a, data, tot, unit, title in ((ax[0], pr, 323.6, "Pa", "Pressure: 323.6 Pa per blade at 9 LPM"),
                                      (ax[1], th, 43.4, "K", "Temperature: 29.4 C water to a 72.8 C chip")):
        y = np.arange(len(data))[::-1]
        a.barh(y, [v for _, v in data], color=T["s"][0], height=0.6)
        for yy, (n, v) in zip(y, data):
            a.text(v + tot * 0.015, yy, f"{v:g} {unit} ({100 * v / tot:.0f} %)", va="center", fontsize=9.5, color=T["ink"])
        a.set_yticks(y); a.set_yticklabels([n for n, _ in data]); a.set_xlim(0, tot * 0.95)
        a.set_xlabel(unit); a.set_title(title); a.grid(axis="y", visible=False)
    ax[0].set_xlim(0, 290); ax[1].set_xlim(0, 44)
    note(ax[0], "Final design, 4P x 2S. The hardware between blade and rack costs four times the cold plates.")
    fig.tight_layout(); save(fig, "budgets", mode)


def superposition(mode):
    s2 = pd.read_csv(D / "sweep2_flow_inlet_temp.csv")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for i, q in enumerate((0.25, 1.0, 4.0, 10.0)):
        d = s2[s2.flow_per_chip_LPM == q]
        x, y = d.inlet_temp_K - 273.15, d.max_chip_temp_K - 273.15
        ax.plot(x, y, "o-", color=T["s"][i], mec=T["surface"], mew=1.5)
        dy = {4.0: 1.3, 10.0: -1.3}.get(q, 0)
        ax.text(x.iloc[-1] + 0.6, y.iloc[-1] + dy, f"{q:g} LPM  (+{(y - x).mean():.1f} K)", va="center", fontsize=9.5, color=T["ink"])
    ax.set_xlim(18, 56); ax.set_xlabel("Coolant inlet temperature (C)"); ax.set_ylabel("Max chip temperature (C)")
    ax.set_title("Every line has slope 1: inlet temperature only shifts the answer")
    note(ax, "Report sweep 2. With constant fluid properties T_max - T_in depends on flow alone, so one run per flow would have done.")
    fig.tight_layout(); save(fig, "superposition", mode)


def sensitivity(mode):
    s = pd.DataFrame(json.loads((ROOT / "results" / "hand_calcs.json").read_text())["sensitivity"]["blade"])
    base = s[s.parameter == "baseline"].P_mW.iloc[0]
    labels = {"qd": "Quick-disconnect curves", "minor": "Fitting loss coefficients", "heat_sink_dp": "Cold-plate dp (CFD)",
              "roughness": "Hose roughness", "pump x motor efficiency": "Pump x motor efficiency",
              "blade inlet temperature (C)": "Blade inlet temperature"}
    rows = []
    for p, d in s[s.parameter != "baseline"].groupby("parameter", sort=False):
        lo, hi = d.P_mW.min() - base, d.P_mW.max() - base
        txt = "+/-1 K" if "temperature" in p else "+/-50 %"
        rows.append((labels[p] + f" ({txt})", lo, hi))
    rows.sort(key=lambda r: r[2] - r[1])
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    for i, (n, lo, hi) in enumerate(rows):
        ax.barh(i, lo, color=T["neg"], height=0.6)
        ax.barh(i, hi, color=T["pos"], height=0.6)
        ax.text(hi + 2, i, f"{base + hi:.0f}", va="center", fontsize=9, color=T["ink"])
        ax.text(lo - 2, i, f"{base + lo:.0f}", va="center", ha="right", fontsize=9, color=T["ink"])
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows])
    ax.axvline(0, color=T["ink2"], lw=1); ax.set_xlim(-60, 95)
    ax.set_xlabel(f"Change in blade pumping power from {base:.1f} mW (mW)")
    ax.set_title("4P x 2S won in every case; the water temperature moves the bill most")
    ax.grid(axis="y", visible=False)
    note(ax, "Blue = lower end of the range, red = upper end. Labels show the resulting pumping power in mW.")
    fig.tight_layout(); save(fig, "sensitivity", mode)


def mesh(mode):
    m = pd.read_csv(D / "mesh_study_digitized.csv")
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(m.elements_million, m.max_chip_temp_C, "o-", color=T["s"][0], mec=T["surface"], mew=2)
    for _, r in m.iterrows():
        ax.text(r.elements_million + 0.03, r.max_chip_temp_C + 0.1, f"{r.max_chip_temp_C:.2f}", ha="left", fontsize=9, color=T["ink"])
    ax.axvline(1.35, color=T["ink2"], lw=1, ls="--"); ax.text(1.38, 76.6, "adopted: 1.35M", fontsize=9.5, color=T["ink"])
    ax.set_xlabel("Mesh elements (millions)"); ax.set_ylabel("Max chip temperature (C)"); ax.set_title("Mesh study on the final geometry")
    ax.set_ylim(75, 77.2)
    fig.tight_layout(); save(fig, "mesh", mode)


def tim(mode):
    t = pd.read_csv(D / "tim_survey.csv").sort_values("thermal_resistance_K_W_on_25x25mm")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    cols = [T["s"][0] if p.startswith("PG150A") else T["muted"] for p in t["product"]]
    ax.barh(t["product"], t.thermal_resistance_K_W_on_25x25mm * 350, color=cols, height=0.65)
    for i, (_, r) in enumerate(t.iterrows()):
        ax.text(r.thermal_resistance_K_W_on_25x25mm * 350 + 2, i, f"{r.thermal_resistance_K_W_on_25x25mm * 350:.0f} K", va="center", fontsize=8.5, color=T["ink"])
    ax.invert_yaxis(); ax.set_xlabel("Temperature drop across the pad at 350 W (K)")
    ax.set_title("14 commercial gap pads: only the thinnest, most conductive one fits")
    ax.grid(axis="y", visible=False)
    fig.tight_layout(); save(fig, "tim", mode)


def main() -> None:
    for mode in ("light", "dark"):
        style(mode)
        for f in (flow_map, height, length, fin_choice, manifold, pipe, blade, budgets, superposition, sensitivity, mesh, tim):
            f(mode)
    print(sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
