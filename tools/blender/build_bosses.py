"""Boss von Welt 1: Kapitän Rostzange – riesige Rost-Krabbe mit Kapitänshut, Augenklappe, Kanone.
Bewegliche Teile (Scheren, Kanone) haben ihren Drehpunkt an der Schulter, damit Godot sie schwenken kann.
Aufruf: python3 tools/blender/build_bosses.py  ->  assets/models/enemies/boss_rostzange.glb"""
import math
import os
import sys

import bpy  # noqa: F401
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUST, RUST_D, RUST_L = (0.82, 0.36, 0.18), (0.55, 0.22, 0.12), (0.95, 0.58, 0.3)
IRON, BELLY, HAT, GOLD = (0.42, 0.42, 0.48), (1.0, 0.82, 0.62), (0.15, 0.13, 0.18), (1.0, 0.8, 0.25)


def body(b: Builder) -> None:
    b.sphere((0, 0, 1.45), 2.2, lambda p: BELLY if p.y > 1.5 and p.z < 1.6 else (RUST_L if p.z > 2.35 else RUST),
             scale=(1.25, 1.0, 0.62), seg=14, rings=8)
    b.cone((0, 0, 2.55), 1.7, 1.6, 0.18, RUST_D, seg=12)  # flacher Panzer oben: hier landet der Stampfer
    for i in range(10):
        a = i * math.tau / 10
        b.sphere((1.55 * math.cos(a), 1.55 * math.sin(a), 2.62), 0.1, IRON, seg=5, rings=3)
    for s in (-1, 1):
        b.cone((0.5 * s, 1.5, 2.3), 0.09, 0.08, 0.7, RUST, rot=(-15, 10 * s, 0), seg=6)  # Augenstiele
        for i in range(3):
            b.cone((2.2 * s, -0.4 - i * 0.6, 0.6), 0.14, 0.09, 1.5, RUST_D, rot=(0, -55 * s, 0), seg=6)
    b.box((-0.5, 1.95, 2.75), (0.5, 0.08, 0.42), HAT)  # Augenklappe (links)
    b.cone((0, 0.6, 3.15), 1.2, 1.2, 0.12, HAT, seg=12, scale=(1.4, 1.0, 1))  # Kapitänshut
    b.cone((0, 0.6, 3.5), 0.75, 0.55, 0.7, lambda p: GOLD if abs(p.z - 3.35) < 0.08 else HAT, seg=10, scale=(1.3, 1.0, 1))
    b.cone((0, 1.15, 3.55), 0.18, 0.18, 0.06, GOLD, rot=(80, 0, 0), seg=8)


def claw(b: Builder, s: int) -> None:
    b.cone((2.3 * s, 1.0, 1.4), 0.32, 0.28, 1.4, RUST_D, rot=(-60, 25 * s, 0), seg=7)
    b.sphere((2.6 * s, 2.3, 1.7), 0.85, lambda p: RUST_L if p.z > 1.9 else RUST, scale=(0.75, 1.25, 0.8), seg=10, rings=6)
    b.cone((2.4 * s, 3.4, 1.95), 0.36, 0.0, 1.1, RUST_D, rot=(-80, 0, 0), seg=6)
    b.cone((2.85 * s, 3.25, 1.45), 0.28, 0.0, 0.9, RUST_D, rot=(-100, 0, 0), seg=6)


def cannon(b: Builder) -> None:
    b.cone((0, -1.2, 2.75), 0.55, 0.55, 0.4, IRON, seg=8)
    b.cone((0, -0.7, 3.15), 0.34, 0.4, 1.6, lambda p: GOLD if p.y > 0.0 else IRON, rot=(-75, 0, 0), seg=8)


def with_pivot(name: str, b: Builder, pivot: tuple):
    obj = b.to_object(name)
    obj.data.transform(Matrix.Translation(-Vector(pivot)))
    obj.location = pivot
    return obj


def main() -> None:
    reset_scene()
    parts = {"body": Builder(seed=3), "claw_l": Builder(seed=4), "claw_r": Builder(seed=5), "cannon": Builder(seed=6)}
    body(parts["body"])
    claw(parts["claw_l"], -1)
    claw(parts["claw_r"], 1)
    cannon(parts["cannon"])
    tris = triangles(parts["body"].to_object("body"))
    tris += triangles(with_pivot("claw_l", parts["claw_l"], (-2.0, 0.8, 1.3)))
    tris += triangles(with_pivot("claw_r", parts["claw_r"], (2.0, 0.8, 1.3)))
    tris += triangles(with_pivot("cannon", parts["cannon"], (0, -1.2, 2.75)))
    print("BOSS Rostzange", tris, "Dreiecke")
    export_glb(os.path.join(ROOT, "assets", "models", "enemies", "boss_rostzange.glb"))


if __name__ == "__main__":
    main()
