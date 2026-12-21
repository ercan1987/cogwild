"""Requisiten-Bausteine. Ursprung unten mittig, Vorderseite +Y (in Godot -Z)."""
import math
from kit_palette import *  # noqa: F401,F403


def tree_round(v, c):
    v.cone((0, 0, 1.2), 0.32, 0.2, 2.4, WOOD, seg=7, jitter=0.03)
    v.sphere((0, 0, 3.0), 1.3, LEAF, scale=(1, 1, 0.85), seg=9, rings=6, jitter=0.08)
    v.sphere((0.7, 0.3, 2.5), 0.8, LEAF_LIGHT, seg=8, rings=5, jitter=0.06)
    v.sphere((-0.6, -0.4, 2.6), 0.85, LEAF, seg=8, rings=5, jitter=0.06)
    c.cone((0, 0, 1.2), 0.3, 0.3, 2.4, None, seg=6)


def tree_pine(v, c):
    v.cone((0, 0, 0.6), 0.28, 0.22, 1.2, WOOD_DARK, seg=6)
    for i, (r, z) in enumerate(((1.4, 1.6), (1.1, 2.6), (0.75, 3.5))):
        v.cone((0, 0, z), r, 0.05, 1.5, PINE if i % 2 == 0 else LEAF, seg=8, jitter=0.04)
    c.cone((0, 0, 1.5), 0.3, 0.3, 3.0, None, seg=6)


def mushroom_big(v, c):
    v.cone((0, 0, 0.7), 0.35, 0.28, 1.4, CREAM, seg=8)
    v.sphere((0, 0, 1.45), 1.2, lambda p: MUSH_RED if p.z > 1.5 else CREAM, scale=(1, 1, 0.55), seg=10, rings=6)
    for i in range(5):
        a = i * math.tau / 5
        v.sphere((0.65 * math.cos(a), 0.65 * math.sin(a), 1.95), 0.16, CREAM, scale=(1, 1, 0.5), seg=6, rings=4)
    c.cone((0, 0, 0.7), 0.3, 0.3, 1.4, None, seg=6)
    c.cone((0, 0, 1.75), 1.2, 0.5, 0.6, None, seg=8)


def bush(v, c):
    for (x, y, r) in ((0, 0, 0.7), (0.55, 0.2, 0.5), (-0.5, -0.1, 0.55)):
        v.sphere((x, y, r * 0.8), r, LEAF if r > 0.6 else LEAF_LIGHT, scale=(1, 1, 0.85), seg=8, rings=5, jitter=0.05)
    c.box((0, 0, 0.5), (1.6, 1.0, 1.0), None)


def fence(v, c):
    """2 m Zaunstück entlang X."""
    for x in (-1.0, 0.0, 1.0):
        v.box((x, 0, 0.55), (0.14, 0.14, 1.1), WOOD_DARK, rot=(0, 0, 8 * x), jitter=0.01)
    for z in (0.45, 0.85):
        v.box((0, 0, z), (2.1, 0.06, 0.16), WOOD, rot=(0, 3 * (z - 0.6), 0))
    c.box((0, 0, 0.55), (2.1, 0.2, 1.1), None)


def sign_post(v, c):
    v.box((0, 0, 0.8), (0.12, 0.12, 1.6), WOOD_DARK)
    v.box((0, 0.08, 1.35), (1.2, 0.08, 0.5), WOOD, bevel=0.03, rot=(0, 4, 0))
    c.box((0, 0, 0.8), (0.3, 0.3, 1.6), None)


def rock_small(v, c):
    v.sphere((0, 0, 0.3), 0.5, STONE, scale=(1, 0.85, 0.7), seg=7, rings=5, jitter=0.07, smooth=False)
    c.box((0, 0, 0.3), (0.9, 0.75, 0.6), None)


def rock_large(v, c):
    v.sphere((0, 0, 0.9), 1.5, lambda p: GRASS if p.z > 1.6 else STONE, scale=(1, 0.8, 0.65), seg=8, rings=6, jitter=0.14, smooth=False)
    c.sphere((0, 0, 0.9), 1.45, None, scale=(1, 0.8, 0.65), seg=8, rings=5)


def crate(v, c):
    """1-m-Holzkiste mit Rahmen."""
    v.box((0, 0, 0.5), (1.0, 1.0, 1.0), WOOD, bevel=0.03)
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        v.box((0.47 * sx, 0.47 * sy, 0.5), (0.1, 0.1, 1.04), WOOD_DARK)
    v.box((0, 0.51, 0.5), (0.9, 0.04, 0.12), WOOD_DARK, rot=(0, 45, 0))
    c.box((0, 0, 0.5), (1.0, 1.0, 1.0), None)


def barrel(v, c):
    v.cone((0, 0, 0.55), 0.45, 0.45, 1.1, lambda p: METAL if abs(p.z - 0.55) > 0.38 or abs(p.z - 0.55) < 0.05 else WOOD, seg=10)
    v.cone((0, 0, 0.55), 0.5, 0.5, 0.5, WOOD, seg=10)
    c.cone((0, 0, 0.55), 0.5, 0.5, 1.1, None, seg=8)


def flower_patch(v, c):
    """Rein dekorativ, ohne Kollision."""
    for i in range(7):
        a = i * 2.4
        r = 0.25 + 0.12 * i
        x, y = r * math.cos(a), r * math.sin(a)
        v.box((x, y, 0.15), (0.03, 0.03, 0.3), LEAF)
        v.sphere((x, y, 0.32), 0.09, FLOWERS[i % len(FLOWERS)], scale=(1, 1, 0.6), seg=5, rings=3)


def lamp_post(v, c):
    v.box((0, 0, 1.2), (0.14, 0.14, 2.4), WOOD_DARK)
    v.box((0, 0.3, 2.3), (0.08, 0.6, 0.08), WOOD_DARK)
    v.box((0, 0.6, 2.0), (0.3, 0.3, 0.4), LAMP, bevel=0.03)
    v.cone((0, 0.6, 2.28), 0.26, 0.05, 0.18, METAL, seg=4, rot=(0, 0, 45))
    c.box((0, 0, 1.2), (0.3, 0.3, 2.4), None)


PIECES = {
    "tree_round": tree_round, "tree_pine": tree_pine, "mushroom_big": mushroom_big, "bush": bush,
    "fence": fence, "sign_post": sign_post, "rock_small": rock_small, "rock_large": rock_large,
    "crate": crate, "barrel": barrel, "flower_patch": flower_patch, "lamp_post": lamp_post,
}
