"""Baut die Nebenfiguren als starre Low-Poly-Meshes (Bewegung macht Godot per Code).

Aufruf (aus dem Projektordner):  python3 tools/blender/build_npcs.py
Ergebnis: assets/models/npcs/<name>.glb – Blickrichtung +Y (in Godot -Z), Boden im Ursprung.
Augen werden nicht modelliert: GooglyEyes sitzen in der Godot-Szene an den Augenstielen.
"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHELL = (0.98, 0.86, 0.78)
SHELL_STRIPE = (0.93, 0.6, 0.55)
CRAB = (0.95, 0.42, 0.25)
CRAB_DARK = (0.75, 0.28, 0.18)
HAT = (0.18, 0.16, 0.22)
GOLD = (1.0, 0.8, 0.25)
BELLY = (1.0, 0.82, 0.62)


def muschel(b: Builder) -> None:
    """Bürgermeister Muschel: Einsiedlerkrebs mit Spiralmuschel, Zylinder und Amtskette (ca. 1.6 m)."""
    for i in range(5):  # Spiralmuschel aus gestapelten, versetzten Kegeln
        r = 0.62 - i * 0.11
        b.cone((0.05 * i, -0.28 - 0.04 * i, 0.5 + i * 0.2), r, r * 0.75, 0.24,
               SHELL if i % 2 == 0 else SHELL_STRIPE, rot=(-12, 8 * i, 0), seg=10)
    b.cone((0.22, -0.48, 1.52), 0.08, 0.0, 0.22, SHELL_STRIPE, rot=(-20, 20, 0), seg=6)
    b.sphere((0, 0.18, 0.5), 0.42, lambda p: BELLY if p.y > 0.42 else CRAB, scale=(1.0, 0.8, 0.95), seg=10, rings=7)
    for s in (-1, 1):  # Augenstiele
        b.cone((0.14 * s, 0.32, 0.98), 0.04, 0.035, 0.32, CRAB, rot=(-10, 12 * s, 0), seg=6)
    for s, big in ((1, 1.0), (-1, 0.7)):  # Scheren: rechts eine große, links eine kleine
        b.cone((0.42 * s, 0.32, 0.45), 0.07, 0.06, 0.4, CRAB_DARK, rot=(-60, 25 * s, 0), seg=6)
        b.sphere((0.55 * s, 0.6, 0.55), 0.2 * big, CRAB, scale=(0.8, 1.3, 0.9), seg=8, rings=5)
        b.cone((0.55 * s, 0.85 * big + 0.05, 0.62), 0.07 * big, 0.0, 0.28 * big, CRAB_DARK, rot=(-80, 0, 0), seg=5)
    for i in range(3):  # Beinchen
        for s in (-1, 1):
            b.cone((0.38 * s, 0.05 - i * 0.18, 0.18), 0.045, 0.03, 0.4, CRAB_DARK, rot=(0, -55 * s, 0), seg=5)
    b.cone((0, 0.08, 1.08), 0.32, 0.32, 0.05, HAT, seg=10)  # Zylinder
    b.cone((0, 0.08, 1.27), 0.2, 0.22, 0.36, lambda p: GOLD if abs(p.z - 1.15) < 0.04 else HAT, seg=10)
    for i in range(9):  # Amtskette
        a = math.radians(-60 + i * 15)
        b.sphere((0.3 * math.sin(a), 0.36 + 0.1 * math.cos(a), 0.78 - 0.12 * math.cos(a)), 0.045, GOLD, seg=5, rings=3)
    b.cone((0, 0.47, 0.62), 0.09, 0.09, 0.03, GOLD, rot=(80, 0, 0), seg=8)


NPCS = {"muschel": muschel}


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "npcs"), exist_ok=True)
    for name, fn in NPCS.items():
        reset_scene()
        b = Builder()
        fn(b)
        obj = b.to_object(name)
        print(f"NPC {name:10s} {triangles(obj):5d} Dreiecke")
        export_glb(os.path.join(ROOT, "assets", "models", "npcs", name + ".glb"))


if __name__ == "__main__":
    main()
