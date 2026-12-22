"""Wahrzeichen von Klapperklippen 2.0: Riesenbaum, Hafen-Steg, Pfahlhütte, Hafenkran, Stollen-Rahmen.
Aufruf: python3 tools/blender/build_landmarks3.py  ->  assets/models/landmarks/<name>.glb
Blender: Z oben, Vorderseite +Y (in Godot -Z)."""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from build_landmarks import build_all  # noqa: E402

BARK, BARK_D, FUNGUS, FUNGUS_D = (0.7, 0.5, 0.33), (0.6, 0.42, 0.27), (0.96, 0.7, 0.36), (0.86, 0.52, 0.26)
LEAF, LEAF_2, LEAF_3 = (0.34, 0.7, 0.26), (0.28, 0.6, 0.22), (0.45, 0.8, 0.3)
WOOD, WOOD_D, WOOD_L = (0.6, 0.42, 0.26), (0.4, 0.27, 0.17), (0.74, 0.56, 0.36)
BLUE, WHITE, RED, IRON, ROPE = (0.32, 0.56, 0.86), (0.95, 0.93, 0.86), (0.86, 0.3, 0.22), (0.4, 0.42, 0.46), (0.82, 0.72, 0.5)

# Riesenbaum: Pilz-Simse (Winkel°, Höhe) rund um den Stamm, Baumhaus-Deck oben (gemeinsam mit dem Generator)
TREE_SHELVES = [(0, 2.2), (75, 4.6), (150, 7.0), (225, 9.4), (300, 11.8), (15, 14.2), (90, 16.6)]
TREE_TOP, TREE_R = 20.0, 2.6


def giant_tree(v, c) -> None:
    """Riesenbaum (20 m): Pilz-Simse als Wendelpfad, Baumhaus-Deck auf dem Stamm, Blätterkrone darüber."""
    v.cone((0, 0, TREE_TOP / 2), 3.2, TREE_R, TREE_TOP, lambda p: BARK if int(p.z / 1.6) % 2 else BARK_D, seg=12, jitter=0.12)
    c.cone((0, 0, TREE_TOP / 2), 3.2, TREE_R, TREE_TOP, None, seg=12)
    for i in range(6):  # Wurzeln
        a = math.radians(i * 60 + 20)
        v.cone((3.4 * math.cos(a), 3.4 * math.sin(a), 0.6), 1.4, 0.4, 3.0, BARK_D, rot=(math.degrees(math.sin(a)) * 0.6, -math.degrees(math.cos(a)) * 0.6, 0), seg=6)
    for (deg, h) in TREE_SHELVES:
        a = math.radians(deg)
        r = TREE_R + 1.9
        x, y = r * math.cos(a), r * math.sin(a)
        v.cone((x, y, h - 0.25), 2.3, 2.0, 0.5, lambda p: FUNGUS if p.z > h - 0.2 else FUNGUS_D, seg=10, jitter=0.04)
        c.cone((x, y, h - 0.25), 2.3, 2.0, 0.5, None, seg=10)
        for k in range(3):
            v.sphere((x + 0.9 * math.cos(k * 2.1), y + 0.9 * math.sin(k * 2.1), h + 0.02), 0.22, WHITE, scale=(1, 1, 0.3), seg=6, rings=3)
    # Baumhaus-Deck genau auf dem Stamm (kein Überhang über dem Pilzpfad), Geländer, Dach-Krone darüber
    v.cone((0, 0, TREE_TOP + 0.25), 3.3, 3.3, 0.5, lambda p: WOOD_L if p.z > TREE_TOP + 0.4 else WOOD_D, seg=12)
    c.cone((0, 0, TREE_TOP + 0.25), 3.3, 3.3, 0.5, None, seg=12)
    for i in range(10):
        a = math.radians(i * 36)
        if i in (2, 3):
            continue  # Lücke im Geländer: hier geht es weiter zu den Wolken
        v.box((3.1 * math.cos(a), 3.1 * math.sin(a), TREE_TOP + 0.95), (0.18, 0.18, 0.9), WOOD_D)
    for (x, y, z, r, col) in ((0, 0, 27.0, 6.5, LEAF), (4.5, 2.0, 25.5, 4.2, LEAF_2), (-4.2, 2.6, 26.0, 4.0, LEAF_3),
                              (1.0, -4.6, 25.2, 4.0, LEAF_2), (-2.4, -2.2, 29.5, 3.8, LEAF_3)):
        v.sphere((x, y, z), r, col, scale=(1, 1, 0.62), seg=10, rings=6, jitter=0.25, smooth=False)


def pier(v, c) -> None:
    """Hafen-Steg 4 × 10 m (Oberkante 0, läuft nach +Y), Pfähle bis -5."""
    for i in range(10):
        v.box((0, -4.5 + i, -0.15), (4.0, 0.92, 0.3), WOOD_L if i % 2 else WOOD, jitter=0.02)
    c.box((0, 0, -0.15), (4.0, 10.0, 0.3), None)
    for (x, y) in ((-1.8, -4.6), (1.8, -4.6), (-1.8, 0), (1.8, 0), (-1.8, 4.6), (1.8, 4.6)):
        v.cone((x, y, -2.6), 0.22, 0.2, 5.0, WOOD_D, seg=6)
        v.cone((x, y, 0.35), 0.24, 0.24, 0.7, WOOD_D, seg=6)


def stilt_hut(v, c) -> None:
    """Pfahlhütte (Boden 0, flaches Dach mit Rand auf 3.4 m begehbar), Tür vorn (+Y)."""
    v.box((0, 0, -0.15), (5.0, 5.0, 0.3), WOOD)
    c.box((0, 0, -0.15), (5.0, 5.0, 0.3), None)
    for (x, y) in ((-2.3, -2.3), (2.3, -2.3), (-2.3, 2.3), (2.3, 2.3)):
        v.cone((x, y, -2.6), 0.24, 0.22, 5.0, WOOD_D, seg=6)
    for s in (-1, 1):  # Seitenwände
        v.box((2.1 * s, 0, 1.5), (0.2, 4.4, 3.0), lambda p: BLUE if int(p.z * 2.5) % 2 else WHITE)
        c.box((2.1 * s, 0, 1.5), (0.2, 4.4, 3.0), None)
    v.box((0, -2.1, 1.5), (4.4, 0.2, 3.0), lambda p: BLUE if int(p.z * 2.5) % 2 else WHITE)
    c.box((0, -2.1, 1.5), (4.4, 0.2, 3.0), None)
    for s in (-1, 1):  # Vorderwand mit Türöffnung
        v.box((1.4 * s, 2.1, 1.5), (1.6, 0.2, 3.0), lambda p: BLUE if int(p.z * 2.5) % 2 else WHITE)
        c.box((1.4 * s, 2.1, 1.5), (1.6, 0.2, 3.0), None)
    v.box((0, 2.1, 2.7), (1.2, 0.2, 0.6), WHITE)
    v.box((0, 0, 3.2), (5.2, 5.2, 0.4), RED)
    c.box((0, 0, 3.2), (5.2, 5.2, 0.4), None)
    for s in (-1, 1):
        v.box((2.5 * s, 0, 3.55), (0.2, 5.2, 0.3), WOOD_D)
    v.box((1.4, -1.2, 4.0), (0.7, 0.7, 1.2), WHITE)
    v.cone((-2.15, 1.0, 1.9), 0.4, 0.4, 0.1, (0.95, 0.85, 0.4), rot=(0, 90, 0), seg=8)


def crane(v, c) -> None:
    """Hafenkran: Holzturm 2 × 2 m bis 10 m, Plattform (vorne bündig, für die Leiter), Ausleger 9 m nach vorn (+Y)."""
    for (x, y) in ((-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)):
        v.box((x, y, 5.0), (0.3, 0.3, 10.0), WOOD_D)
    for z in range(1, 10, 2):
        v.box((0, -0.9, z), (1.8, 0.14, 0.14), WOOD, rot=(0, 35 if z % 4 == 1 else -35, 0))
        v.box((0.9, 0, z), (0.14, 1.8, 0.14), WOOD, rot=(35 if z % 4 == 1 else -35, 0, 0))
        v.box((-0.9, 0, z), (0.14, 1.8, 0.14), WOOD, rot=(35 if z % 4 == 1 else -35, 0, 0))
    c.box((0, 0, 5.0), (2.0, 2.0, 10.0), None)
    v.box((0, -0.5, 10.15), (3.0, 3.0, 0.3), WOOD_L)
    c.box((0, -0.5, 10.15), (3.0, 3.0, 0.3), None)
    v.box((0, 5.5, 10.45), (1.1, 9.0, 0.3), WOOD_L)
    c.box((0, 5.5, 10.45), (1.1, 9.0, 0.3), None)
    v.box((0, 2.0, 12.0), (0.25, 0.25, 3.4), WOOD_D)
    v.box((0, 5.5, 12.4), (0.12, 7.2, 0.12), ROPE, rot=(-17, 0, 0))
    v.box((0, 9.6, 8.5), (0.06, 0.06, 4.0), ROPE)
    v.box((0, 9.6, 6.2), (0.5, 0.5, 0.6), IRON)
    for i in range(10):  # Leitersprossen vorne
        v.box((0, 1.05, 0.6 + i), (0.9, 0.1, 0.1), WOOD_L)


def mine_frame(v, c) -> None:
    """Holzrahmen für Höhleneingänge (6 m breit, 4.4 m hoch), mit Laterne."""
    for s in (-1, 1):
        v.box((2.85 * s, 0, 2.2), (0.4, 0.4, 4.4), WOOD_D, jitter=0.03)
        v.box((2.4 * s, 0, 3.8), (0.25, 0.25, 1.3), WOOD, rot=(0, 45 * s, 0))
    v.box((0, 0, 4.25), (6.3, 0.45, 0.4), WOOD, jitter=0.03)
    v.box((1.6, 0.3, 3.7), (0.35, 0.35, 0.5), (1.0, 0.85, 0.4))


STONE, STONE_D, ROOF, BRASS = (0.82, 0.76, 0.66), (0.66, 0.6, 0.52), (0.36, 0.5, 0.82), (0.95, 0.75, 0.3)


def bell_tower(v, c) -> None:
    """Glockenturm (Sockel 5 × 5 × 7 m, Glockenstube mit Boden auf 7.3 m, Dach mit Spitze bis 14 m). Leiter vorne (+Y)."""
    v.box((0, 0, 3.5), (5.0, 5.0, 7.0), lambda p: STONE if int(p.z / 1.2) % 2 else STONE_D, jitter=0.03)
    c.box((0, 0, 3.65), (5.0, 5.0, 7.3), None)
    v.box((0, 0, 7.15), (5.4, 5.4, 0.3), WOOD_L)
    for (x, y) in ((-2.3, -2.3), (2.3, -2.3), (-2.3, 2.3), (2.3, 2.3)):
        v.box((x, y, 8.8), (0.5, 0.5, 3.0), STONE_D)
        c.box((x, y, 8.8), (0.5, 0.5, 3.0), None)
    v.box((0, 0, 10.45), (5.6, 5.6, 0.3), WOOD_D)
    c.box((0, 0, 10.45), (5.6, 5.6, 0.3), None)
    v.cone((0, 0, 12.0), 4.0, 0.15, 3.0, ROOF, seg=4, rot=(0, 0, 45))
    v.cone((0, 0, 14.0), 0.08, 0.08, 1.4, IRON, seg=4)
    v.box((0.35, 0, 14.4), (0.6, 0.05, 0.4), RED)
    v.cone((0, 0, 9.65), 0.95, 0.4, 1.2, BRASS, seg=10)   # Glocke hoch genug, dass Rusty darunter stehen kann
    v.sphere((0, 0, 9.05), 0.2, BRASS, seg=6, rings=3)
    for i in range(7):  # Leitersprossen vorne
        v.box((0, 2.55, 0.5 + i), (1.0, 0.1, 0.1), WOOD_L)
    for s in (-1, 1):
        v.box((0.55 * s, 2.55, 3.6), (0.1, 0.1, 7.2), WOOD_D)


LANDMARKS = {"giant_tree": giant_tree, "pier": pier, "stilt_hut": stilt_hut, "crane": crane, "mine_frame": mine_frame, "bell_tower": bell_tower}

if __name__ == "__main__":
    build_all(LANDMARKS)
