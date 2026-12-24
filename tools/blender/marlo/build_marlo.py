"""Marlo, der Otter – Spielmodell ohne Skelett. Aufruf: python3 tools/blender/marlo/build_marlo.py [--schnell]
Ergebnis: assets/models/marlo/marlo.glb (Fell, Haut, Augen, Zeug) + Texturen marlo_fell.png, marlo_fellkarte.png, marlo_auge.png."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np

import body
import cloth
import details
import kit
import pack
import paint
from bakery import export, fur_textures, image, join, sculpt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OUT = os.path.join(ROOT, "assets/models/marlo")


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fell = sculpt("Marlo_Fell", body.fur_body(), 13000)
    skin = details.Skin(fell)
    dark = lambda p, n: kit.speckle(p, "#5B2F1E", 0.05) * (0.80 + 0.35 * np.clip(n[:, 2:3], 0, 1))
    haut = []
    for name, data, faces, fn, gloss, mir in (("Pfote", body.paws(), 1500, dark, 0.25, True), ("Fuss", body.foot(), 1200, dark, 0.25, True),
                                              ("Ohr", body.ear(), 600, ear_color, 0.12, True), ("Nase", body.nose(), 700, lambda p, n: kit.flat(p, "#47241C"), 0.72, False),
                                              ("Zunge", body.tongue(), 400, lambda p, n: kit.flat(p, "#D8655F"), 0.7, False)):
        o = kit.color(sculpt(name, data, faces), fn, gloss)
        haut += [o, kit.mirrored(o)] if mir else [o]
    worn = cloth.hat() + details.harness(skin)
    zeug = worn + pack.backpack()
    press = np.vstack([kit.coords(o)[0] for o in worn] + [kit.coords(o)[0] for o in zeug if o.name.startswith("Korb_Kern")])
    haut += details.mouth() + details.hairs(skin) + details.lid(-1) + details.lid(1)
    fur_textures(fell, press, paint.body_maps, f"{OUT}/marlo")
    image("marlo_auge", details.eye_image(), path=f"{OUT}/marlo_auge.png")
    groups = [(fell, "marlo_fell"), (join("Marlo_Haut", haut), "marlo_zeug"), (join("Marlo_Augen", [details.eyeball(-1), details.eyeball(1)]), "marlo_auge"),
              (join("Marlo_Zeug", zeug), "marlo_zeug")]
    export(f"{OUT}/marlo.glb", groups)
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/ot/marlo.blend")


def ear_color(p, n):
    inner = np.clip(1 - np.linalg.norm((np.abs(p) - np.array((0.500, 0.045, 1.985))) / np.array((0.052, 0.050, 0.062)), axis=1), 0, 1)
    return kit.mix("#9A4C24", "#4E2416", np.clip(inner * 5, 0, 1))


main()
