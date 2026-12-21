"""Baut Rusty & Pip als Low-Poly-Figur mit Skelett und 10 Kernanimationen.

Aufruf (aus dem Projektordner):  python3 tools/blender/build_characters.py
Ergebnis: assets/models/chars/rusty_pip.glb  (eine Figur, ein Skelett, 10 Animationen)

Rigid-Skinning wie auf dem N64: jedes Körperteil hängt zu 100 % an einem Knochen.
Animationen werden als Drehungen um Welt-Achsen angegeben (Grad) und in Knochen-Raum umgerechnet:
  X+ = Gliedmaße nach vorn schwingen (bei nach unten zeigenden Knochen), Oberkörper nach hinten
  Y  = Arme seitlich heben (rechter Arm: negativ, linker Arm: positiv)
  Z  = Drehung um die Hochachse
"""
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402
from rusty_anims import build_actions  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "models", "chars", "rusty_pip.glb")

DARK = (0.36, 0.33, 0.4)
CREAM = (0.97, 0.93, 0.83)
OVERALL = (0.3, 0.68, 0.36)
RED = (0.9, 0.22, 0.16)
RED_DARK = (0.6, 0.12, 0.1)
BELT = (0.45, 0.28, 0.14)
GOLD = (1.0, 0.8, 0.25)
METAL = (0.78, 0.8, 0.86)
METAL_DARK = (0.58, 0.6, 0.68)
SNOUT = (0.5, 0.45, 0.5)
BLACK = (0.05, 0.05, 0.06)
PIP = (0.76, 0.47, 0.24)
PIP_BELLY = (0.98, 0.9, 0.74)
BEAK = (1.0, 0.72, 0.12)

BONES = {  # name: (head, tail, parent)
    "root": ((0, 0, 0), (0, 0, 0.25), None),
    "hips": ((0, 0, 0.45), (0, 0, 0.66), "root"),
    "chest": ((0, 0, 0.66), (0, 0, 1.15), "hips"),
    "head": ((0, 0, 1.15), (0, 0, 1.6), "chest"),
    "arm_r": ((0.52, 0, 1.02), (0.64, 0, 0.56), "chest"),
    "arm_l": ((-0.52, 0, 1.02), (-0.64, 0, 0.56), "chest"),
    "leg_r": ((0.25, 0, 0.45), (0.25, 0, 0.1), "hips"),
    "leg_l": ((-0.25, 0, 0.45), (-0.25, 0, 0.1), "hips"),
    "tail": ((0, -0.42, 0.55), (0, -0.7, 0.65), "hips"),
    "pack": ((0, -0.5, 0.75), (0, -0.5, 1.15), "chest"),
    "pip_body": ((0, -0.55, 1.2), (0, -0.55, 1.5), "pack"),
    "pip_head": ((0, -0.52, 1.5), (0, -0.52, 1.75), "pip_body"),
    "pip_wing_r": ((0.16, -0.55, 1.38), (0.45, -0.55, 1.38), "pip_body"),
    "pip_wing_l": ((-0.16, -0.55, 1.38), (-0.45, -0.55, 1.38), "pip_body"),
}


def build_mesh() -> bpy.types.Object:
    b = Builder(seed=11)
    # Rumpf mit Latzhose (untere Hälfte grün)
    b.sphere((0, 0, 0.78), 0.5, lambda p: OVERALL if p.z < 0.7 else DARK, "chest", scale=(1.08, 0.95, 1.0), seg=10, rings=7)
    b.cone((0, 0, 0.67), 0.53, 0.53, 0.08, BELT, "chest", seg=10)
    for s in (-1, 1):
        b.box((0.22 * s, 0.44, 0.95), (0.1, 0.05, 0.42), OVERALL, "chest", rot=(-14, 0, 0))
        b.sphere((0.22 * s, 0.49, 0.8), 0.05, GOLD, "chest", seg=6, rings=4)
    b.cone((0, 0.04, 1.17), 0.34, 0.06, 0.24, RED, "chest", rot=(180, 0, 0), seg=10)
    # Kopf: dunkel, mit heller Honigdachs-Kappe über Stirn und Hinterkopf
    b.sphere((0, 0.02, 1.48), 0.42, lambda p: CREAM if (p.z > 1.55 or (p.y < -0.08 and p.z > 1.36)) else DARK,
             "head", scale=(1.05, 0.97, 0.95), seg=10, rings=7)
    b.sphere((0, 0.36, 1.38), 0.2, SNOUT, "head", scale=(0.95, 1.25, 0.8), seg=8, rings=5)
    b.sphere((0, 0.6, 1.43), 0.08, BLACK, "head", seg=6, rings=4)
    b.box((0, 0.5, 1.27), (0.2, 0.03, 0.03), BLACK, "head")
    for s in (-1, 1):
        b.sphere((0.33 * s, -0.02, 1.72), 0.1, CREAM, "head", scale=(1, 0.6, 1), seg=6, rings=4)
    # Arme, Pfoten, Beine, Füße
    for s, arm, leg in ((1, "arm_r", "leg_r"), (-1, "arm_l", "leg_l")):
        b.cone((0.58 * s, 0.01, 0.79), 0.11, 0.13, 0.5, DARK, arm, rot=(0, -14.6 * s, 0), seg=8)
        b.sphere((0.66 * s, 0.03, 0.52), 0.16, CREAM, arm, seg=7, rings=5)
        b.cone((0.25 * s, 0, 0.27), 0.14, 0.15, 0.36, DARK, leg, seg=8)
        b.sphere((0.26 * s, 0.09, 0.08), 0.17, DARK, leg, scale=(1, 1.45, 0.6), seg=7, rings=5)
    b.cone((0, -0.52, 0.56), 0.09, 0.02, 0.3, DARK, "tail", rot=(70, 0, 0), seg=6)
    # Werkzeugkasten-Rucksack
    b.box((0, -0.55, 0.95), (0.72, 0.38, 0.5), RED, "pack", bevel=0.04)
    b.box((0, -0.55, 1.21), (0.76, 0.42, 0.07), RED_DARK, "pack", bevel=0.015)
    b.box((0, -0.55, 0.86), (0.76, 0.42, 0.06), METAL, "pack")
    b.sphere((0, -0.76, 1.05), 0.05, GOLD, "pack", seg=6, rings=4)
    # Pip
    b.sphere((0, -0.55, 1.37), 0.2, lambda p: PIP_BELLY if p.y > -0.42 else PIP, "pip_body", scale=(1, 1.1, 1.1), seg=8, rings=6)
    b.box((0, -0.8, 1.3), (0.12, 0.22, 0.03), PIP, "pip_body", rot=(25, 0, 0))
    b.sphere((0, -0.5, 1.63), 0.16, lambda p: (0.5, 0.3, 0.16) if p.z > 1.73 else PIP, "pip_head", seg=8, rings=6)
    b.cone((0, -0.33, 1.6), 0.06, 0.0, 0.2, BEAK, "pip_head", rot=(-90, 0, 0), seg=6)
    for s, wing in ((1, "pip_wing_r"), (-1, "pip_wing_l")):
        b.box((0.31 * s, -0.55, 1.38), (0.3, 0.2, 0.04), METAL, wing, bevel=0.01)
        b.box((0.42 * s, -0.5, 1.41), (0.2, 0.13, 0.04), METAL_DARK, wing, bevel=0.01)
    return b.to_object("RustyPip")


def build_armature(mesh: bpy.types.Object) -> bpy.types.Object:
    arm_data = bpy.data.armatures.new("RustyRig")
    arm = bpy.data.objects.new("RustyRig", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (h, t, parent) in BONES.items():
        eb = arm_data.edit_bones.new(name)
        eb.head, eb.tail = Vector(h), Vector(t)
        if parent:
            eb.parent = arm_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh.parent = arm
    mod = mesh.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return arm


def main() -> None:
    reset_scene(fps=30)
    mesh = build_mesh()
    arm = build_armature(mesh)
    build_actions(arm)
    print("Dreiecke Rusty & Pip:", triangles(mesh))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    export_glb(os.path.abspath(OUT), animations=True)
    print("Aktionen:", [a.name for a in bpy.data.actions])


if __name__ == "__main__":
    main()
