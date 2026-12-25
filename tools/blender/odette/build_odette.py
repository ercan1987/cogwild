"""Odette, die Papageiendame – Spielmodell ohne Skelett. Aufruf: python3 tools/blender/odette/build_odette.py [--schnell] [--neutral]
Ergebnis: assets/models/odette/odette.glb + Texturen. --neutral lässt Kopfneigung und Hüftschwung weg (fürs spätere Skelett)."""
import math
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
import odette_glasses as glasses
import odette_jaw as jaw
import odette_lids as lids
import odette_mouth as mouth
import odette_paint as paint
from bakery import export, fur_textures, image, join, sculpt

OUT = os.path.abspath(os.path.join(HERE, "../../../assets/models/odette"))
# Gelenke (linke Seite; rechts gespiegelt): Schulter, Ellbogen, Handgelenk, Spitze
HIP = [(0.175, 0.045, 1.055), (0.320, 0.080, 0.965), (0.415, 0.090, 0.835), (0.345, 0.005, 0.715), (0.245, -0.080, 0.655), (0.205, -0.120, 0.630)]
SHOW = dict(joints=[(0.170, 0.05, 1.050), (0.380, 0.020, 0.980), (0.570, -0.090, 1.120), (0.690, -0.140, 1.290)], out=(1, -0.38, 0), up=(0, 0.05, 1), ang=(-100, 58), size=0.92)
FLY = dict(joints=[(0.170, 0.05, 1.050), (0.440, 0.090, 1.160), (0.740, 0.050, 1.300), (0.930, 0.000, 1.430)], out=(1, -0.10, 0), up=(0, 0.10, 1), ang=(-104, 48), size=1.0)


def skin_parts():
    leg = lambda p, n: kit.mix("#261D1A", "#4E3E35", np.clip(n[:, 2] * 0.4 + 0.5, 0, 1)) * (1 - 0.28 * (np.sin(p[:, 2:3] * 240 + np.abs(p[:, 1:2]) * 190) > 0.70))
    o = kit.color(sculpt("Fuss", body.foot(), 1700), leg, 0.30)
    out = [o, kit.mirrored(o)]
    for s in (-1, 1):
        for x, y in body.TOES:                                    # Krallen
            d = np.array((x - 0.165, y - 0.004, 0))
            d /= np.linalg.norm(d)
            q = [np.array((x, y, 0.026)) + d * (0.058 * t - 0.006) + np.array((0, 0, 0.014 * math.sin(t * 2.4) - 0.024 * t * t)) for t in np.linspace(0, 1, 8)]
            out.append(kit.color(kit.tube("Kralle", [(s * a, b, c) for a, b, c in q], [0.0135 * (1 - t) ** 0.7 + 0.001 for t in np.linspace(0, 1, 8)], sides=8), lambda p, n: kit.flat(p, "#1D1514"), 0.6))
        out += dress.lashes(s)
    return out


def wings(name, build, mat):
    pl, arms = feathers.Plumage(5), []
    for s in (-1, 1):
        line, rad = build(pl, s)
        arms.append(kit.color(kit.tube("Arm", line, rad, sides=14), lambda p, n: kit.speckle(p, "#2A2436", 0.1)))
    return pl.build(name, mat), join(name + "_Arm", arms)


def attitude(objs, pose, shapes):
    """Aufstellen: Kopf leicht geneigt und zur Seite gewandt, sanfter Hüftschwung (nur mit pose); danach kommt der Kopf,
    der in den Maßen des Gesichtsausschnitts gebaut ist, auf seine Größe zum Körper (body.settle). shapes: Lagen für
    Formschlüssel (Objekt -> Punkte), sie werden genauso aufgestellt wie das Netz, zu dem sie gehören."""
    (roll, yaw, pitch), c = body.POSE, np.array(body.PIVOT)
    rx = np.array([[math.cos(roll), 0, math.sin(roll)], [0, 1, 0], [-math.sin(roll), 0, math.cos(roll)]])
    rz = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
    rp = np.array([[1, 0, 0], [0, math.cos(pitch), -math.sin(pitch)], [0, math.sin(pitch), math.cos(pitch)]])
    turned = rx @ rz @ rp
    def stand(q, rest):
        if pose:
            h = np.clip((rest[:, 2] - 1.17) / 0.17, 0, 1)
            q = q + ((q - c) @ turned.T + c - q) * (h * h * (3 - 2 * h))[:, None]
        q = body.settle(q)
        if pose:
            q[:, 0] += 0.018 * np.sin(np.clip((q[:, 2] - 0.25) / 0.80, 0, 1) * math.pi)
        return q
    for o in objs:
        rest = kit.coords(o)[0]
        if o in shapes:                                           # eine Lage oder (Lider) mehrere Stufen
            shapes[o] = [stand(q, rest) for q in shapes[o]] if isinstance(shapes[o], list) else stand(shapes[o], rest)
        o.data.vertices.foreach_set("co", stand(rest, rest).ravel())
        o.data.update()


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fell = sculpt("Odette_Fell", body.fur_body(), 20000)
    lips = jaw.slit(fell)
    skin = details.Skin(fell)
    mund, share = mouth.cavity(lips, skin)
    haut = skin_parts()
    wrap = kit.color(sculpt("Tuch", dress.scarf_wrap(), 5200), dress.silk, 0.25)
    zeug = [wrap] + dress.tails() + dress.brooch((-0.165, -0.190, 1.098), (-0.55, -0.80, 0.30), 0.40) + dress.brooch((0.086, -0.256, 1.052), (0.22, -0.97, 0.16), 0.38)
    cloth = kit.coords(wrap)[0].copy()
    for o in zeug:                                                # Tuch und Broschen sind in Körpermaßen entworfen: dorthin legen, wo sie gebaut sein müssen
        o.data.vertices.foreach_set("co", body.unsettle(kit.coords(o)[0]).ravel())
    for s in (-1, 1):
        zeug += glasses.eyeglass(s, skin)
    mat = kit.material("odette_federn", "#ffffff")
    pl = feathers.Plumage(3)
    press = np.vstack([kit.coords(wrap)[0], feathers.coat(pl, skin)])
    feathers.tail(pl)
    feathers.crest(pl)
    federn = pl.build("Odette_Federn", mat)
    stand = wings("Odette_Steht", lambda p, s: feathers.sleeve(p, s, HIP), mat)
    show = wings("Odette_Zeigt", lambda p, s: feathers.cape(p, s, skin, cloth) if s < 0 else feathers.wing(p, s, **SHOW), mat)
    fly = wings("Odette_Fliegt", lambda p, s: feathers.wing(p, s, **FLY), mat)
    fur_textures(fell, press, paint.body_maps, f"{OUT}/odette", 0.80)
    image("auge", dress.eye_image(), path=f"{OUT}/odette_auge.png")
    augen = join("Odette_Augen", [details.eyeball(s, body.EYE, body.EYE_R, (dress.LOOK, 0.0), dress.TOE) for s in (-1, 1)])
    haut, zeug = join("Odette_Haut", haut), join("Odette_Zeug", zeug)
    shapes = jaw.opened(fell, mund, lips, share)
    lider, shapes[lider] = lids.build()
    attitude([fell, mund, haut, augen, zeug, federn, lider], "--neutral" not in sys.argv, shapes)
    lids.keys(lider, shapes.pop(lider))
    jaw.keys(shapes)
    export(f"{OUT}/odette.glb", [(fell, "odette_fell"), (mund, "odette_zeug"), (haut, "odette_zeug"), (augen, "odette_auge"), (zeug, "odette_zeug"), (lider, "odette_zeug"), (federn, None)]
           + [(o, m) for pair in (stand, show, fly) for o, m in zip(pair, (None, "odette_zeug"))], apply=False)
    os.makedirs("/tmp/od", exist_ok=True)                         # Arbeitsstand zum Nachmessen
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/od/odette.blend")


main()
