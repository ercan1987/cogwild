"""Baut Gameplay-Objekte für Welt 1 (Roboter, Spring-Pad, Bonus-Fass, Käfig, Kurbel, Buddel-Stelle, Mühlenflügel).
Bewegliche Teile sind eigene Objekte. Aufruf: python3 tools/blender/build_gameplay.py
Ergebnis: assets/models/gameplay/<name>.glb – Vorderseite +Y (Godot -Z), Boden im Ursprung.
"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402
from build_enemies import build_parts  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TIN = (0.55, 0.75, 0.92)
TIN_DARK = (0.35, 0.5, 0.7)
BRASS = (0.95, 0.8, 0.45)
RED = (0.92, 0.25, 0.2)
WOOD = (0.66, 0.43, 0.24)
WOOD_DARK = (0.46, 0.29, 0.16)
IRON = (0.42, 0.42, 0.48)
DIRT = (0.55, 0.38, 0.22)
GREEN = (0.35, 0.75, 0.3)
YELLOW = (1.0, 0.85, 0.25)
SAIL = (0.97, 0.94, 0.86)


def windup_robot(p: dict) -> None:
    """Aufzieh-Roboter (ca. 0.9 m): Blechdose mit Antenne; der Schlüssel am Rücken dreht sich."""
    b = p["body"]
    b.box((0, 0, 0.45), (0.55, 0.45, 0.5), TIN, bevel=0.05)
    b.box((0, 0, 0.82), (0.42, 0.38, 0.28), TIN_DARK, bevel=0.04)
    b.cone((0, 0, 1.08), 0.02, 0.02, 0.3, IRON, seg=4)
    b.sphere((0, 0, 1.25), 0.06, RED, seg=6, rings=4)
    for s in (-1, 1):
        b.cone((0.15 * s, 0, 0.1), 0.08, 0.08, 0.2, IRON, seg=6)
        b.cone((0.35 * s, 0.05, 0.5), 0.05, 0.05, 0.35, IRON, rot=(0, 70 * s, 0), seg=5)
    k = p["key"]
    k.cone((0, -0.32, 0.5), 0.03, 0.03, 0.2, BRASS, rot=(90, 0, 0), seg=5)
    for s in (-1, 1):
        k.sphere((0.12 * s, -0.45, 0.5), 0.1, BRASS, scale=(1, 0.3, 0.8), seg=6, rings=4)


def spring_pad(p: dict) -> None:
    """Spring-Pad (Durchmesser 2 m): Sockel, Spiralfeder, grüne Trittplatte mit gelbem Pfeil."""
    p["base"].cone((0, 0, 0.1), 1.0, 1.05, 0.2, IRON, seg=12)
    for i in range(5):
        p["base"].cone((0, 0, 0.25 + i * 0.07), 0.6, 0.6, 0.04, (0.8, 0.82, 0.88), seg=10)
    top = p["top"]
    top.cone((0, 0, 0.6), 0.9, 0.9, 0.14, GREEN, seg=12)
    top.cone((0, 0, 0.69), 0.35, 0.0, 0.04, YELLOW, seg=3)


def bonus_barrel(p: dict) -> None:
    """Bonus-Fass (ca. 1.6 m) mit Sternband."""
    b = p["body"]
    b.cone((0, 0, 0.8), 0.7, 0.7, 1.6, lambda q: YELLOW if abs(q.z - 0.8) < 0.15 else (IRON if abs(q.z - 0.8) > 0.6 else WOOD), seg=12)
    b.cone((0, 0, 0.8), 0.78, 0.78, 0.7, WOOD_DARK, seg=12)
    for i in range(5):
        a = i * math.tau / 5
        b.sphere((0.8 * math.cos(a), 0.8 * math.sin(a), 0.8), 0.12, RED, seg=5, rings=3)


def bruno_cage(p: dict) -> None:
    """Brunos Käfig (3 × 3 × 3 m): Gitterstäbe, Dach; Vorhängeschloss vorn ist ein eigenes Objekt."""
    c = p["cage"]
    c.box((0, 0, 0.1), (3.0, 3.0, 0.2), WOOD_DARK)
    c.box((0, 0, 3.0), (3.2, 3.2, 0.25), WOOD)
    for i in range(7):
        t = -1.35 + i * 0.45
        for (x, y) in ((t, 1.4), (t, -1.4), (1.4, t), (-1.4, t)):
            c.box((x, y, 1.55), (0.08, 0.08, 2.9), IRON)
    lock = p["padlock"]
    lock.box((0, 1.55, 1.4), (0.45, 0.2, 0.4), YELLOW, bevel=0.04)
    lock.cone((0, 1.55, 1.7), 0.15, 0.15, 0.25, IRON, rot=(90, 0, 0), seg=8)


def crank(p: dict) -> None:
    """Schwere Kurbel: Sockel mit Zahnrad, die Kurbelstange (eigenes Objekt) dreht sich um Y."""
    p["base"].box((0, 0, 0.5), (1.0, 1.0, 1.0), IRON, bevel=0.06)
    p["base"].cone((0, 0, 1.05), 0.5, 0.5, 0.12, BRASS, seg=10)
    h = p["handle"]
    h.cone((0, 0, 1.3), 0.12, 0.12, 0.45, IRON, seg=6)
    h.box((0.55, 0, 1.45), (1.1, 0.14, 0.14), RED)
    h.cone((1.05, 0, 1.75), 0.1, 0.1, 0.55, WOOD_DARK, seg=6)


def dig_spot(p: dict) -> None:
    """Buddel-Stelle: lockerer Erdhügel mit gelbem X (Bruno-Symbol)."""
    b = p["mound"]
    b.sphere((0, 0, 0.0), 0.9, DIRT, scale=(1.0, 1.0, 0.25), seg=10, rings=5, jitter=0.03)
    for a in (45, -45):
        b.box((0, 0, 0.22), (1.0, 0.16, 0.04), YELLOW, rot=(0, 0, a))


def windmill_blades(p: dict) -> None:
    """Mühlenflügel (Spannweite 14 m) zum Draufspringen: drehen um die Y-Achse (Godot -Z). Mitte im Ursprung."""
    b = p["blades"]
    b.cone((0, 0.3, 0), 0.6, 0.6, 0.8, WOOD_DARK, rot=(90, 0, 0), seg=8)
    for i in range(4):
        a = i * 90
        r = math.radians(a)
        b.box((math.cos(r) * 3.8, 0.0, math.sin(r) * 3.8), (6.4, 1.6, 0.9), lambda q: SAIL if (abs(q.x) + abs(q.z)) > 1.6 else WOOD,
              rot=(0, -a, 0))


def chest(p: dict) -> None:
    """Schatztruhe (1.6 m breit); der Deckel ist ein eigenes Objekt und klappt nach hinten auf."""
    p["box"].box((0, 0, 0.45), (1.6, 1.0, 0.9), WOOD, bevel=0.05)
    p["box"].box((0, 0.51, 0.55), (0.3, 0.05, 0.35), BRASS)
    lid = p["lid"]
    lid.cone((0, 0, 0.9), 0.52, 0.52, 1.6, lambda q: BRASS if abs(q.x) > 0.7 else WOOD_DARK, rot=(0, 90, 0), seg=8, scale=(1, 1, 1))


def lighthouse_step(p: dict) -> None:
    """Ausklappbare Stufe am Leuchtturm (2.4 × 1.6 m)."""
    p["step"].box((0, 0, -0.15), (2.4, 1.6, 0.3), WOOD, bevel=0.04)
    p["step"].box((0, -0.7, -0.5), (0.3, 0.2, 0.7), IRON)


def cloud(p: dict) -> None:
    """Wolken-Plattform (Ø ca. 4 m), Oberkante 0."""
    for (x, y, r) in ((0, 0, 1.6), (1.3, 0.4, 1.1), (-1.2, -0.3, 1.2), (0.2, 1.2, 1.0), (-0.3, -1.2, 1.0)):
        p["cloud"].sphere((x, y, -0.5), r, (1.0, 1.0, 1.0), scale=(1, 1, 0.5), seg=8, rings=5)


ITEMS = {"chest": (chest, ["box", "lid"]), "lighthouse_step": (lighthouse_step, ["step"]), "cloud": (cloud, ["cloud"]),
         
    "windup_robot": (windup_robot, ["body", "key"]), "spring_pad": (spring_pad, ["base", "top"]),
    "bonus_barrel": (bonus_barrel, ["body"]), "bruno_cage": (bruno_cage, ["cage", "padlock"]),
    "crank": (crank, ["base", "handle"]), "dig_spot": (dig_spot, ["mound"]),
    "windmill_blades": (windmill_blades, ["blades"]),
}


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "gameplay"), exist_ok=True)
    for name, (fn, names) in ITEMS.items():
        reset_scene()
        tris = build_parts(fn, names)
        print(f"OBJEKT {name:16s} {tris:4d} Dreiecke")
        export_glb(os.path.join(ROOT, "assets", "models", "gameplay", name + ".glb"))


if __name__ == "__main__":
    main()
