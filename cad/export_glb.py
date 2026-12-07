"""Export GLB models for the GitHub Pages viewer (site/). CAD is z-up in mm; glTF is y-up in metres.

    python cad/export_glb.py
"""
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
STL = ROOT / "cad" / "stl"
SITE = ROOT / "site"

Z_UP_TO_Y_UP = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], dtype=float)
MM_TO_M = np.diag([1e-3, 1e-3, 1e-3, 1.0])


def material(rgba, metal=0.0, rough=0.6):
    return trimesh.visual.material.PBRMaterial(baseColorFactor=rgba, metallicFactor=metal, roughnessFactor=rough,
                                               alphaMode="BLEND" if rgba[3] < 255 else "OPAQUE")


def export(parts, name):
    scene = trimesh.Scene()
    for stl, rgba, metal in parts:
        m = trimesh.load(STL / stl)
        m.apply_transform(MM_TO_M)
        m.apply_transform(Z_UP_TO_Y_UP)
        m.visual = trimesh.visual.TextureVisuals(material=material(rgba, metal))
        scene.add_geometry(m, node_name=stl[:-4])
    scene.export(SITE / name)
    print(name, (SITE / name).stat().st_size // 1024, "kB")


if __name__ == "__main__":
    SITE.mkdir(exist_ok=True)
    export([("S6_die.stl", [58, 58, 68, 255], 0.2), ("S6_tim.stl", [154, 154, 154, 255], 0.0),
            ("S6_sink.stl", [201, 123, 69, 255], 0.85), ("S6_fluid.stl", [74, 163, 223, 90], 0.0)], "cold_plate.glb")
    export([("blade_board.stl", [47, 107, 60, 255], 0.0), ("blade_packages.stl", [85, 85, 92, 255], 0.1),
            ("blade_sinks.stl", [201, 123, 69, 255], 0.85), ("blade_water.stl", [74, 163, 223, 90], 0.0),
            ("blade_tubes.stl", [107, 116, 128, 255], 0.2), ("blade_qds.stl", [185, 188, 194, 255], 0.9)], "blade.glb")
