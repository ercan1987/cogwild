"""Modelle für den Mechanik-Werkzeugkasten (Klettern, Kanonen, Sprungpolster, Plattformen, Zerbrechliches, Tiere).
Bewegliche Teile sind eigene Objekte; Kollision "<name>-colonly", wo das Modell selbst begehbar ist.
Aufruf: python3 tools/blender/build_mechanics.py  ->  assets/models/mechanics/<name>.glb"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BARK, BARK_D, PALM, PALM_L = (0.62, 0.45, 0.28), (0.48, 0.33, 0.2), (0.28, 0.66, 0.3), (0.45, 0.8, 0.35)
WOOD, WOOD_D, IRON, RED = (0.66, 0.43, 0.24), (0.46, 0.29, 0.16), (0.42, 0.42, 0.48), (0.9, 0.25, 0.2)
GOLD, STONE, STONE_D, CRACK = (1.0, 0.8, 0.25), (0.72, 0.68, 0.66), (0.55, 0.52, 0.52), (0.98, 0.88, 0.6)
VINE, VINE_L, PINK, SHELL, SHELL_2 = (0.22, 0.55, 0.25), (0.4, 0.72, 0.3), (0.95, 0.55, 0.7), (0.98, 0.78, 0.72), (0.9, 0.5, 0.55)
MUSH, MUSH_D, CREAM, HONEY, CLAY = (0.35, 0.55, 0.95), (0.25, 0.4, 0.8), (0.98, 0.93, 0.8), (1.0, 0.72, 0.15), (0.82, 0.48, 0.3)
CRAB, FISH, FISH_B, GULL, GULL_G, BEAK = (0.95, 0.45, 0.3), (0.3, 0.6, 0.95), (0.98, 0.9, 0.6), (0.97, 0.97, 0.98), (0.62, 0.66, 0.74), (1.0, 0.72, 0.15)


def palm(p, c):
    for i in range(7):  # Stamm aus Ringen, leicht verdickt
        p["palm"].cone((0, 0, 0.5 + i), 0.34 - i * 0.015, 0.3 - i * 0.015, 1.0, BARK if i % 2 else BARK_D, seg=7)
    for i in range(7):
        a = i * math.tau / 7
        p["palm"].box((1.4 * math.cos(a), 1.4 * math.sin(a), 7.0), (2.8, 0.7, 0.08), PALM if i % 2 else PALM_L, rot=(0, -22, math.degrees(a)))
    for i in range(3):
        p["palm"].sphere((0.28 * math.cos(i * 2.1), 0.28 * math.sin(i * 2.1), 6.7), 0.22, (0.45, 0.3, 0.15), seg=6, rings=4)
    c.cone((0, 0, 3.5), 0.34, 0.34, 7.0, None, seg=6)


def climb_pole(p, c):
    p["pole"].cone((0, 0, 3.0), 0.22, 0.2, 6.0, lambda q: RED if int(q.z * 1.2) % 2 else WOOD, seg=8)
    p["pole"].sphere((0, 0, 6.1), 0.3, GOLD, seg=8, rings=5)
    c.cone((0, 0, 3.0), 0.22, 0.22, 6.0, None, seg=6)


def vine_wall(p, c):
    """Ranken-Wand 3 × 6 m, Vorderseite +Y (Godot -Z)."""
    for i in range(6):
        x = -1.25 + i * 0.5
        p["vines"].box((x, 0.05, 3.0), (0.12, 0.1, 6.0), VINE if i % 2 else VINE_L)
    for i in range(18):
        p["vines"].sphere((-1.3 + (i * 0.71) % 2.6, 0.12, 0.3 + i * 0.33), 0.18, VINE_L if i % 3 else PINK, scale=(1, 0.4, 0.7), seg=5, rings=3)


def barrel_cannon(p, c):
    """Fass, Öffnung nach +Z (Blender) = oben; Godot dreht das ganze Fass zum Ziel."""
    b = p["barrel"]
    b.cone((0, 0, 0), 0.85, 0.85, 1.9, lambda q: IRON if abs(q.z) > 0.75 else (GOLD if abs(q.z) < 0.12 else WOOD), seg=12)
    b.cone((0, 0, 0), 0.95, 0.95, 1.0, WOOD_D, seg=12)
    b.cone((0, 0, 0.96), 0.7, 0.7, 0.04, (0.1, 0.08, 0.1), seg=12)
    for i in range(5):
        a = i * math.tau / 5
        b.sphere((0.98 * math.cos(a), 0.98 * math.sin(a), 0), 0.14, RED, seg=5, rings=3)


def bounce_clam(p, c):
    p["base"].sphere((0, 0, 0.25), 1.2, lambda q: SHELL if int(math.atan2(q.y, q.x) * 3) % 2 else SHELL_2, scale=(1, 1, 0.35), seg=12, rings=5)
    p["top"].sphere((0, 0, 0.5), 1.05, (1.0, 0.95, 0.85), scale=(1, 1, 0.18), seg=12, rings=4)
    p["top"].sphere((0, 0.2, 0.62), 0.25, (0.95, 0.95, 1.0), seg=8, rings=5)  # Perle
    c.cone((0, 0, 0.3), 1.2, 1.1, 0.6, None, seg=10)


def bounce_mushroom(p, c):
    p["base"].cone((0, 0, 0.6), 0.35, 0.3, 1.2, CREAM, seg=8)
    p["top"].sphere((0, 0, 1.35), 1.3, lambda q: CREAM if q.z < 1.3 else MUSH, scale=(1, 1, 0.45), seg=12, rings=6)
    for i in range(5):
        a = i * math.tau / 5
        p["top"].sphere((0.75 * math.cos(a), 0.75 * math.sin(a), 1.75), 0.16, CREAM, scale=(1, 1, 0.5), seg=6, rings=3)
    c.cone((0, 0, 0.6), 0.35, 0.35, 1.2, None, seg=6)


def raft(p, c):
    for i in range(5):
        p["raft"].cone((-1.2 + i * 0.6, 0, -0.2), 0.28, 0.28, 3.0, WOOD if i % 2 else WOOD_D, rot=(90, 0, 0), seg=7)
    for y in (-1.0, 1.0):
        p["raft"].box((0, y, 0.12), (3.1, 0.25, 0.08), RED)


def crumble_slab(p, c):
    p["slab"].box((0, 0, -0.3), (3.0, 3.0, 0.6), lambda q: CRACK if abs(q.x - q.y * 0.4) < 0.07 or abs(q.y + 0.8) < 0.05 else STONE, bevel=0.06, jitter=0.03)
    p["slab"].cone((0, 0, -1.0), 1.2, 0.2, 1.0, STONE_D, seg=6, jitter=0.05)


def lily_pad(p, c):
    p["pad"].cone((0, 0, -0.05), 1.6, 1.6, 0.12, (0.3, 0.68, 0.3), seg=12)
    p["pad"].box((0.8, 0, 0.0), (1.6, 0.12, 0.14), (0.4, 0.4, 0.6))  # Kerbe (dunkel = Wasser)
    for i in range(5):
        a = i * math.tau / 5
        p["pad"].sphere((-0.6 + 0.22 * math.cos(a), 0.3 + 0.22 * math.sin(a), 0.2), 0.16, PINK, scale=(1, 1, 0.6), seg=5, rings=3)


def geyser_vent(p, c):
    for i in range(8):
        a = i * math.tau / 8
        p["vent"].sphere((1.0 * math.cos(a), 1.0 * math.sin(a), 0.2), 0.45, STONE if i % 2 else STONE_D, scale=(1, 1, 0.6), seg=6, rings=4, jitter=0.05)
    p["vent"].cone((0, 0, 0.05), 0.65, 0.65, 0.1, (0.3, 0.55, 0.75), seg=10)


def updraft_vent(p, c):
    p["vent"].cone((0, 0, 0.2), 1.6, 1.7, 0.4, STONE, seg=10)
    for i in range(6):
        p["vent"].box((0, 0, 0.42), (3.0, 0.14, 0.06), IRON, rot=(0, 0, i * 30))
    p["vent"].cone((0, 0, 0.45), 0.25, 0.25, 0.1, GOLD, seg=8)
    c.cone((0, 0, 0.2), 1.6, 1.7, 0.45, None, seg=10)


def crate_breakable(p, c):
    p["box"].box((0, 0, 0.5), (1.0, 1.0, 1.0), (0.85, 0.6, 0.32), bevel=0.03)
    for s in (-1, 1):
        p["box"].box((0, 0.51 * s, 0.5), (1.15, 0.04, 0.12), WOOD_D, rot=(0, 45, 0))
        p["box"].box((0, 0.51 * s, 0.5), (1.15, 0.04, 0.12), WOOD_D, rot=(0, -45, 0))
    p["box"].box((0, 0, 1.01), (0.5, 0.5, 0.02), GOLD)


def clay_pot(p, c):
    p["pot"].sphere((0, 0, 0.45), 0.45, lambda q: GOLD if abs(q.z - 0.55) < 0.05 else CLAY, scale=(1, 1, 1.0), seg=10, rings=6)
    p["pot"].cone((0, 0, 0.95), 0.22, 0.28, 0.2, CLAY, seg=10)


def honey_pot(p, c):
    p["pot"].sphere((0, 0, 0.0), 0.3, lambda q: HONEY if q.z > 0.08 else (0.8, 0.5, 0.2), seg=10, rings=6)
    p["pot"].cone((0, 0, 0.32), 0.18, 0.2, 0.1, (0.95, 0.9, 0.8), seg=10)
    p["pot"].box((0, 0.29, -0.02), (0.3, 0.04, 0.18), (0.98, 0.95, 0.85))


def cracked_wall(p, c):
    """Rissige Felswand 4 × 4 × 1 m (Ramm-Faust), Vorderseite +Y."""
    p["wall"].box((0, 0, 2.0), (4.0, 1.0, 4.0), lambda q: CRACK if abs(q.x * 0.7 - (q.z - 2.0)) < 0.12 or abs(q.x + 0.5 * (q.z - 2.0) + 0.4) < 0.1 else STONE,
                  bevel=0.08, jitter=0.04)


def pound_spot(p, c):
    """Stampf-Stelle: Steinplatte mit gelbem Stern."""
    p["mound"].cone((0, 0, 0.05), 1.0, 1.05, 0.1, STONE, seg=12)
    pts = 5
    for i in range(pts):
        a = i * math.tau / pts
        p["mound"].box((0.35 * math.cos(a), 0.35 * math.sin(a), 0.12), (0.7, 0.22, 0.04), GOLD, rot=(0, 0, math.degrees(a)))


def slide_chute(p, c):
    """Sandrutsche: 4 m breit, 12 m lang, fällt um 6 m (ca. 27°) nach +Y (Godot -Z). Oberkante Start bei 6 m."""
    tilt = (-26.6, 0, 0)
    p["chute"].box((0, 0, 3.0), (4.0, 13.4, 0.4), (0.96, 0.84, 0.58), rot=tilt)
    for s in (-1, 1):
        p["chute"].box((2.1 * s, 0, 3.4), (0.3, 13.4, 1.0), (0.86, 0.72, 0.48), rot=tilt)
    c.box((0, 0, 3.0), (4.0, 13.4, 0.4), None, rot=tilt)
    for s in (-1, 1):
        c.box((2.1 * s, 0, 3.4), (0.3, 13.4, 1.0), None, rot=tilt)


def beach_crab(p, c):
    p["body"].sphere((0, 0, 0.18), 0.22, CRAB, scale=(1.3, 1, 0.6), seg=8, rings=5)
    for s in (-1, 1):
        p["body"].sphere((0.3 * s, 0.15, 0.2), 0.08, CRAB, seg=5, rings=3)
        for i in range(2):
            p["body"].cone((0.25 * s, -0.08 + i * 0.12, 0.08), 0.025, 0.02, 0.2, CRAB, rot=(0, -70 * s, 0), seg=4)


def fish(p, c):
    p["body"].sphere((0, 0, 0), 0.3, lambda q: FISH_B if q.z < -0.05 else FISH, scale=(0.5, 1.2, 0.7), seg=8, rings=5)
    p["body"].cone((0, -0.45, 0), 0.22, 0.0, 0.3, FISH, rot=(-90, 0, 0), seg=4, scale=(0.3, 1, 1))


def gull(p, c):
    p["body"].sphere((0, 0, 0), 0.3, GULL, scale=(0.8, 1.4, 0.8), seg=8, rings=5)
    p["body"].sphere((0, 0.4, 0.1), 0.18, GULL, seg=6, rings=4)
    p["body"].cone((0, 0.62, 0.08), 0.07, 0.0, 0.25, BEAK, rot=(-95, 0, 0), seg=5)
    for s, n in ((1, "wing_r"), (-1, "wing_l")):
        p[n].box((0.55 * s, 0, 0.05), (0.85, 0.35, 0.05), lambda q: GULL_G if abs(q.x) > 0.75 else GULL)


FROG, FROG_L, WING_A, WING_B = (0.35, 0.72, 0.3), (0.85, 0.9, 0.55), (1.0, 0.6, 0.15), (0.3, 0.55, 1.0)


def frog(p, c):
    p["body"].sphere((0, 0, 0.2), 0.24, FROG, scale=(1.0, 1.15, 0.72), seg=8, rings=5)
    p["body"].sphere((0, 0.08, 0.14), 0.18, FROG_L, scale=(0.9, 1.0, 0.5), seg=6, rings=4)
    for s in (-1, 1):
        p["body"].sphere((0.22 * s, -0.1, 0.1), 0.1, FROG, scale=(1.0, 1.8, 0.7), seg=6, rings=3)
        p["body"].sphere((0.15 * s, 0.2, 0.06), 0.06, FROG, seg=5, rings=3)


def butterfly(p, c):
    p["body"].cone((0, 0, 0), 0.03, 0.02, 0.3, (0.2, 0.15, 0.12), rot=(-90, 0, 0), seg=4)
    for s, n in ((1, "wing_r"), (-1, "wing_l")):
        p[n].box((0.2 * s, 0.05, 0), (0.36, 0.22, 0.02), WING_A)
        p[n].box((0.16 * s, -0.12, 0), (0.24, 0.16, 0.02), WING_B)


ITEMS = {
    "palm": (palm, ["palm"]), "climb_pole": (climb_pole, ["pole"]), "vine_wall": (vine_wall, ["vines"]),
    "barrel_cannon": (barrel_cannon, ["barrel"]), "bounce_clam": (bounce_clam, ["base", "top"]),
    "bounce_mushroom": (bounce_mushroom, ["base", "top"]), "raft": (raft, ["raft"]), "crumble_slab": (crumble_slab, ["slab"]),
    "lily_pad": (lily_pad, ["pad"]), "geyser_vent": (geyser_vent, ["vent"]), "updraft_vent": (updraft_vent, ["vent"]),
    "crate_breakable": (crate_breakable, ["box"]), "clay_pot": (clay_pot, ["pot"]), "honey_pot": (honey_pot, ["pot"]),
    "cracked_wall": (cracked_wall, ["wall"]), "pound_spot": (pound_spot, ["mound"]), "slide_chute": (slide_chute, ["chute"]),
    "beach_crab": (beach_crab, ["body"]), "fish": (fish, ["body"]), "gull": (gull, ["body", "wing_l", "wing_r"]),
    "frog": (frog, ["body"]), "butterfly": (butterfly, ["body", "wing_l", "wing_r"]),
}


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "mechanics"), exist_ok=True)
    only = sys.argv[1:]
    for name, (fn, names) in ITEMS.items():
        if only and name not in only:
            continue
        reset_scene()
        parts = {n: Builder(seed=len(n) + len(name)) for n in names}
        col = Builder()
        fn(parts, col)
        tris = sum(triangles(b.to_object(n)) for n, b in parts.items())
        if col.parts:
            col.to_object(name + "-colonly")
        print(f"MECHANIK {name:16s} {tris:4d} Dreiecke")
        export_glb(os.path.join(ROOT, "assets", "models", "mechanics", name + ".glb"))


if __name__ == "__main__":
    main()
