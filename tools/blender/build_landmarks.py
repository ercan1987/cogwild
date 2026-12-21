"""Wahrzeichen von Klapperklippen (Teil 1): Leuchtturm, Windmühle, Muschels Haus, Uhrwerk-Boot.
Jedes Modell hat ein Sicht-Mesh und ein Kollisions-Mesh "<name>-colonly". Boden im Ursprung, Vorderseite +Y.
Aufruf: python3 tools/blender/build_landmarks.py  ->  assets/models/landmarks/<name>.glb"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WHITE, RED, DARK = (0.97, 0.95, 0.9), (0.9, 0.22, 0.18), (0.25, 0.22, 0.28)
GLASS, GOLD, WOOD, WOOD_D = (1.0, 0.92, 0.5), (1.0, 0.8, 0.25), (0.66, 0.43, 0.24), (0.46, 0.29, 0.16)
STONE, ROOF, SHELL, SHELL_2 = (0.85, 0.8, 0.72), (0.8, 0.3, 0.22), (0.98, 0.86, 0.78), (0.93, 0.6, 0.55)
BLUE, BRASS = (0.25, 0.5, 0.85), (0.95, 0.8, 0.45)


def lighthouse(v: Builder, c: Builder) -> None:
    """Leuchtturm: 22 m Turm mit rot-weißen Ringen, Umgang oben (Ø 7.6 m), Laterne mit Kulleraugen-Platz."""
    for i in range(6):
        z0, z1 = i * 3.67, (i + 1) * 3.67
        r0, r1 = 3.2 - 0.8 * z0 / 22, 3.2 - 0.8 * z1 / 22
        v.cone((0, 0, (z0 + z1) / 2), r0, r1, z1 - z0, RED if i % 2 else WHITE, seg=12)
    v.box((0, 3.05, 1.2), (1.3, 0.3, 2.4), WOOD_D)
    v.cone((0, 0, 22.2), 3.8, 3.8, 0.4, DARK, seg=14)
    for i in range(14):
        a = i * math.tau / 14
        v.box((3.6 * math.cos(a), 3.6 * math.sin(a), 22.9), (0.12, 0.12, 1.0), DARK)
    v.cone((0, 0, 23.9), 1.9, 1.9, 3.0, GLASS, seg=10)
    v.cone((0, 0, 26.0), 2.3, 0.3, 1.4, RED, seg=10)
    v.sphere((0, 0, 26.8), 0.3, GOLD, seg=6, rings=4)
    c.cone((0, 0, 11), 3.2, 2.4, 22, None, seg=12)
    c.cone((0, 0, 22.2), 3.8, 3.8, 0.4, None, seg=14)
    c.cone((0, 0, 24.5), 1.9, 0.5, 4.2, None, seg=10)


def windmill(v: Builder, c: Builder) -> None:
    """Windmühle: Steinturm 14 m, rotes Spitzdach; Flügel kommen als drehendes Prefab vorn (+Y) dran."""
    v.cone((0, 0, 7), 4.0, 2.8, 14, lambda p: STONE if int(p.z / 2.0) % 2 else (0.78, 0.72, 0.64), seg=8)
    v.cone((0, 0, 15.5), 3.4, 0.2, 4.0, ROOF, seg=8)
    v.box((0, 3.6, 1.3), (1.4, 0.4, 2.6), WOOD_D)
    for z in (5.0, 9.5):
        v.box((0, 3.3 - z * 0.06, z), (1.0, 0.3, 1.2), BLUE)
    v.cone((0, 3.3, 12.0), 0.5, 0.5, 1.4, WOOD_D, rot=(90, 0, 0), seg=8)
    c.cone((0, 0, 7), 4.0, 2.8, 14, None, seg=8)
    c.cone((0, 0, 15.5), 3.4, 0.2, 4.0, None, seg=8)


def shell_house(v: Builder, c: Builder) -> None:
    """Muschels Haus: riesige Spiralmuschel mit Tür und Fenstern (ca. 8 m)."""
    for i in range(6):
        r = 4.2 - i * 0.65
        v.cone((0.2 * i, -0.3 * i, 1.0 + i * 1.15), r, r * 0.8, 1.3, SHELL if i % 2 == 0 else SHELL_2, rot=(-8, 6 * i, 0), seg=12)
    v.cone((1.1, -1.6, 8.0), 0.5, 0.0, 1.6, SHELL_2, rot=(-20, 20, 0), seg=8)
    v.box((0, 4.0, 1.2), (1.4, 0.4, 2.4), (0.3, 0.6, 0.85))
    v.cone((0, 4.15, 2.5), 0.72, 0.72, 0.2, (0.3, 0.6, 0.85), rot=(90, 0, 0), seg=10)
    for s in (-1, 1):
        v.cone((2.6 * s, 3.0, 3.0), 0.55, 0.55, 0.3, GLASS, rot=(90, 0, 35 * s), seg=8)
    c.cone((0, 0, 3.5), 4.2, 1.5, 7.0, None, seg=10)


def clock_boat(v: Builder, c: Builder) -> None:
    """Uhrwerk-Boot: Holzboot (12 m) mit Aufziehschlüssel und Schaufelrad, Deck auf 2 m Höhe."""
    v.box((0, 0, 0.8), (4.4, 11.0, 1.6), lambda p: RED if p.z > 1.3 else WOOD, bevel=0.3)
    v.cone((0, 5.6, 0.9), 2.2, 0.2, 2.4, WOOD, rot=(-90, 0, 0), seg=4, scale=(1, 0.6, 1))
    v.box((0, 0, 1.65), (4.0, 10.4, 0.15), (0.85, 0.65, 0.4))
    v.box((0, -2.5, 2.8), (2.4, 3.0, 2.2), WHITE, bevel=0.1)
    v.box((0, -2.5, 4.0), (2.8, 3.4, 0.25), BLUE)
    v.cone((0, -4.8, 3.2), 0.15, 0.15, 2.0, BRASS, seg=6)
    for s in (-1, 1):
        v.sphere((0.9 * s, -4.8, 4.3), 0.55, BRASS, scale=(1, 0.3, 0.8), seg=8, rings=5)
        v.cone((2.5 * s, 2.0, 1.2), 1.4, 1.4, 0.4, RED, rot=(0, 90, 0), seg=10)
    c.box((0, 0, 0.85), (4.4, 11.0, 1.7), None)
    c.box((0, -2.5, 2.8), (2.4, 3.0, 2.4), None)


LANDMARKS = {"lighthouse": lighthouse, "windmill": windmill, "shell_house": shell_house, "clock_boat": clock_boat}


def build_all(table: dict) -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "landmarks"), exist_ok=True)
    for name, fn in table.items():
        reset_scene()
        v, c = Builder(seed=len(name)), Builder()
        fn(v, c)
        tris = triangles(v.to_object(name))
        if c.parts:
            c.to_object(name + "-colonly")
        print(f"WAHRZEICHEN {name:16s} {tris:5d} Dreiecke")
        export_glb(os.path.join(ROOT, "assets", "models", "landmarks", name + ".glb"))


if __name__ == "__main__":
    build_all(LANDMARKS)
