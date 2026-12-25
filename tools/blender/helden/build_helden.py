"""Marlo mit Odette im Rucksack als Spielfigur mit Skelett und Animationen.
Aufruf: python3 tools/blender/helden/build_helden.py   (vorher: build_marlo.py --spiel und build_odette.py)
Lädt assets/models/marlo/marlo_spiel.glb und assets/models/odette/odette.glb, setzt Odette verkleinert in den Rucksack (Oberkörper, Kopf,
Flügel in Flughaltung; alles darunter entfällt), baut das Skelett (rig.py), rechnet die Gewichte (skin.py) und schreibt assets/models/helden/helden.glb
mit den Animationen aus anims.py, dazu helden_leicht.glb (light.py: ausgedünnt für Browser und Handy). Am Ende blickt die Figur nach +y
(im Spiel -Z), rechts ist +x: wie beim alten Modell rusty_pip.glb."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv.append("--spiel")                            # Marlos Maße in Spielhaltung (pose.GAME)
sys.path[:0] = [HERE, os.path.join(HERE, "../marlo")]
import bpy  # zuerst: bmesh und mathutils kommen mit bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import anims
import light
import rig
import skin

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "assets/models/helden")
OD_PARTS = ("Odette_Fell", "Odette_Federn", "Odette_Fliegt", "Odette_Fliegt_Arm", "Odette_Haut", "Odette_Mund", "Odette_Augen", "Odette_Lider", "Odette_Zeug")
FLIP = Matrix.Rotation(np.pi, 4, "Z")


def coords(o):
    a = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def load(path, keep):
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, path))
    for o in list(bpy.context.selected_objects):
        if o.type != "MESH" or not keep(o.name):
            bpy.data.objects.remove(o, do_unlink=True)


def trim(o, height):
    """Alles unterhalb von height wegnehmen (steckt im Rucksack)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < height], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()


def bind(o, weights):
    """Gewichte als Punktgruppen eintragen (höchstens vier je Punkt, zusammen 1)."""
    names = [n for n in weights if weights[n].max() > 0.01]
    w = np.column_stack([weights[n] for n in names])
    w[w < np.sort(w, 1)[:, -min(4, len(names))][:, None]] = 0
    w /= w.sum(1, keepdims=True)
    for j, n in enumerate(names):
        g = o.vertex_groups.new(name=n)
        for i in np.flatnonzero(w[:, j] > 0.004):
            g.add([int(i)], float(w[i, j]), "REPLACE")


def armature(bones):
    data = bpy.data.armatures.new("HeldenRig")
    arm = bpy.data.objects.new("HeldenRig", data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (head, tail, parent) in bones.items():
        b = data.edit_bones.new(name)
        b.head, b.tail = FLIP @ Vector(head), FLIP @ Vector(tail)
        if parent:
            b.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    load("assets/models/marlo/marlo_spiel.glb", lambda n: n.startswith("Marlo_"))
    load("assets/models/odette/odette.glb", lambda n: n in OD_PARTS)
    arm = armature(rig.bones())
    place = Matrix.Translation(rig.OD_AT) @ Matrix.Rotation(-rig.OD_LEAN, 4, "X") @ Matrix.Scale(rig.OD_SCALE, 4) @ Matrix.Translation((0, 0, -rig.OD_SEAT))
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if o.name.startswith("Odette_"):
            trim(o, rig.OD_CUT)
            bind(o, skin.odette_part(o.name, coords(o)))
            o.data.transform(place, shape_keys=True)
        else:
            bind(o, skin.marlo_fur(coords(o)) if o.name == "Marlo_Fell" else skin.marlo_part(o.name, coords(o)))
        o.data.transform(FLIP, shape_keys=True)
        o.data.update()
        o.parent = arm
        o.modifiers.new("Armature", "ARMATURE").object = arm
        print(o.name, "Punkte:", len(o.data.vertices), "Gruppen:", [g.name for g in o.vertex_groups])
    anims.build(arm, [a for a in sys.argv if a in anims.CLIPS] or None)
    os.makedirs(OUT, exist_ok=True)
    export("helden")
    print("Aktionen:", sorted(a.name for a in bpy.data.actions))
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/ot/helden.blend")
    light.thin_all()
    export("helden_leicht")


def export(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", export_yup=True, export_apply=False, export_skins=True, export_morph=True,
                              export_try_sparse_sk=False, export_animations=True, export_animation_mode="ACTIONS", export_vertex_color="ACTIVE",
                              export_all_vertex_colors=True, export_materials="EXPORT")


main()
