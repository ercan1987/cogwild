"""Wahrzeichen von Klapperklippen (Teil 2): Wrack, Sandburg-Arena, schwebende Insel, Seegras.
Aufruf: python3 tools/blender/build_landmarks2.py  ->  assets/models/landmarks/<name>.glb"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from build_landmarks import build_all  # noqa: E402

WOOD, WOOD_D, WOOD_G = (0.55, 0.38, 0.24), (0.38, 0.25, 0.16), (0.45, 0.5, 0.36)
SAND, SAND_D, FLAG = (0.96, 0.84, 0.58), (0.86, 0.72, 0.48), (0.9, 0.25, 0.2)
GRASS, ROCK, ROCK_D = (0.47, 0.8, 0.3), (0.78, 0.64, 0.47), (0.6, 0.48, 0.38)
KELP, KELP_2 = (0.25, 0.62, 0.35), (0.35, 0.75, 0.4)


def wreck(v, c) -> None:
    """Versunkenes Wrack (14 m), schräg liegend, offenes Heck zum Hineintauchen; Mast ragt aus dem Wasser."""
    tilt = (0, 14, 0)
    for s in (-1, 1):  # Bordwände mit Lücken
        for i in range(5):
            if s == 1 and i == 1:
                continue  # Loch in der Steuerbordwand
            y = -5.2 + i * 2.6
            v.box((1.9 * s, y, 1.6), (0.35, 2.4, 3.2), WOOD_G if (i + s) % 2 else WOOD_D, rot=tilt, jitter=0.05)
            c.box((1.9 * s, y, 1.6), (0.35, 2.4, 3.2), None, rot=tilt)
    v.box((0, 0, 0.2), (3.8, 13.0, 0.4), WOOD_D, rot=tilt)
    c.box((0, 0, 0.2), (3.8, 13.0, 0.4), None, rot=tilt)
    v.cone((0, 7.4, 1.4), 2.0, 0.2, 3.0, WOOD, rot=(-90, 0, 0), seg=4, scale=(1, 0.7, 1))
    v.box((0, 2.0, 3.3), (3.6, 5.0, 0.3), WOOD, rot=tilt)  # halbes Deck vorn
    c.box((0, 2.0, 3.3), (3.6, 5.0, 0.3), None, rot=tilt)
    v.cone((0.8, 0.5, 7.5), 0.25, 0.18, 12.0, WOOD_D, rot=(0, 20, 0), seg=6)
    v.box((2.8, 0.5, 11.5), (4.0, 0.15, 2.4), (0.9, 0.88, 0.78), rot=(0, 20, 0))


def sandcastle(v, c) -> None:
    """Sandburg-Arena: Mauerring (Ø 26 m) mit 6 Türmen und Fähnchen, Tor nach Westen (-X)."""
    for i in range(18):
        a = math.radians(i * 20 + 10)
        if abs(math.degrees(a) - 180) < 15:
            continue  # Tor
        x, y = 13 * math.cos(a), 13 * math.sin(a)
        v.box((x, y, 1.0), (4.6, 1.2, 2.0), lambda p: SAND if int(p.z * 2) % 2 else SAND_D, rot=(0, 0, math.degrees(a) + 90), jitter=0.06)
        c.box((x, y, 1.0), (4.6, 1.2, 2.0), None, rot=(0, 0, math.degrees(a) + 90))
    for i in range(6):
        a = math.radians(i * 60 + 30)
        x, y = 13.4 * math.cos(a), 13.4 * math.sin(a)
        v.cone((x, y, 2.0), 1.6, 1.3, 4.0, SAND, seg=8, jitter=0.05)
        v.cone((x, y, 4.6), 1.5, 0.1, 1.2, SAND_D, seg=8)
        v.cone((x, y, 5.8), 0.05, 0.05, 1.4, WOOD_D, seg=4)
        v.box((x + 0.4, y, 6.2), (0.8, 0.05, 0.5), FLAG)
        c.cone((x, y, 2.0), 1.6, 1.3, 4.0, None, seg=8)


def floating_island(v, c) -> None:
    """Schwebende Insel (Ø 12 m) mit Felskegel darunter; Oberkante 0."""
    v.cone((0, 0, -0.4), 6.0, 5.6, 0.8, lambda p: GRASS if p.z > -0.05 else ROCK, seg=12, jitter=0.05)
    v.cone((0, 0, -3.2), 5.4, 0.6, 5.0, lambda p: ROCK if int(p.z) % 2 else ROCK_D, seg=10, jitter=0.15)
    v.cone((2.5, 1.5, 1.2), 0.25, 0.2, 2.4, WOOD, seg=6)
    v.sphere((2.5, 1.5, 3.0), 1.4, GRASS, scale=(1, 1, 0.8), seg=8, rings=5, jitter=0.08)
    c.cone((0, 0, -0.4), 6.0, 5.6, 0.8, None, seg=12)
    c.cone((2.5, 1.5, 1.2), 0.3, 0.3, 2.4, None, seg=6)


def kelp(v, c) -> None:
    """Seegras-Büschel (8 m hoch) für das Labyrinth im See; Kollision als Säule."""
    for k, (x, y) in enumerate(((0, 0), (0.6, 0.3), (-0.5, 0.4), (0.2, -0.6))):
        for i in range(4):
            v.cone((x + 0.25 * math.sin(i * 1.3 + k), y, 1.0 + i * 2.0), 0.28 - i * 0.04, 0.22 - i * 0.04, 2.1,
                   KELP if (i + k) % 2 else KELP_2, rot=(8 * math.sin(i + k), 0, 0), seg=5)
    c.cone((0, 0, 4.0), 0.9, 0.9, 8.0, None, seg=6)


if __name__ == "__main__":
    build_all({"wreck": wreck, "sandcastle": sandcastle, "floating_island": floating_island, "kelp": kelp})
