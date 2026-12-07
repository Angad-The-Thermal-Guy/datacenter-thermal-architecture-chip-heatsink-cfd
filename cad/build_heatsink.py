"""Parametric rebuild of the cold plate and its fluid domain, stage by stage.

Reads params/heatsink.yaml, builds every evolution stage S0..S6 with CadQuery,
exports STEP + STL, and checks each body's volume against a closed-form
analytical volume. Writes cad/verification.json.

    python cad/build_heatsink.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cadquery as cq
import yaml
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

ROOT = Path(__file__).resolve().parents[1]
P = yaml.safe_load((ROOT / "params" / "heatsink.yaml").read_text())
STEP = ROOT / "cad" / "step"
STL = ROOT / "cad" / "stl"


def tight_volume(shape: cq.Shape) -> float:
    """Volume with a tight integration tolerance (OCC's default is loose on curved patches)."""
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props, 1e-7)
    return props.Mass()


def fin_layout(w: float, t: float, gap: float) -> tuple[int, float, list[float]]:
    """Number of fins, outer clearance and fin centre x-positions (array centred on x=0)."""
    n = math.floor((w - gap) / (t + gap))
    c = (w - n * t - (n - 1) * gap) / 2.0
    xs = [-w / 2 + c + t / 2 + i * (t + gap) for i in range(n)]
    return n, c, xs


def header_profile(w: float, end_w: float, hl: float, y0: float, sign: int) -> list[tuple[float, float]]:
    """Isosceles-trapezoid header footprint starting at the fin block edge y0, growing in +/- y."""
    return [(-w / 2, y0), (w / 2, y0), (end_w / 2, y0 + sign * hl), (-end_w / 2, y0 + sign * hl)]


def build_stage(s: dict, f: dict) -> dict[str, cq.Workplane]:
    w, l = s["base_w"], s["base_l"]
    tb = f["base_t"]
    h, t, gap = s["fin_h"], s["fin_t"], s["fin_gap"]
    hl = s["header_len"]
    n, _, xs = fin_layout(w, t, gap)

    base = cq.Workplane("XY").box(w, l, tb, centered=(True, True, False))
    fins = None
    for x in xs:
        fin = cq.Workplane("XY").box(t, l, h, centered=(True, True, False)).translate((x, 0, tb))
        fins = fin if fins is None else fins.union(fin)
    sink = base.union(fins)

    # Fluid domain: fin block + two headers (+ pipes for the manifold stages), minus the fins.
    block = cq.Workplane("XY").box(w, l, h, centered=(True, True, False)).translate((0, 0, tb))
    if s["header"] == "faces":
        hdr_in = cq.Workplane("XY").box(w, hl, h, centered=(True, False, False)).translate((0, l / 2, tb))
        hdr_out = cq.Workplane("XY").box(w, hl, h, centered=(True, False, False)).translate((0, -l / 2 - hl, tb))
        fluid = block.union(hdr_in).union(hdr_out)
    else:
        end_w = f["header_end_w"]
        hdr_in = cq.Workplane("XY").workplane(offset=tb).polyline(header_profile(w, end_w, hl, l / 2, +1)).close().extrude(h)
        hdr_out = cq.Workplane("XY").workplane(offset=tb).polyline(header_profile(w, end_w, hl, -l / 2, -1)).close().extrude(h)
        d = s["pipe_d"]
        pl = f["pipe_len"]
        yc = l / 2 + hl / 2
        p_in = cq.Workplane("XY").workplane(offset=tb + h).center(0, yc).circle(d / 2).extrude(pl)
        p_out = cq.Workplane("XY").workplane(offset=tb + h).center(0, -yc).circle(d / 2).extrude(pl)
        fluid = block.union(hdr_in).union(hdr_out).union(p_in).union(p_out)
    fluid = fluid.cut(fins)

    chip = P["chip"]
    tim_t = P["tim"]["t"]
    tim = cq.Workplane("XY").box(chip["die_w"], chip["die_l"], tim_t, centered=(True, True, False)).translate((0, 0, -tim_t))
    die = cq.Workplane("XY").box(chip["die_w"], chip["die_l"], chip["die_t"], centered=(True, True, False)).translate(
        (0, 0, -tim_t - chip["die_t"]))
    return {"sink": sink, "fluid": fluid, "tim": tim, "die": die, "n_fins": n}


def analytic(s: dict, f: dict) -> dict[str, float]:
    w, l, h, t, gap, hl = s["base_w"], s["base_l"], s["fin_h"], s["fin_t"], s["fin_gap"], s["header_len"]
    n, _, _ = fin_layout(w, t, gap)
    v_sink = w * l * f["base_t"] + n * t * l * h
    v_core = (w * l - n * t * l) * h
    if s["header"] == "faces":
        v_hdr = 2 * w * hl * h
        v_pipe = 0.0
    else:
        v_hdr = 2 * 0.5 * (w + f["header_end_w"]) * hl * h
        v_pipe = 2 * math.pi * (s["pipe_d"] / 2) ** 2 * f["pipe_len"]
    c = P["chip"]
    return {
        "sink": v_sink,
        "fluid": v_core + v_hdr + v_pipe,
        "tim": c["die_w"] * c["die_l"] * P["tim"]["t"],
        "die": c["die_w"] * c["die_l"] * c["die_t"],
    }


def main() -> None:
    STEP.mkdir(parents=True, exist_ok=True)
    STL.mkdir(parents=True, exist_ok=True)
    f = P["final"]
    report = {"tolerance_rel": 1e-6, "units": "mm^3", "stages": {}}
    worst = 0.0
    for name, s in P["stages"].items():
        bodies = build_stage(s, f)
        ref = analytic(s, f)
        entry = {"label": s["label"], "n_fins": bodies["n_fins"], "bodies": {}}
        for key in ("sink", "fluid", "tim", "die"):
            shape = bodies[key].val()
            v = tight_volume(shape)
            rel = abs(v - ref[key]) / ref[key]
            worst = max(worst, rel)
            entry["bodies"][key] = {"cad": round(v, 6), "analytic": round(ref[key], 6), "rel_error": float(f"{rel:.3e}")}
            cq.exporters.export(bodies[key], str(STL / f"{name}_{key}.stl"), tolerance=0.02, angularTolerance=0.1)
        asm = cq.Assembly(name=f"{name}_cold_plate")
        asm.add(bodies["die"], name="die", color=cq.Color(0.25, 0.25, 0.3))
        asm.add(bodies["tim"], name="tim", color=cq.Color(0.55, 0.55, 0.55))
        asm.add(bodies["sink"], name="sink", color=cq.Color(0.85, 0.5, 0.3))
        asm.add(bodies["fluid"], name="fluid", color=cq.Color(0.3, 0.6, 0.95, 0.35))
        asm.save(str(STEP / f"{name}_cold_plate.step"))
        report["stages"][name] = entry
        print(f"{name:3s} {s['label']:34s} fins={bodies['n_fins']:2d}  worst rel err so far {worst:.2e}")
    report["worst_rel_error"] = float(f"{worst:.3e}")
    report["passed"] = worst < report["tolerance_rel"]
    (ROOT / "cad" / "verification.json").write_text(json.dumps(report, indent=2))
    print("PASSED" if report["passed"] else "FAILED", f"worst relative error {worst:.2e}")


if __name__ == "__main__":
    main()
