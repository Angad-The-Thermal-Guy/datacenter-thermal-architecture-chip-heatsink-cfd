"""Renders and GIFs from the verified STL geometry (cad/stl). White background, feature edges.

    python cad/render.py
"""
from __future__ import annotations

from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import pyvista as pv
import yaml
from PIL import Image

pv.OFF_SCREEN = True
ROOT = Path(__file__).resolve().parents[1]
STL = ROOT / "cad" / "stl"
OUT = ROOT / "figures" / "renders"
P = yaml.safe_load((ROOT / "params" / "heatsink.yaml").read_text())

COPPER, WATER, DIE, TIM = "#c97b45", "#4aa3df", "#3a3a44", "#9a9a9a"
INK = "#191919"


def load(stage: str, part: str) -> pv.PolyData:
    return pv.read(STL / f"{stage}_{part}.stl")


def add_part(pl, mesh, color, opacity=1.0, edges=True):
    pl.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=False, specular=0.25, specular_power=15,
                ambient=0.35, diffuse=0.75)
    if edges:
        pl.add_mesh(mesh.extract_feature_edges(35), color="#2b2b2b", line_width=1, opacity=0.6 if opacity < 1 else 0.9)


def plate(pl, stage="S6", water_opacity=0.28, dz=(0, 0, 0, 0)):
    add_part(pl, load(stage, "die").translate((0, 0, dz[0]), inplace=False), DIE)
    add_part(pl, load(stage, "tim").translate((0, 0, dz[1]), inplace=False), TIM)
    add_part(pl, load(stage, "sink").translate((0, 0, dz[2]), inplace=False), COPPER)
    add_part(pl, load(stage, "fluid").translate((0, 0, dz[3]), inplace=False), WATER, opacity=water_opacity)


def iso_camera(pl, dist=230, elev=28, azim=-35, focus=(0, 0, 18)):
    a, e = np.radians(azim), np.radians(elev)
    pos = (focus[0] + dist * np.cos(e) * np.sin(a), focus[1] - dist * np.cos(e) * np.cos(a), focus[2] + dist * np.sin(e))
    pl.camera_position = [pos, focus, (0, 0, 1)]


def new(size=(1400, 1000)):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("white")
    pl.enable_anti_aliasing("ssaa")
    return pl


def hero():
    pl = new()
    plate(pl)
    iso_camera(pl, dist=250)
    pl.add_text("Geometry V1: copper skived-fin cold plate, isosceles top-centre manifold, 20 mm ports",
                position="lower_left", font_size=11, color=INK)
    pl.screenshot(OUT / "hero_cold_plate.png")
    pl.close()


def cutaway():
    pl = new()
    for part, col, op in (("die", DIE, 1), ("tim", TIM, 1), ("sink", COPPER, 1), ("fluid", WATER, 0.9)):
        m = load("S6", part).clip_closed_surface(normal=(0, 1, 0), origin=(0, 0.01, 0))
        add_part(pl, m, col, opacity=op)
    iso_camera(pl, dist=150, elev=14, azim=-18, focus=(0, 10, 12))
    pl.add_text("Cut at mid-length, looking upstream: 11 copper fins (1 mm) and 3 mm water channels on a 3 mm base;\n"
                "below it the 0.3 mm TIM and the 25 mm silicon die", position="lower_left", font_size=10, color=INK)
    pl.screenshot(OUT / "cutaway.png")
    pl.close()


def exploded(t: float) -> pv.Plotter:
    pl = new((1100, 900))
    plate(pl, water_opacity=0.35, dz=(-40 * t, -22 * t, 0, 30 * t))
    iso_camera(pl, dist=340, elev=20, azim=-35, focus=(0, 0, 12))
    return pl


def exploded_still():
    pl = exploded(1.0)
    labels = [((0, 0, -40.8), "GPU die, 25 x 25 x 0.5 mm, 350 W"), ((0, 0, -22.3), "TIM pad PG150A, 0.3 mm, 15 W/mK"),
              ((25, -20, 14), "Copper cold plate, 50 x 50 mm, 11 fins"), ((25, -45, 60), "Water domain + 20 mm ports")]
    pl.add_point_labels([p for p, _ in labels], [t for _, t in labels], font_size=16, point_size=1, shape_opacity=0.85,
                        text_color=INK, shape_color="white", always_visible=True)
    pl.screenshot(OUT / "exploded.png")
    pl.close()


def turntable_gif(n=36):
    frames = []
    pl = new((900, 700))
    plate(pl)
    pl.show(auto_close=False)
    for i in range(n):
        iso_camera(pl, dist=250, elev=26, azim=-35 + 360 * i / n)
        pl.render()
        frames.append(pl.screenshot(return_img=True))
    pl.close()
    write_gif(frames, OUT / "turntable.gif", 0.08)


def exploded_gif(n=24):
    frames = []
    ts = list(np.linspace(0, 1, n)) + [1.0] * 8 + list(np.linspace(1, 0, n)) + [0.0] * 8
    for t in ts:
        pl = exploded(t)
        frames.append(pl.screenshot(return_img=True, window_size=(800, 650)))
        pl.close()
    write_gif(frames, OUT / "exploded.gif", 0.06)


def stage_image(stage: str, size=(700, 560)) -> np.ndarray:
    s = P["stages"][stage]
    pl = new(size)
    plate(pl, stage=stage, water_opacity=0.25)
    iso_camera(pl, dist=330, elev=30, azim=-35, focus=(0, 0, 12))   # same scale for every stage
    pl.add_text(f"{stage}  {s['label']}", position="upper_left", font_size=14, color=INK)
    img = pl.screenshot(return_img=True)
    pl.close()
    return img


def evolution():
    imgs = [stage_image(s) for s in P["stages"]]
    for s, im in zip(P["stages"], imgs):
        Image.fromarray(im).save(OUT / f"stage_{s}.png")
    small = [Image.fromarray(i).resize((350, 280)) for i in imgs]
    strip = Image.new("RGB", (350 * len(small), 280), "white")
    for k, im in enumerate(small):
        strip.paste(im, (350 * k, 0))
    strip.save(OUT / "evolution_strip.png")
    frames = []
    for im in imgs:
        frames += [im] * 12
    write_gif(frames, OUT / "evolution.gif", 0.1)


def blade():
    pl = new((1600, 1000))
    parts = [("blade_board", "#2f6b3c", 1.0), ("blade_packages", "#55555c", 1.0), ("blade_dies", DIE, 1.0),
             ("blade_sinks", COPPER, 1.0), ("blade_water", WATER, 0.35), ("blade_tubes", "#6b7480", 1.0), ("blade_qds", "#b9bcc2", 1.0)]
    for name, col, op in parts:
        add_part(pl, pv.read(STL / f"{name}.stl"), col, opacity=op, edges=name not in ("blade_tubes", "blade_water"))
    iso_camera(pl, dist=1250, elev=52, azim=-20, focus=(0, -10, 20))
    pl.add_point_labels([(-380, 170, 90), (300, -170, 95)], ["cold supply in (QD)", "warm return out (QD)"], font_size=17,
                        point_size=1, shape_opacity=0.85, text_color=INK, shape_color="white", always_visible=True)
    pl.add_text("One blade: 8 x 350 W GPUs, 4 parallel branches x 2 cold plates in series, 9 LPM, 29.4 C warm-water supply",
                position="lower_left", font_size=11, color=INK)
    pl.screenshot(OUT / "blade_4Px2S.png")
    pl.close()


def write_gif(frames, path, duration):
    pal = [Image.fromarray(f).convert("RGB").quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=int(duration * 1000), loop=0, optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    hero()
    cutaway()
    exploded_still()
    blade()
    evolution()
    turntable_gif()
    exploded_gif()
    print(sorted(p.name for p in OUT.iterdir()))
