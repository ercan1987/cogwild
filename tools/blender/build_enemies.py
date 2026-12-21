"""Baut die Gegner von Klapperklippen. Bewegliche Teile sind eigene Objekte (Godot bewegt sie per Code).

Aufruf (aus dem Projektordner):  python3 tools/blender/build_enemies.py
Ergebnis: assets/models/enemies/<name>.glb – Blickrichtung +Y (in Godot -Z), Boden im Ursprung.
"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUST = (0.78, 0.38, 0.18)
RUST_DARK = (0.5, 0.22, 0.12)
RUST_SPOT = (0.95, 0.6, 0.25)
IRON = (0.4, 0.4, 0.46)
CRAB = (0.92, 0.32, 0.2)
CRAB_DARK = (0.7, 0.2, 0.14)
GULL = (0.96, 0.96, 0.98)
GULL_GREY = (0.62, 0.66, 0.74)
BEAK = (1.0, 0.72, 0.15)
METAL = (0.68, 0.7, 0.76)


def rust_beetle(parts: dict) -> None:
    """Rostkäfer (ca. 0.9 m lang): rostiger Panzer mit Flecken, Horn, sechs Beinchen."""
    b = parts["body"]
    b.sphere((0, -0.05, 0.38), 0.45, lambda p: RUST_SPOT if (int(p.x * 6) + int(p.y * 6)) % 3 == 0 and p.z > 0.55 else RUST,
             scale=(1.0, 1.25, 0.75), seg=10, rings=6)
    b.box((0, -0.05, 0.62), (0.04, 0.95, 0.06), RUST_DARK)
    b.sphere((0, 0.5, 0.3), 0.22, IRON, seg=8, rings=5)
    b.cone((0, 0.68, 0.45), 0.07, 0.0, 0.3, IRON, rot=(-50, 0, 0), seg=6)
    for i in range(3):
        for s in (-1, 1):
            b.cone((0.42 * s, 0.25 - i * 0.28, 0.14), 0.04, 0.03, 0.32, IRON, rot=(0, 65 * s, 0), seg=5)


def crab_cannon(parts: dict) -> None:
    """Krabben-Kanone: rote Krabbe mit Messing-Kanone auf dem Rücken (Kanone dreht Godot)."""
    b = parts["body"]
    b.sphere((0, 0, 0.45), 0.6, lambda p: (1.0, 0.85, 0.7) if p.z < 0.3 else CRAB, scale=(1.3, 1.0, 0.6), seg=10, rings=6)
    for s in (-1, 1):
        b.cone((0.2 * s, 0.4, 0.8), 0.035, 0.03, 0.3, CRAB_DARK, seg=5)
        b.sphere((0.85 * s, 0.45, 0.4), 0.25, CRAB, scale=(0.8, 1.2, 0.8), seg=8, rings=5)
        b.cone((0.85 * s, 0.75, 0.45), 0.1, 0.0, 0.3, CRAB_DARK, rot=(-80, 0, 0), seg=5)
        for i in range(3):
            b.cone((0.7 * s, -0.1 - i * 0.22, 0.2), 0.05, 0.035, 0.45, CRAB_DARK, rot=(0, -60 * s, 0), seg=5)
    c = parts["cannon"]
    c.cone((0, 0, 0.9), 0.3, 0.3, 0.3, IRON, seg=8)
    c.cone((0, 0.35, 1.0), 0.17, 0.2, 0.75, lambda p: (0.95, 0.78, 0.35) if p.y > 0.66 else METAL, rot=(-80, 0, 0), seg=8)


def gull_drone(parts: dict) -> None:
    """Möwen-Drohne: Möwe mit Uhrwerk-Bauch und Propeller (Flügel schlagen per Code). Mitte im Ursprung."""
    b = parts["body"]
    b.sphere((0, 0, 0), 0.38, lambda p: GULL if p.z > -0.1 else METAL, scale=(0.85, 1.3, 0.8), seg=10, rings=6)
    b.sphere((0, 0.48, 0.15), 0.22, GULL, seg=8, rings=5)
    b.cone((0, 0.78, 0.1), 0.09, 0.0, 0.32, BEAK, rot=(-95, 0, 0), seg=6)
    b.cone((0, -0.6, 0.05), 0.2, 0.0, 0.4, GULL_GREY, rot=(95, 0, 0), seg=5, scale=(1.5, 1, 0.4))
    b.cone((0, 0, -0.38), 0.12, 0.08, 0.2, METAL, seg=6)
    for s, name in ((1, "wing_r"), (-1, "wing_l")):
        w = parts[name]
        w.box((0.55 * s, 0, 0.05), (0.75, 0.38, 0.06), lambda p: GULL_GREY if abs(p.x) > 0.7 else GULL)
    parts["propeller"].box((0, 0, -0.5), (0.9, 0.1, 0.04), METAL)


ENEMIES = {
    "rust_beetle": (rust_beetle, ["body"]),
    "crab_cannon": (crab_cannon, ["body", "cannon"]),
    "gull_drone": (gull_drone, ["body", "wing_l", "wing_r", "propeller"]),
}


def build_parts(fn, names: list) -> int:
    parts = {n: Builder(seed=len(n)) for n in names}
    fn(parts)
    return sum(triangles(b.to_object(n)) for n, b in parts.items())


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "enemies"), exist_ok=True)
    for name, (fn, names) in ENEMIES.items():
        reset_scene()
        tris = build_parts(fn, names)
        print(f"GEGNER {name:12s} {tris:4d} Dreiecke")
        export_glb(os.path.join(ROOT, "assets", "models", "enemies", name + ".glb"))


if __name__ == "__main__":
    main()
