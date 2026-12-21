"""Baut den modularen Baukasten als einzelne .glb-Dateien plus Godot-Prefab-Szenen.

Aufruf (aus dem Projektordner):  python3 tools/blender/build_kit.py
Ergebnis: assets/models/kit/<name>.glb  und  scenes/modular_kit/{terrain,props}/<name>.tscn
Kollision: ein zweites Objekt "<name>-colonly" (Godot macht daraus beim Import einen StaticBody3D).
"""
import os
import sys

import bpy  # noqa: F401  (lädt Blender, damit bmesh verfügbar ist)

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402
import kit_props  # noqa: E402
import kit_terrain  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PREFAB = """[gd_scene format=3]

[ext_resource type="PackedScene" path="res://assets/models/kit/{name}.glb" id="1"]
[ext_resource type="Script" path="res://src/core/material_applier.gd" id="2"]
[ext_resource type="Material" path="res://assets/shaders/toon_kit_material.tres" id="3"]

[node name="{node}" instance=ExtResource("1")]

[node name="ToonMaterial" type="Node" parent="."]
script = ExtResource("2")
material = ExtResource("3")
"""


def build_piece(name: str, fn, folder: str) -> int:
    reset_scene()
    v, c = Builder(seed=hash(name) & 0xFFFF), Builder()
    fn(v, c)
    obj = v.to_object(name)
    tris = triangles(obj)
    if c.parts:
        c.to_object(name + "-colonly")
    else:
        c.bm.free()
    export_glb(os.path.join(ROOT, "assets", "models", "kit", name + ".glb"))
    node = "".join(p.capitalize() for p in name.split("_"))
    out = os.path.join(ROOT, "scenes", "modular_kit", folder, name + ".tscn")
    with open(out, "w") as f:
        f.write(PREFAB.format(name=name, node=node))
    return tris


def main() -> None:
    for d in ("assets/models/kit", "scenes/modular_kit/terrain", "scenes/modular_kit/props"):
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    total = 0
    for folder, pieces in (("terrain", kit_terrain.PIECES), ("props", kit_props.PIECES)):
        for name, fn in pieces.items():
            tris = build_piece(name, fn, folder)
            total += tris
            print(f"KIT {folder:8s} {name:20s} {tris:5d} Dreiecke")
    print("KIT gesamt", total, "Dreiecke,", len(kit_terrain.PIECES) + len(kit_props.PIECES), "Bausteine")


if __name__ == "__main__":
    main()
