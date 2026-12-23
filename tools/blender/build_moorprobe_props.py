"""Bauten und Rätsel-Objekte der Moorprobe (M0).
Ortsfeste Bauten (Stege, Hütten, Becken) werden in Welt-Koordinaten gebaut (Godot x, y, z -> Blender x, -z, y),
Rätsel-Objekte lokal (Boden im Ursprung, Vorderseite +Y = Godot -Z). Bewegliche Teile sind eigene Objekte
mit eigenem Drehpunkt; Kollision "<name>-colonly".  ->  assets/models/moorprobe/<name>.glb"""
import math
import os
import sys

import bpy  # noqa: F401

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "levelgen", "moorprobe"))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402
import mp_layout as L  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "models", "moorprobe")
PLANK, PLANK2, POST, THATCH, THATCH2 = (0.66, 0.47, 0.28), (0.56, 0.39, 0.23), (0.4, 0.28, 0.17), (0.8, 0.66, 0.36), (0.7, 0.56, 0.3)
WALL, WALL2, STONE, STONE2, MOSS = (0.86, 0.78, 0.6), (0.76, 0.66, 0.5), (0.6, 0.62, 0.6), (0.5, 0.52, 0.52), (0.38, 0.58, 0.28)
BRASS, BRASS2, IRON, IRON2, CREAM = (0.95, 0.72, 0.3), (0.78, 0.55, 0.22), (0.36, 0.37, 0.42), (0.27, 0.28, 0.32), (0.98, 0.94, 0.82)
RED, GREEN, BLUE, GLOW, BLACK = (0.92, 0.25, 0.2), (0.3, 0.78, 0.3), (0.28, 0.5, 0.95), (0.75, 1.0, 0.5), (0.12, 0.1, 0.1)
SUN, NOON, DUSK, NIGHT = (1.0, 0.82, 0.25), (0.98, 0.98, 0.95), (1.0, 0.5, 0.2), (0.25, 0.3, 0.75)
MUD, MUD2, BARK, BARK2, LEAF, LEAF2 = (0.36, 0.27, 0.17), (0.3, 0.22, 0.14), (0.42, 0.3, 0.18), (0.34, 0.24, 0.15), (0.26, 0.55, 0.26), (0.36, 0.66, 0.3)
CAP, CAP2, FEATHER, BELLY = (0.55, 1.0, 0.75), (0.35, 0.85, 0.95), (0.62, 0.42, 0.25), (0.95, 0.85, 0.65)


def P(x, y, z):
    """Godot-Weltpunkt -> Blender."""
    return (x, -z, y)


def save(name, objs):
    """objs: {objektname: (Builder, Ort)}; Ort = Drehpunkt in Blender-Koordinaten."""
    reset_scene()
    tri = 0
    for oname, (b, loc) in objs.items():
        if b.parts == 0:
            continue
        o = b.to_object(oname)
        if loc:
            o.data.transform(__import__("mathutils").Matrix.Translation((-loc[0], -loc[1], -loc[2])))
            o.location = loc
        if "colonly" not in oname:
            tri += triangles(o)
    os.makedirs(OUT, exist_ok=True)
    export_glb(os.path.join(OUT, name + ".glb"))
    print(f"{name}: {tri} Dreiecke")


# ------------------------------------------------------------------ Welt-Bauten
def deck(v, c, x0, x1, z0, z1, y=L.DECK_Y, along_x=True, stilts=True):
    """Steg aus Planken (Farbwechsel) mit Pfählen bis zum Moorgrund; Kollision als eine Kiste."""
    length = (x1 - x0) if along_x else (z1 - z0)
    n = max(1, int(length / 1.2))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        if along_x:
            pos, size = P(x0 + (a + b) / 2 * (x1 - x0), y - 0.15, (z0 + z1) / 2), (((b - a) * (x1 - x0)) - 0.06, z1 - z0, 0.3)
        else:
            pos, size = P((x0 + x1) / 2, y - 0.15, z0 + (a + b) / 2 * (z1 - z0)), (x1 - x0, ((b - a) * (z1 - z0)) - 0.06, 0.3)
        v.box(pos, size, PLANK if i % 2 else PLANK2)
    c.box(P((x0 + x1) / 2, y - 0.15, (z0 + z1) / 2), (x1 - x0, z1 - z0, 0.3), None)
    if stilts:
        for xx in frange(x0 + 0.4, x1 - 0.4, 4.0):
            for zz in frange(z0 + 0.4, z1 - 0.4, 4.0):
                v.cone(P(xx, (y + L.MOOR_FLOOR) / 2 - 0.3, zz), 0.16, 0.14, y - L.MOOR_FLOOR, POST, seg=5)


def frange(a, b, step):
    n = max(1, int(round((b - a) / step)))
    return [a + (b - a) * i / n for i in range(n + 1)]


def hut(v, c, x, z, w=4.2, d=3.6, h=2.8, roof=THATCH, yaw=0.0):
    y = L.DECK_Y
    v.box(P(x, y + h / 2, z), (w, d, h), lambda p: WALL if p.z % 1.2 < 0.6 else WALL2)
    v.box(P(x, y + 1.0, z + d / 2 + 0.01), (0.9, 0.05, 1.9), POST)       # Tür (Südseite)
    v.box(P(x + w / 4, y + 1.7, z + d / 2 + 0.01), (0.7, 0.05, 0.6), (0.4, 0.6, 0.85))
    v.cone(P(x, y + h + 1.0, z), max(w, d) * 0.85, 0.15, 2.0, roof, seg=4, rot=(0, 0, 45))
    c.box(P(x, y + h / 2, z), (w, d, h), None)
    c.cone(P(x, y + h + 1.0, z), max(w, d) * 0.85, 0.15, 2.0, None, seg=4, rot=(0, 0, 45))


def ausguck(v, c):
    """Schlammpfad (Ebbe) und Ausguck: Sockel mit Ranken, drei Plattformen auf Pfählen, oben Fahnenmast."""
    pts = L.MUD_PATH
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        length = math.hypot(x1 - x0, z1 - z0) + 1.2
        yaw = math.degrees(math.atan2(-(z1 - z0), x1 - x0))
        pos = P((x0 + x1) / 2, (L.MUD_TOP + L.MOOR_FLOOR) / 2, (z0 + z1) / 2)
        size = (length, 2.4, L.MUD_TOP - L.MOOR_FLOOR)
        v.box(pos, size, lambda p: MUD if (p.x + p.y) % 1.4 < 0.7 else MUD2, rot=(0, 0, yaw))
        c.box(pos, size, None, rot=(0, 0, yaw))
    for i, (x, z, top) in enumerate(L.AUSGUCK):
        if i == 0:   # massiver Sockel aus Brettern, an der Westseite wachsen Ranken
            h = top - L.MOOR_FLOOR
            v.box(P(x, L.MOOR_FLOOR + h / 2, z), (2.6, 2.6, h), lambda p: PLANK if int(p.z / 0.6) % 2 else PLANK2)
            c.box(P(x, L.MOOR_FLOOR + h / 2, z), (2.6, 2.6, h), None)
            continue
        v.box(P(x, top - 0.2, z), (2.6, 2.6, 0.4), lambda p: PLANK if int((p.x + p.y) / 0.5) % 2 else PLANK2)
        c.box(P(x, top - 0.2, z), (2.6, 2.6, 0.4), None)
        for dx, dz in ((-1.1, -1.1), (1.1, -1.1), (-1.1, 1.1), (1.1, 1.1)):
            v.cone(P(x + dx, (top + L.MOOR_FLOOR) / 2 - 0.2, z + dz), 0.13, 0.11, top - L.MOOR_FLOOR - 0.4, POST, seg=5)
    x, z, top = L.AUSGUCK[-1]
    v.cone(P(x + 1.0, top + 1.6, z + 1.0), 0.07, 0.07, 3.2, POST, seg=5)          # Fahnenmast
    v.box(P(x + 1.5, top + 2.8, z + 1.0), (0.9, 0.04, 0.6), RED)
    tx, tz = L.DORF_TARGET   # Pfahl der Übungs-Zielscheibe
    v.cone(P(tx, (L.MOOR_FLOOR + 6.2) / 2, tz), 0.16, 0.14, 6.2 - L.MOOR_FLOOR, POST, seg=6)


def village():
    v, c = Builder(3), Builder(4)
    D = L.DECK_Y
    deck(v, c, -14, 14, 29, 45, along_x=False)
    deck(v, c, -44, -14, 29, 31.5)
    deck(v, c, -44, -40, 31.5, 37, along_x=False)
    for (x0, x1, z0, z1, ax) in L.NORTH_DECKS:
        deck(v, c, x0, x1, z0, z1, along_x=ax)
    deck(v, c, -34.4, -1.2, 9, 11)
    deck(v, c, -36.0, -34.0, 0.2, 9, along_x=False)
    deck(v, c, -9.2, -6.8, 21.5, 29, along_x=False)
    deck(v, c, 14, 31, 32, 34.2)
    deck(v, c, 29, 31.2, -8.6, 32, along_x=False)
    for (x, z, roof) in ((8, 41, THATCH), (-5, 42, THATCH2), (10, 33.5, THATCH2)):
        hut(v, c, x, z, roof=roof)
    fx, fz = L.FISHER_ISLAND   # Fischerhütte: kleiner Schuppen mit Netzen
    v.box(P(fx + 3.2, D + 1.0, fz - 2.6), (2.2, 2.0, 2.0), lambda p: WALL2 if p.z % 1.0 < 0.5 else WALL)
    v.cone(P(fx + 3.2, D + 2.6, fz - 2.6), 1.9, 0.1, 1.2, THATCH2, seg=4, rot=(0, 0, 45))
    c.box(P(fx + 3.2, D + 1.0, fz - 2.6), (2.2, 2.0, 2.0), None)
    for k in range(3):
        v.box(P(fx - 3.0 + k * 0.7, D + 0.9, fz - 3.9), (0.08, 0.05, 1.8), POST)
    ausguck(v, c)
    ux, uz = L.UHRMACHER   # Uhrmacherhaus: zwei Stockwerke, flaches Dach mit Uhr
    hgt = L.UHRMACHER_ROOF - D
    v.box(P(ux, D + hgt / 2, uz), (5.0, 5.0, hgt), lambda p: WALL if int(p.z / 1.5) % 2 else WALL2)
    v.box(P(ux, L.UHRMACHER_ROOF - 0.15, uz), (5.6, 5.6, 0.3), PLANK2)
    v.box(P(ux, D + 1.0, uz + 2.51), (1.0, 0.05, 2.0), POST)
    for (dx, dy) in ((-1.4, 2.2), (1.4, 2.2), (-1.4, 4.6), (1.4, 4.6)):
        v.box(P(ux + dx, D + dy, uz + 2.51), (0.8, 0.05, 0.8), (0.4, 0.6, 0.85))
    c.box(P(ux, D + hgt / 2, uz), (5.6, 5.6, hgt), None)
    for (x, z) in ((-24.2, 41), (-4, 29.4), (12, 44.6)):   # Laternenpfähle
        v.cone(P(x, D + 1.3, z), 0.1, 0.1, 2.6, POST, seg=5)
        v.box(P(x, D + 2.7, z), (0.35, 0.35, 0.45), (1.0, 0.85, 0.45))
    save("village", {"village": (v, None), "village-colonly": (c, None)})


def basins():
    v, c = Builder(5), Builder(6)
    x0, x1 = L.BASIN_X
    t, fl, rim = L.WALL_T, L.BASIN_FLOOR, L.BASIN_RIM
    h = rim - fl
    za, zc = L.BASIN_Z["A"], L.BASIN_Z["C"]
    walls = [(x0, x1 + t, za[0] - t, za[0]), (x0, x1 + t, L.BASIN_Z["B"][0] - t, L.BASIN_Z["B"][0]),
             (x0, x1 + t, zc[0] - t, zc[0]), (x0, x1 + t, zc[1], zc[1] + t), (x1, x1 + t, za[0] - t, zc[1] + t)]
    col = lambda p: (STONE if int((p.z + 10) / 1.1) % 2 else STONE2) if p.z < 1.0 else (MOSS if p.z > rim - 0.5 else STONE)  # noqa: E731
    for (a, b, za0, zb) in walls:
        v.box(P((a + b) / 2, fl + h / 2, (za0 + zb) / 2), (b - a, zb - za0, h), col)
        c.box(P((a + b) / 2, fl + h / 2, (za0 + zb) / 2), (b - a, zb - za0, h), None)
        v.box(P((a + b) / 2, rim + 0.08, (za0 + zb) / 2), (max(b - a, 1.4), max(zb - za0, 1.4), 0.16), PLANK)
        c.box(P((a + b) / 2, rim + 0.08, (za0 + zb) / 2), (max(b - a, 1.4), max(zb - za0, 1.4), 0.16), None)
    for name, (za0, zb) in L.BASIN_Z.items():   # Bodenplatten und Reste alter Möbel
        v.box(P((x0 + x1) / 2, fl - 0.1, (za0 + zb) / 2), (x1 - x0, zb - za0, 0.2), (0.55, 0.5, 0.42))
        v.box(P(x0 + 2.0, fl + 0.5, za0 + 2.0), (1.4, 1.0, 1.0), PLANK2)
    save("basins", {"basins": (v, None), "basins-colonly": (c, None)})


def mangrove():
    v, c = Builder(7), Builder(8)
    v.cone((0, 0, 4.0), 0.45, 0.32, 6.0, BARK, seg=6)
    for i in range(5):
        a = i * math.tau / 5
        v.cone((1.2 * math.cos(a), 1.2 * math.sin(a), 1.0), 0.14, 0.2, 2.6, BARK2, seg=5, rot=(30 * math.sin(a), -30 * math.cos(a), 0))
    for (x, y, z, r) in ((0, 0, 7.6, 2.4), (1.6, 0.6, 7.0, 1.7), (-1.4, -0.8, 7.1, 1.8), (0.3, -1.6, 6.8, 1.5)):
        v.sphere((x, y, z), r, LEAF if (x + y) > 0 else LEAF2, seg=7, rings=5, scale=(1, 1, 0.6), smooth=False)
    c.cone((0, 0, 3.5), 0.45, 0.45, 7.0, None, seg=6)
    save("mangrove", {"mangrove": (v, None), "mangrove-colonly": (c, None)})


# ------------------------------------------------------------------ Rätsel-Objekte
def clock_crank():
    b, hand = Builder(11), Builder(12)
    b.cone((0, 0, 0.7), 0.14, 0.11, 1.4, POST, seg=6)
    b.cone((0, 0.0, 1.55), 0.5, 0.5, 0.12, BRASS, rot=(90, 0, 0), seg=12)
    b.cone((0, 0.07, 1.55), 0.42, 0.42, 0.04, CREAM, rot=(90, 0, 0), seg=12)
    for i, col in enumerate((SUN, NOON, DUSK, NIGHT)):   # Viertel: Morgen oben, dann im Uhrzeigersinn
        a = math.pi / 2 + i * math.pi / 2   # von vorn gesehen im Uhrzeigersinn
        b.sphere((0.3 * math.cos(a), 0.1, 1.55 + 0.3 * math.sin(a)), 0.08, col, seg=6, rings=4)
    b.box((0.55, 0, 1.55), (0.3, 0.08, 0.08), IRON)
    b.cone((0.72, -0.15, 1.55), 0.06, 0.06, 0.3, PLANK, rot=(90, 0, 0), seg=5)
    hand.box((0, 0.13, 1.55 + 0.14), (0.06, 0.03, 0.3), BLACK)
    hand.sphere((0, 0.13, 1.55), 0.05, BRASS2, seg=6, rings=4)
    save("clock_crank", {"Base": (b, None), "Hand": (hand, (0, 0.13, 1.55))})


def pump():
    b, w = Builder(13), Builder(14)
    b.cone((0, 0, 0.5), 0.35, 0.35, 1.0, IRON, seg=8)
    b.cone((0, 0, 1.05), 0.38, 0.2, 0.15, IRON2, seg=8)
    b.box((0, 0.5, 0.3), (0.25, 0.8, 0.25), BRASS2)
    b.box((0, -0.5, 0.3), (0.25, 0.8, 0.25), BRASS2)
    w.cone((0.45, 0, 0.75), 0.42, 0.42, 0.08, BRASS, rot=(0, 90, 0), seg=10)
    for i in range(4):
        w.box((0.5, 0, 0.75), (0.06, 0.06, 0.8), IRON2, rot=(i * 45, 0, 0))
    save("pump", {"Base": (b, None), "Wheel": (w, (0.45, 0, 0.75))})


def lever(name="lever", color=RED):
    b, h = Builder(15), Builder(16)
    b.box((0, 0, 0.15), (0.6, 0.4, 0.3), IRON)
    h.cone((0, 0.0, 0.75), 0.05, 0.05, 0.9, IRON2, seg=5)
    h.sphere((0, 0.0, 1.2), 0.12, color, seg=7, rings=5)
    save(name, {"Base": (b, None), "Handle": (h, (0, 0, 0.3))})


def dial(name, color):
    b, w = Builder(17), Builder(18)
    b.box((0, -0.05, 0), (0.5, 0.1, 0.5), IRON)
    for i in range(12):
        a = math.pi / 2 + i * math.tau / 12
        b.box((0.21 * math.cos(a), 0.02, 0.21 * math.sin(a)), (0.03 if i else 0.06, 0.03, 0.06 if i else 0.09), RED if i == 0 else CREAM)
    w.cone((0, 0.06, 0), 0.15, 0.15, 0.08, color, rot=(90, 0, 0), seg=10)
    w.box((0, 0.11, 0.09), (0.04, 0.03, 0.14), CREAM)
    save(name, {"Base": (b, None), "Wheel": (w, (0, 0.06, 0))})


def clock_face(name, rim):
    b = Builder(19)
    b.cone((0, 0, 0), 0.9, 0.9, 0.12, rim, rot=(90, 0, 0), seg=16)
    b.cone((0, 0.05, 0), 0.78, 0.78, 0.04, CREAM, rot=(90, 0, 0), seg=16)
    for i in range(12):
        a = math.pi / 2 + i * math.tau / 12
        b.box((0.66 * math.cos(a), 0.08, 0.66 * math.sin(a)), (0.05 if i % 3 else 0.09, 0.02, 0.12 if i % 3 else 0.18), BLACK if i else RED)
    b.box((0, 0.1, 0.3), (0.05, 0.02, 0.6), (0.4, 0.4, 0.45))   # Minutenzeiger fest auf 12
    save(name, {"Face": (b, None)})


def hand(name, color):
    h = Builder(20)
    h.box((0, 0.13, 0.22), (0.12, 0.03, 0.45), color)
    h.cone((0, 0.13, 0.5), 0.1, 0.0, 0.15, color, seg=4)
    h.sphere((0, 0.13, 0), 0.07, color, seg=6, rings=4)
    save(name, {"Hand": (h, None)})


def tresor():
    b, c, d = Builder(21), Builder(22), Builder(23)
    b.box((0, 0, 1.1), (2.0, 1.4, 2.2), lambda p: IRON if p.z > 0.25 else IRON2, bevel=0.1)
    b.box((0, 0.71, 1.1), (1.6, 0.02, 1.8), BLACK)
    for x in (-0.8, 0.8):
        b.box((x, 0, 0.1), (0.3, 1.2, 0.2), IRON2)
    c.box((0, 0, 1.1), (2.0, 1.4, 2.2), None)
    d.box((0, 0.76, 1.1), (1.5, 0.12, 1.7), BRASS2, bevel=0.04)
    d.cone((0.55, 0.85, 1.1), 0.12, 0.12, 0.1, BRASS, rot=(90, 0, 0), seg=8)
    save("tresor", {"Body": (b, None), "Body-colonly": (c, None)})
    reset_scene()
    save("tresor_door", {"Door": (d, None)})


def hemmung():
    b = Builder(24)
    b.cone((0, 0, 0.5), 0.42, 0.42, 0.1, BRASS, rot=(90, 0, 0), seg=14)
    for i in range(14):
        a = i * math.tau / 14
        b.box((0.47 * math.cos(a), 0, 0.5 + 0.47 * math.sin(a)), (0.12, 0.1, 0.1), BRASS2, rot=(0, -math.degrees(a), 0))
    b.box((0, -0.12, 0.95), (0.8, 0.08, 0.1), IRON)
    for x in (-0.38, 0.38):
        b.box((x, -0.12, 0.82), (0.08, 0.08, 0.3), IRON)
    b.cone((0, 0, 0.5), 0.08, 0.08, 0.3, IRON2, rot=(90, 0, 0), seg=6)
    save("hemmung", {"Hemmung": (b, None)})


def socket():
    b = Builder(25)
    b.cone((0, 0, 0.55), 0.35, 0.28, 1.1, IRON, seg=8)
    for x in (-0.45, 0.45):
        b.box((x, 0, 1.3), (0.1, 0.3, 0.5), BRASS2)
    save("socket", {"Socket": (b, None)})


def grille():
    b, c = Builder(26), Builder(27)
    for i in range(7):
        b.cone((0, -1.35 + i * 0.45, 1.35), 0.05, 0.05, 2.7, IRON, seg=5)
    for z in (0.15, 1.35, 2.55):
        b.box((0, 0, z), (0.1, 3.0, 0.1), IRON2)
    c.box((0, 0, 1.35), (0.3, 3.0, 2.7), None)
    save("grille", {"Grille": (b, None), "Grille-colonly": (c, None)})


def mud_lid():
    b = Builder(28)
    b.sphere((0, 0, 0.12), 1.3, MUD, scale=(1, 1, 0.22), seg=10, rings=5, smooth=False, jitter=0.05)
    for (x, y) in ((0.6, 0.3), (-0.5, -0.4), (0.1, -0.7)):
        b.sphere((x, y, 0.3), 0.25, MUD2, scale=(1, 1, 0.5), seg=6, rings=4)
    save("mud_lid", {"Lid": (b, None)})


def cuckoo():
    bird, door, dc = Builder(29), Builder(30), Builder(31)
    bird.sphere((0, 0, 0.3), 0.3, FEATHER, seg=8, rings=6)
    bird.sphere((0, 0.25, 0.55), 0.2, FEATHER, seg=8, rings=6)
    bird.cone((0, 0.47, 0.55), 0.07, 0.0, 0.18, BRASS, rot=(-90, 0, 0), seg=5)
    bird.box((0, -0.35, 0.3), (0.1, 0.3, 0.05), IRON2)
    door.box((0, 0, 1.45), (2.4, 0.35, 2.9), lambda p: PLANK if int((p.x + 2) / 0.4) % 2 else PLANK2)
    door.cone((0, 0.2, 1.6), 0.3, 0.3, 0.05, BRASS, rot=(90, 0, 0), seg=8)
    dc.box((0, 0, 1.45), (2.4, 0.35, 2.9), None)
    save("cuckoo_bird", {"Bird": (bird, None)})
    save("cuckoo_door", {"Door": (door, None), "Door-colonly": (dc, None)})


def fungus():
    b, c = Builder(32), Builder(33)
    b.cone((0, 0, -0.35), 0.16, 0.2, 0.7, CREAM, seg=6)
    b.sphere((0, 0, 0.0), 0.95, CAP, scale=(1, 1, 0.3), seg=10, rings=5, smooth=False)
    for i in range(4):
        a = i * math.tau / 4 + 0.4
        b.sphere((0.5 * math.cos(a), 0.5 * math.sin(a), 0.2), 0.13, CAP2, seg=5, rings=3)
    c.cone((0, 0, -0.05), 0.95, 0.95, 0.3, None, seg=8)
    save("fungus", {"Fungus": (b, None), "Fungus-colonly": (c, None)})


def rot_arm():
    b = Builder(34)
    b.cone((0, 0, 0.0), 0.55, 0.55, 0.3, BRASS2, seg=10)
    b.box(((L.ARM_LEN + 0.5) / 2, 0, 0.05), (L.ARM_LEN - 0.5, 1.5, 0.2), lambda p: PLANK if int(p.x / 0.6) % 2 else PLANK2)
    b.box((L.ARM_LEN - 0.1, 0, 0.2), (0.2, 1.5, 0.12), BRASS)
    save("rot_arm", {"Arm": (b, None)})   # Kollision sitzt am Rotator selbst (Rusty fährt mit)


def axle():
    b = Builder(36)
    b.cone((0, 0, 4.0), 0.35, 0.35, 8.6, IRON, seg=8)
    for z in (0.6, 3.0, 5.5, 8.0):
        b.cone((0, 0, z), 0.9, 0.9, 0.2, BRASS2, seg=12)
    save("axle", {"Axle": (b, None)})


def duct():
    """Pip-Röhre: quadratisches Messingrohr (innen 0.7 m), läuft entlang -X in die Nische."""
    b, c = Builder(37), Builder(38)
    x0, x1 = L.DUCT[0][0], L.DUCT[1][0] + 1.6
    ln, mx = x1 - x0, (x0 + x1) / 2 - L.DUCT[0][0]
    for (dy, dz, sy, sz) in ((0.125, 0, 0.25, 1.2), (1.075, 0, 0.25, 1.2), (0.6, 0.475, 0.7, 0.25), (0.6, -0.475, 0.7, 0.25)):
        b.box((mx, dz, dy), (ln, sz, sy), BRASS if dy > 1 else BRASS2)
        c.box((mx, dz, dy), (ln, sz, sy), None)
    b.cone((ln - 0.05, 0, 0.6), 0.85, 0.85, 0.2, BRASS, rot=(0, 90, 0), seg=4)
    save("duct", {"Duct": (b, None), "Duct-colonly": (c, None)})


def pip():
    b = Builder(39)
    b.sphere((0, 0, 0.2), 0.17, FEATHER, scale=(1, 1.15, 1), seg=8, rings=6)
    b.sphere((0, 0.04, 0.17), 0.12, BELLY, seg=6, rings=4)
    b.sphere((0, 0.14, 0.34), 0.11, FEATHER, seg=8, rings=6)
    b.cone((0, 0.26, 0.33), 0.04, 0.0, 0.09, BRASS, rot=(-90, 0, 0), seg=5)
    for x in (-0.05, 0.05):
        b.sphere((x, 0.22, 0.38), 0.035, (1, 1, 1), seg=5, rings=3)
        b.sphere((x, 0.25, 0.38), 0.018, BLACK, seg=4, rings=3)
    for x in (-0.16, 0.16):
        b.box((x, -0.02, 0.22), (0.05, 0.2, 0.1), (0.5, 0.33, 0.2))
    b.box((0, -0.2, 0.22), (0.1, 0.16, 0.03), (0.5, 0.33, 0.2))
    for x in (-0.05, 0.05):
        b.box((x, 0.02, 0.03), (0.02, 0.02, 0.08), BRASS2)
    save("pip", {"Pip": (b, None)})


def sign():
    b, c = Builder(40), Builder(41)
    for x in (-0.6, 0.6):
        b.cone((x, 0, 0.8), 0.07, 0.07, 1.6, POST, seg=5)
    b.box((0, 0, 1.4), (1.6, 0.1, 0.9), PLANK)
    for z in (1.6, 1.4, 1.2):
        b.box((0, 0.06, z), (1.2, 0.02, 0.05), POST)
    c.box((0, 0, 1.0), (1.6, 0.2, 2.0), None)
    save("sign", {"Sign": (b, None), "Sign-colonly": (c, None)})


def gate(name="gate", w=3.2, h=3.3, color=IRON):
    b, c = Builder(42), Builder(43)
    b.box((0, 0, h / 2), (0.35, w, h), lambda p: color if int((p.y + 3) / 0.5) % 2 else IRON2)
    for z in (0.4, h - 0.4):
        b.box((0.0, 0, z), (0.45, w, 0.2), BRASS2)
    c.box((0, 0, h / 2), (0.35, w, h), None)
    save(name, {"Gate": (b, None), "Gate-colonly": (c, None)})


def npc_quak():
    """Fischer Quak: Frosch mit Hut und Angel (Vorderseite +Y)."""
    b = Builder(44)
    FROG, FROG2, HAT = (0.45, 0.72, 0.3), (0.85, 0.9, 0.6), (0.85, 0.7, 0.35)
    b.sphere((0, 0, 0.55), 0.5, FROG, scale=(1, 0.9, 0.9), seg=10, rings=7)
    b.sphere((0, 0.18, 0.45), 0.36, FROG2, scale=(1, 0.7, 0.9), seg=8, rings=6)
    b.sphere((0, 0.05, 1.05), 0.38, FROG, scale=(1.15, 1, 0.8), seg=10, rings=7)
    b.cone((0, 0.0, 1.42), 0.55, 0.55, 0.06, HAT, seg=12)
    b.cone((0, 0.0, 1.55), 0.28, 0.24, 0.26, HAT, seg=10)
    for x in (-0.3, 0.3):
        b.sphere((x, 0.15, 0.08), 0.2, FROG, scale=(1, 1.6, 0.5), seg=7, rings=4)
    b.cone((0.45, 0.2, 1.1), 0.03, 0.02, 2.2, POST, rot=(-35, 0, 0), seg=5)
    b.box((0, 0.4, 1.0), (0.3, 0.05, 0.06), (0.8, 0.3, 0.3))
    save("npc_quak", {"Quak": (b, None)})


def npc_motte():
    """Laternenmacherin Motte: Nachtfalter mit Laterne."""
    b = Builder(45)
    FUR, WING, WING2 = (0.62, 0.55, 0.62), (0.78, 0.7, 0.88), (0.6, 0.52, 0.75)
    b.cone((0, 0, 0.6), 0.32, 0.22, 1.2, FUR, seg=8)
    b.sphere((0, 0.02, 1.35), 0.3, FUR, seg=9, rings=6)
    for x in (-1, 1):
        b.sphere((x * 0.55, -0.15, 1.0), 0.45, WING if x > 0 else WING2, scale=(1, 0.15, 1.3), seg=8, rings=5, smooth=False)
        b.cone((x * 0.12, 0.05, 1.75), 0.02, 0.05, 0.4, FUR, rot=(0, x * 25, 0), seg=4)
    b.cone((0.45, 0.35, 0.75), 0.18, 0.18, 0.35, (1.0, 0.85, 0.4), seg=6)
    b.cone((0.45, 0.35, 0.98), 0.2, 0.05, 0.12, IRON, seg=6)
    save("npc_motte", {"Motte": (b, None)})


def tide_gauge():
    """Flutmarken-Pfahl: Bänder auf Ebbe-, Mittag- und Flut-Höhe (Ursprung = Moorboden)."""
    b, c = Builder(46), Builder(47)
    top = L.DECK_Y + 2.2 - L.MOOR_FLOOR
    b.cone((0, 0, top / 2), 0.16, 0.13, top, CREAM, seg=6)
    for lv, col in ((L.MOOR_LEVELS[0], SUN), (L.MOOR_LEVELS[1], NOON), (L.MOOR_LEVELS[2], DUSK)):
        b.cone((0, 0, lv - L.MOOR_FLOOR), 0.22, 0.22, 0.22, col, seg=8)
    b.sphere((0, 0, top + 0.1), 0.2, DUSK, seg=6, rings=4)
    c.cone((0, 0, top / 2), 0.2, 0.2, top, None, seg=6)
    save("tide_gauge", {"Gauge": (b, None), "Gauge-colonly": (c, None)})


def flood_mark():
    """Orange Flutmarke an der Innenwand des Stumpfs (zeigt, wie hoch die Flut steigt)."""
    b = Builder(48)
    b.box((0, 0, 0), (1.6, 0.08, 0.22), DUSK)
    for x in (-0.55, 0.0, 0.55):
        b.cone((x, 0.06, 0.25), 0.1, 0.0, 0.18, DUSK, seg=4)
    save("flood_mark", {"Mark": (b, None)})


def lantern():
    """Leitpunkt: Laterne auf einem Mast, leuchtet (Vertex-Farbe GLOW, Material ohne Licht)."""
    b, g = Builder(40), Builder(41)
    b.cone((0, 0, 1.6), 0.09, 0.07, 3.2, POST, seg=5)
    b.box((0, 0, 3.25), (0.7, 0.7, 0.1), IRON2)
    b.cone((0, 0, 4.25), 0.55, 0.05, 0.5, IRON2, seg=4, rot=(0, 0, 45))
    g.box((0, 0, 3.65), (0.55, 0.55, 0.7), SUN)
    save("lantern", {"Lantern": (b, None), "Glow": (g, None)})


def main():
    for f in (village, basins, mangrove, clock_crank, pump, lever, tresor, hemmung, socket, grille, mud_lid, cuckoo,
              fungus, rot_arm, axle, duct, pip, sign):
        f()
    lever("latch", BRASS)
    for n, col in (("r", RED), ("g", GREEN), ("b", BLUE)):
        dial("dial_" + n, col)
        clock_face("clock_" + n, col)
    hand("hand", BLACK)
    hand("hand_glow", GLOW)
    gate()
    gate("exit_door", 3.4, 3.5, PLANK2)
    clock_face("clock_big", BRASS)
    for f in (npc_quak, npc_motte, tide_gauge, flood_mark, lantern):
        f()


main()
