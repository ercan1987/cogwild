"""Odette, die Papageiendame – Spielmodell ohne Skelett. Aufruf: python3 tools/blender/odette/build_odette.py [--schnell]
Ergebnis: assets/models/odette/odette.glb (Fell, Haut, Augen, Zeug, Glas, Federn, Flügel stehend/schwebend) + Texturen."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../marlo")]
import bpy
import numpy as np

import details
import kit
import odette_body as body
import odette_dress as dress
import odette_feathers as feathers
import odette_paint as paint
from bakery import export, fur_textures, image, join, sculpt

OUT = os.path.abspath(os.path.join(HERE, "../../../assets/models/odette"))
# Gelenke (linke Seite; rechts gespiegelt): Schulter, Ellbogen, Handgelenk, Spitze
HIP = dict(joints=[(0.185, 0.05, 1.030), (0.395, 0.120, 0.880), (0.345, -0.020, 0.690), (0.265, -0.120, 0.610)], out=(0.75, 0.55, 0.10), up=(0, 0.05, 1), ang=(-62, -112), size=0.66)
SHOW = dict(joints=[(0.185, 0.05, 1.030), (0.400, 0.020, 0.930), (0.600, -0.090, 1.090), (0.720, -0.140, 1.260)], out=(1, -0.38, 0), up=(0, 0.05, 1), ang=(-98, 62), size=0.86)
FLY = dict(joints=[(0.185, 0.05, 1.030), (0.450, 0.090, 1.150), (0.740, 0.050, 1.290), (0.930, 0.000, 1.430)], out=(1, -0.10, 0), up=(0, 0.10, 1), ang=(-104, 52), size=1.0)


def skin_parts():
    horn = lambda p, n: kit.mix("#E9CC98", "#7A5C4A", np.clip((1.405 - p[:, 2]) / 0.075, 0, 1) ** 1.4) * (0.90 + 0.14 * np.clip(n[:, 2:3], -1, 1))
    low = lambda p, n: kit.mix("#5A2A2C", "#EBD0A8", 1 - np.clip(n[:, 2] * 3 - 0.4, 0, 1) * np.clip((0.072 - np.linalg.norm(p[:, :2] - np.array((0, -0.186)), axis=1)) / 0.012, 0, 1))
    leg = lambda p, n: kit.mix("#3B2E2C", "#6A5650", np.clip(n[:, 2] * 0.4 + 0.5, 0, 1)) * (1 - 0.30 * (np.sin(p[:, 2:3] * 260 + np.abs(p[:, 1:2]) * 200) > 0.72))
    out = []
    for name, data, faces, fn, gloss, mir in (("Oberschnabel", body.beak_upper(), 1700, horn, 0.55, False), ("Unterschnabel", body.beak_lower(), 700, low, 0.45, False),
                                              ("Zunge", body.tongue(), 260, lambda p, n: kit.flat(p, "#D8656A"), 0.65, False), ("Fuss", body.foot(), 1500, leg, 0.35, True)):
        o = kit.color(sculpt(name, data, faces), fn, gloss)
        out += [o, kit.mirrored(o)] if mir else [o]
    for s in (-1, 1):
        for x, y in ((0.055, -0.120), (0.142, -0.165), (0.222, -0.110), (0.124, 0.115)):     # Krallen
            d = np.array((x - 0.130, y - 0.006, 0))
            d /= np.linalg.norm(d)
            q = [np.array((x, y, 0.024)) + d * (0.052 * t - 0.006) + np.array((0, 0, 0.012 * np.sin(t * 2.4) - 0.022 * t * t)) for t in np.linspace(0, 1, 8)]
            out.append(kit.color(kit.tube("Kralle", [(s * a, b, c) for a, b, c in q], [0.0125 * (1 - t) ** 0.7 + 0.001 for t in np.linspace(0, 1, 8)], sides=8), lambda p, n: kit.flat(p, "#1D1514"), 0.7))
        out += dress.lids(s)
    return out


def wings(name, right, left, mat):
    pl, arms = feathers.Plumage(5), []
    for s, spec in ((-1, right), (1, left)):
        line, rad = feathers.wing(pl, s, **spec)
        arms.append(kit.color(kit.tube("Arm", line, rad, sides=12), lambda p, n: kit.speckle(p, "#4C2558", 0.1)))
    return pl.build(name, mat), join(name + "_Arm", arms)


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fell = sculpt("Odette_Fell", body.fur_body(), 9000)
    skin = details.Skin(fell)
    haut = skin_parts()
    wrap = kit.color(sculpt("Tuch", dress.scarf_wrap(), 4200), dress.silk, 0.32)
    zeug = [wrap] + dress.tails() + dress.brooch((-0.185, -0.232, 1.075), (-0.50, -0.80, 0.30), 0.44) + dress.brooch((0.100, -0.300, 0.990), (0.30, -0.95, 0.12), 0.34)
    parts, glass = dress.monocle()
    press = kit.coords(wrap)[0]
    zeug += parts
    mat = kit.material("odette_federn", "#ffffff")
    pl = feathers.Plumage(3)
    press = np.vstack([press, feathers.coat(pl, skin)])
    feathers.tail(pl)
    feathers.crest(pl)
    federn = pl.build("Odette_Federn", mat)
    stand, stand_arm = wings("Odette_Steht", HIP, SHOW, mat)
    fly, fly_arm = wings("Odette_Fliegt", FLY, FLY, mat)
    fur_textures(fell, press, paint.body_maps, f"{OUT}/odette")
    image("auge", details.eye_image(dark="#A34E0C", light="#FFB233"), path=f"{OUT}/odette_auge.png")
    augen = join("Odette_Augen", [details.eyeball(s, body.EYE, body.EYE_R, (0.04, -0.02)) for s in (-1, 1)])
    export(f"{OUT}/odette.glb", [(fell, "odette_fell"), (join("Odette_Haut", haut), "odette_zeug"), (augen, "odette_auge"), (join("Odette_Zeug", zeug), "odette_zeug"),
                                 (glass, "odette_glas"), (federn, None), (stand, None), (stand_arm, "odette_zeug"), (fly, None), (fly_arm, "odette_zeug")])
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/od/odette.blend")


main()
