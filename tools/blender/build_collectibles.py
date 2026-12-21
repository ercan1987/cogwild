"""Baut Sammelobjekte und kleine Gameplay-Objekte als je EIN Mesh (1 Draw Call pro Stück).

Aufruf (aus dem Projektordner):  python3 tools/blender/build_collectibles.py
Ergebnis: assets/models/collectibles/<name>.glb
"""
import math
import os
import sys

import bpy  # noqa: F401  (lädt Blender, damit bmesh verfügbar ist)

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BRASS = (0.95, 0.84, 0.55)
BRASS_DARK = (0.7, 0.56, 0.3)
GOLD = (1.0, 0.78, 0.2)
GOLD_DARK = (0.85, 0.55, 0.12)
SLOT = (0.3, 0.25, 0.18)
OIL = (0.2, 0.5, 0.85)
OIL_DARK = (0.12, 0.3, 0.6)
RED = (0.9, 0.25, 0.2)
URCHIN = (0.45, 0.2, 0.5)
URCHIN_TIP = (0.95, 0.75, 0.95)


def screw(b: Builder) -> None:
    """Schraube, leicht schräg, Mittelpunkt im Ursprung (ca. 0.6 m hoch)."""
    tilt = (0, 25, 0)
    b.cone((0.06, 0, 0.15), 0.26, 0.26, 0.12, BRASS, rot=tilt, seg=6, smooth=False)
    b.box((0.09, 0, 0.215), (0.36, 0.07, 0.05), SLOT, rot=tilt)
    b.cone((-0.05, 0, -0.12), 0.1, 0.02, 0.42, lambda p: BRASS_DARK if int((p.z + 1.0) * 14) % 2 else BRASS, rot=tilt, seg=6)


def gear(b: Builder) -> None:
    """Goldenes Zahnrad, stehend (Fläche zeigt nach vorn), Durchmesser ca. 1.3 m, Mittelpunkt im Ursprung."""
    b.cone((0, 0, 0), 0.5, 0.5, 0.22, GOLD, rot=(90, 0, 0), seg=12, smooth=False)
    b.cone((0, 0, 0), 0.22, 0.22, 0.3, GOLD_DARK, rot=(90, 0, 0), seg=8, smooth=False)
    for i in range(10):
        a = i * math.tau / 10
        b.box((0.56 * math.cos(a), 0, 0.56 * math.sin(a)), (0.2, 0.2, 0.18), GOLD, rot=(0, -math.degrees(a), 0))


def oil_can(b: Builder) -> None:
    """Leere Öldose (blau, mit Ausguss), Boden im Ursprung, ca. 0.8 m hoch."""
    b.cone((0, 0, 0.3), 0.3, 0.3, 0.6, lambda p: RED if abs(p.z - 0.3) < 0.1 else OIL, seg=10)
    b.cone((0, 0, 0.66), 0.3, 0.08, 0.14, OIL_DARK, seg=10)
    b.cone((0.12, 0, 0.83), 0.04, 0.025, 0.32, BRASS, rot=(0, 35, 0), seg=6)
    b.box((-0.24, 0, 0.62), (0.06, 0.06, 0.3), OIL_DARK, rot=(0, -30, 0))


def clock_key(b: Builder) -> None:
    """Uhrwerk-Schlüssel zum Aufziehen, stehend, Mittelpunkt im Ursprung."""
    b.cone((0, 0, -0.2), 0.06, 0.06, 0.5, BRASS, seg=6)
    for s in (-1, 1):
        b.sphere((0.22 * s, 0, 0.17), 0.2, BRASS, scale=(1.0, 0.35, 0.8), seg=8, rings=5)
    b.sphere((0, 0, 0.12), 0.08, BRASS_DARK, seg=6, rings=4)
    b.box((0, 0, -0.42), (0.16, 0.05, 0.12), BRASS_DARK)


def sea_urchin(b: Builder) -> None:
    """Seeigel (Gefahr), Boden im Ursprung, Durchmesser ca. 0.9 m."""
    b.sphere((0, 0, 0.32), 0.32, URCHIN, scale=(1, 1, 0.85), seg=8, rings=5)
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(16):
        z = 1 - (i + 0.5) / 16 * 1.4
        r = math.sqrt(max(0.0, 1 - z * z))
        d = (r * math.cos(i * golden), r * math.sin(i * golden), z)
        tilt = (math.degrees(math.acos(max(-1.0, min(1.0, d[2])))), 0, math.degrees(math.atan2(d[0], -d[1])))
        b.cone((d[0] * 0.48, d[1] * 0.48, 0.32 + d[2] * 0.42), 0.06, 0.0, 0.34,
               lambda p: URCHIN_TIP if (p.z - 0.32) * d[2] > 0.5 * abs(d[2]) else URCHIN, rot=tilt, seg=4, smooth=False)


def breakable_rock(b: Builder) -> None:
    """Rissiger Felsen für die Ramm-Faust (ca. 2 m), helle Risse zeigen: der geht kaputt."""
    rock = (0.66, 0.58, 0.55)
    crack = (0.98, 0.85, 0.55)
    b.sphere((0, 0, 0.9), 1.05, lambda p: crack if abs(p.x * 0.8 + p.z * 0.3 - 0.35) < 0.09 or abs(p.y + p.x * 0.5) < 0.07 else rock,
             scale=(1.0, 0.9, 0.95), seg=9, rings=7, jitter=0.1, smooth=False)


ITEMS = {"breakable_rock": breakable_rock, "screw": screw, "gear": gear, "oil_can": oil_can, "clock_key": clock_key, "sea_urchin": sea_urchin}


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "collectibles"), exist_ok=True)
    for name, fn in ITEMS.items():
        reset_scene()
        b = Builder()
        fn(b)
        obj = b.to_object(name)
        print(f"ITEM {name:12s} {triangles(obj):4d} Dreiecke")
        export_glb(os.path.join(ROOT, "assets", "models", "collectibles", name + ".glb"))


if __name__ == "__main__":
    main()
