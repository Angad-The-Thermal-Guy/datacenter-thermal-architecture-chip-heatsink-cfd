"""Blade assembly: eight Geometry-V1 cold plates plumbed as 4 parallel branches x 2 in series.

Tube diameters and lengths follow params/blade.yaml (report Table 7 and appendix code);
the board outline and GPU pitch are render-only assumptions. Exports a STEP assembly and
per-group STLs for the renders.

    python cad/build_blade.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
from build_heatsink import P, build_stage  # noqa: E402

B = yaml.safe_load((ROOT / "params" / "blade.yaml").read_text())


def tube(p0: tuple, p1: tuple, d: float) -> cq.Workplane:
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Workplane(cq.Plane(origin=p0, normal=v.normalized().toTuple())).circle(d / 2).extrude(v.Length)


def main() -> dict:
    f = P["final"]
    s6 = build_stage(P["stages"]["S6"], f)
    port_dy = f["base_l"] / 2 + f["header_len"] / 2                     # 35 mm from plate centre
    z_top = f["base_t"] + f["header_h"] + f["pipe_len"]                 # top of port stubs
    z_run = z_top + 12.0                                                # tube run height
    link = B["series_link_len"]
    y1 = (link + 2 * port_dy) / 2                                      # plate 1 centre (upstream)
    y_hdr = y1 + port_dy + B["branch_feed_len"]                        # supply header line
    xs = [-262.5, -87.5, 87.5, 262.5]
    d_b, d_h = B["branch_d"], B["header_d"]

    sinks, waters, dies, tims, tubes = [], [], [], [], []
    for x in xs:
        for y in (y1, -y1):
            sinks.append(s6["sink"].translate((x, y, 0)))
            waters.append(s6["fluid"].translate((x, y, 0)))
            dies.append(s6["die"].translate((x, y, 0)))
            tims.append(s6["tim"].translate((x, y, 0)))
        ports = [y1 + port_dy, y1 - port_dy, -y1 + port_dy, -y1 - port_dy]
        for yp in ports:
            tubes.append(tube((x, yp, z_top), (x, yp, z_run), d_b))
        tubes.append(tube((x, y_hdr, z_run), (x, ports[0], z_run), d_b))     # supply header -> plate 1
        tubes.append(tube((x, ports[1], z_run), (x, ports[2], z_run), d_b))  # plate 1 -> plate 2 (100 mm)
        tubes.append(tube((x, ports[3], z_run), (x, -y_hdr, z_run), d_b))    # plate 2 -> return header
    L = B["header_len"]
    tubes.append(tube((-L / 2, y_hdr, z_run), (L / 2, y_hdr, z_run), d_h))
    tubes.append(tube((-L / 2, -y_hdr, z_run), (L / 2, -y_hdr, z_run), d_h))
    qds = [tube((-L / 2 - 60, y_hdr, z_run), (-L / 2, y_hdr, z_run), 34.0),
           tube((L / 2, -y_hdr, z_run), (L / 2 + 60, -y_hdr, z_run), 34.0)]

    pkg = B["package_w"]
    board = cq.Workplane("XY").box(B["board_w"], B["board_l"], B["board_t"], centered=(True, True, False)).translate(
        (0, 0, -0.8 - 1.2 - B["board_t"]))
    packages = [cq.Workplane("XY").box(pkg, pkg, 1.2, centered=(True, True, False)).translate((x, y, -2.0))
                for x in xs for y in (y1, -y1)]

    def fuse(items):
        out = items[0]
        for it in items[1:]:
            out = out.union(it)
        return out

    groups = {"blade_sinks": fuse(sinks), "blade_water": fuse(waters), "blade_dies": fuse(dies + tims),
              "blade_tubes": fuse(tubes), "blade_qds": fuse(qds), "blade_board": board, "blade_packages": fuse(packages)}
    for name, wp in groups.items():
        cq.exporters.export(wp, str(ROOT / "cad" / "stl" / f"{name}.stl"), tolerance=0.2, angularTolerance=0.2)
    asm = cq.Assembly(name="blade_4Px2S")
    colours = {"blade_sinks": (0.85, 0.5, 0.3), "blade_water": (0.3, 0.6, 0.95), "blade_dies": (0.25, 0.25, 0.3),
               "blade_tubes": (0.2, 0.2, 0.22), "blade_qds": (0.7, 0.7, 0.72), "blade_board": (0.15, 0.45, 0.25),
               "blade_packages": (0.35, 0.35, 0.38)}
    for name, wp in groups.items():
        asm.add(wp, name=name, color=cq.Color(*colours[name]))
    asm.save(str(ROOT / "cad" / "step" / "blade_4Px2S.step"))
    print("blade exported; plate centres y = +/-%.1f mm, header line y = +/-%.1f mm" % (y1, y_hdr))
    return {"y1": y1, "y_hdr": y_hdr}


if __name__ == "__main__":
    main()
