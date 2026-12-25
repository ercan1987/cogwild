"""Marlo, der Otter – Modell ohne Skelett. Aufruf: python3 tools/blender/marlo/build_marlo.py [--schnell] [--neutral] [--spiel]
--spiel baut die Spielhaltung (Arme frei, Kopf gerade, Rucksack mittig) als marlo_spiel.glb: Grundlage für das Skelett (tools/blender/helden).
Ergebnis: assets/models/marlo/marlo.glb (Fell, Haut, Augen, Zeug) + Texturen marlo_fell.png, marlo_fellkarte.png, marlo_auge.png."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector

import body
import cloth
import details
import face
import jaw
import kit
import lids
import limbs
import pack
import paint
import pose
from bakery import export, fur_textures, image, join, sculpt, tag

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OUT = os.path.join(ROOT, "assets/models/marlo")
PACK = (Vector((-0.275, 0.44, 1.12)), math.radians(30), math.radians(9))     # Rucksack: hängt wie gezeichnet an seiner rechten Seite, nach vorn gedreht, oben zum Körper geneigt
NAME = "marlo"
LOOK, TOE = (-0.19, -0.04), -0.15                    # Blick zum Betrachter (der Kopf ist nach links gedreht); die Augen stehen wie gezeichnet leicht zur Nase
if pose.GAME:                                         # Spielhaltung fürs Skelett (tools/blender/helden): Rucksack mittig auf dem Rücken, Blick geradeaus
    PACK, NAME, LOOK, TOE = (Vector(pack.GAME_AT), 0.0, 0.0), "marlo_spiel", (0.0, -0.04), -0.08       # geradeaus schielt er sonst sichtbar


def flat_points(p, front=-0.345, keep=0.6):
    p = np.array(p, float)
    p[:, 1] = np.where(p[:, 1] < front, front + (p[:, 1] - front) * keep, p[:, 1])
    return p


def flatter(objs):
    """Augen flacher machen: Was vor der Augenöffnung liegt (Kopfmaße, y < front), rückt auf keep zusammen. Von vorn sieht das Auge
    gleich aus, von der Seite steht es weniger hervor."""
    for o in objs:
        o.data.vertices.foreach_set("co", flat_points(kit.coords(o)[0]).ravel())
        o.data.update()
    return objs


def shape(o, move):
    """Formschlüssel für den geschlossenen Mund: move bekommt die Punkte in Kopfmaßen und gibt sie verschoben zurück."""
    p = kit.coords(o)[0]
    o.shape_key_add(name="Basis")
    o.shape_key_add(name=jaw.KEY).data.foreach_set("co", pose.turn(move(pose.unturn(p))).ravel())
    return o


def turned(objs):
    """Teile, die in Kopfmaßen gebaut sind, mit dem Kopf in die Haltung drehen."""
    for o in objs:
        o.data.vertices.foreach_set("co", pose.turn(kit.coords(o)[0]).ravel())
        o.data.update()
    return objs


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fell = sculpt("Marlo_Fell", body.fur_body(), 13000)
    skin = details.Skin(fell)
    centres = np.array([q.center[:] for q in fell.data.polygons])
    labels = limbs.parts(centres)
    labels[face.socket(pose.unturn(centres))] = 7
    tag(fell, labels)
    # Hände, Füße und Ohren tragen Fell: Sie kommen als eigene Stücke ins Fellnetz (Nummern für die getrennte Abwicklung)
    furry = [tag(sculpt("Pfote", limbs.paw(s), 1500), 4) for s in (-1, 1)]
    o = tag(sculpt("Fuss", limbs.foot(), 1300), 5)
    furry += [o, kit.mirrored(o)]
    o = tag(sculpt("Ohr", body.ear(), 600), 6)
    furry += turned([o, kit.mirrored(o)])
    kopf = [kit.color(sculpt("Nase", body.nose(), 700), nose_color, 0.40)]
    mund = turned([kit.color(sculpt("Zunge", body.tongue(), 400), lambda p, n: kit.flat(p, "#C4605C"), 0.6)] + face.mouth())
    hut = turned(cloth.hat())
    worn = hut + details.harness(skin)
    korb = pack.backpack()
    for o in korb:
        o.data.transform(Matrix.Translation(PACK[0]) @ Matrix.Rotation(PACK[2], 4, "Y") @ Matrix.Rotation(PACK[1], 4, "Z") @ Matrix.Translation(-Vector(pack.C)))
    zeug = worn[len(hut):] + korb
    press = np.vstack([kit.coords(o)[0] for o in worn] + [kit.coords(o)[0] for o in korb if o.name.startswith("Korb_Kern")])
    haut = turned(kopf + face.whiskers() + face.forelock() + flatter([face.rim(-1), face.rim(1)])) + face.dots(skin)
    fell = join("Marlo_Fell", [fell] + furry)
    fur_textures(fell, press, paint.body_maps, f"{OUT}/{NAME}")
    shape(fell, jaw.skin)
    image("marlo_auge", face.eye_image(), path=f"{OUT}/marlo_auge.png")
    augen = turned(flatter([details.eyeball(s, look=LOOK, toe=TOE) for s in (-1, 1)]))
    groups = [(fell, "marlo_fell"), (join("Marlo_Haut", haut), "marlo_zeug"), (join("Marlo_Augen", augen), "marlo_auge"), (join("Marlo_Zeug", zeug), "marlo_zeug"),
              (join("Marlo_Hut", hut), "marlo_zeug"), (shape(join("Marlo_Mund", mund), jaw.teeth_and_tongue), "marlo_zeug")]     # Hut und Zähne/Zunge als eigene Netze: Sie werfen
    # keinen Schatten (marlo_model.tscn), sonst lägen Gesicht und Zunge im Dunkeln
    if pose.GAME:                                     # Lider nur für die Spielfigur (blinzeln, zukneifen); die Bühnenfigur bleibt, wie sie freigegeben ist
        groups.append((lids.build(lambda p: pose.turn(flat_points(p))), "marlo_zeug"))
    export(f"{OUT}/{NAME}.glb", groups, apply=False)                      # Formschlüssel bleiben nur ohne „apply“ erhalten
    os.makedirs("/tmp/ot", exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"/tmp/ot/{NAME}.blend")


def nose_color(p, n):
    """Schokobraune Nase, oben etwas heller, Nasenlöcher dunkel."""
    d = np.linalg.norm((np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]) - np.array(body.NOSTRIL)) / np.array((0.024, 0.045, 0.019)), axis=1)
    return kit.mix("#140A07", "#3E2218", np.clip((d - 0.75) / 0.45, 0, 1)) * (0.88 + 0.30 * np.clip(n[:, 2:3], 0, 1))


main()
