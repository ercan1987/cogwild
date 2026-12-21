"""Baut das Terrain von Klapperklippen 2.0: Grundgelände (Höhen-Gitter) + Felsmassive in Etagen mit
Gesteinsschichten, Graskanten, Höhlen-Durchbrüchen, Simsen und Rampen. Vertex-Farben, flach schattiert,
dazu eine Kollisions-Kopie. Aufruf: python3 tools/blender/build_island.py
-> assets/models/levels/klapperklippen_terrain.glb"""
import math
import os
import sys

import bpy  # noqa: F401
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402
import island_shape as S  # noqa: E402
from island_mesh import Mesher  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXTENT, STEP = 86.0, 2.5
SAND, SAND_WET = (0.96, 0.86, 0.6), (0.82, 0.7, 0.48)
GRASS, GRASS_2 = (0.47, 0.8, 0.3), (0.4, 0.72, 0.27)
PATH = (0.86, 0.72, 0.5)
ROCK, ROCK_2 = (0.78, 0.64, 0.47), (0.64, 0.5, 0.38)
LAKE_BED, CAVE, SEA_BED = (0.42, 0.5, 0.38), (0.55, 0.47, 0.42), (0.74, 0.68, 0.5)


def ground_color(x: float, z: float, h: float, steep: bool) -> tuple:
    reg = S.region(x, z)
    if reg == "arena":
        return SAND
    if reg == "cave" and h < 1.2:
        return CAVE
    if steep:
        return ROCK if int(h / 2.2) % 2 == 0 else ROCK_2
    if reg == "lake" and h < 1.6:
        return LAKE_BED
    if h < -2.0:
        return SEA_BED
    if h < 0.3:
        return SAND_WET
    if h < 1.6 or S.land_factor(x, z) < 0.6:
        return SAND
    if S.on_path(x, z):
        return PATH
    v = math.sin(x * 0.11 + math.cos(z * 0.07) * 2.0) + math.sin(z * 0.13 + x * 0.05)
    return GRASS_2 if v > 0.55 else GRASS


def _covered(x: float, z: float, g: float) -> bool:
    """Gitterzelle liegt komplett unter einem Felsmassiv (spart unsichtbare Dreiecke)."""
    for (_n, p, a, b, _t, _f, _u) in S.pieces():
        if a <= g - 0.3 and b > g + 0.5 and all(S.inside(p, x + dx, z + dz) for dx in (-1.6, 1.6) for dz in (-1.6, 1.6)):
            return True
    return False


def build_ground(m: Mesher, colored: bool) -> None:
    n = int(2 * EXTENT / STEP) + 1
    hs = [[S.base(-EXTENT + i * STEP, -EXTENT + j * STEP) for i in range(n)] for j in range(n)]
    vc = [[(1, 1, 1)] * n for _ in range(n)]
    if colored:  # Farbe pro Gitterpunkt: weiche N64-Verläufe zwischen Sand, Gras, Weg und Fels
        for j in range(n):
            for i in range(n):
                h = hs[j][i]
                nb = [hs[jj][ii] for (jj, ii) in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if 0 <= jj < n and 0 <= ii < n]
                steep = max(abs(h - x) for x in nb) > 1.6
                vc[j][i] = ground_color(-EXTENT + i * STEP, -EXTENT + j * STEP, h, steep)
    for j in range(n - 1):
        for i in range(n - 1):
            x0, z0 = -EXTENT + i * STEP, -EXTENT + j * STEP
            cx, cz = x0 + STEP / 2, z0 + STEP / 2
            corners = [(x0, hs[j][i], z0), (x0, hs[j + 1][i], z0 + STEP), (x0 + STEP, hs[j + 1][i + 1], z0 + STEP), (x0 + STEP, hs[j][i + 1], z0)]
            ccol = [vc[j][i], vc[j + 1][i], vc[j + 1][i + 1], vc[j][i + 1]]
            g = sum(c[1] for c in corners) / 4
            if _covered(cx, cz, g):
                continue
            for (a, b, c) in ((0, 1, 2), (0, 2, 3)):
                m.face([corners[a], corners[b], corners[c]], (1, 1, 1), (0, 1, 0), [ccol[a], ccol[b], ccol[c]])
    # Meeresboden außen herum (wenige große Flächen, im Nebel)
    far, e = 170.0, EXTENT
    col = SEA_BED if colored else (1, 1, 1)
    y = -7.0
    for (ax, az, bx, bz) in [(-far, -far, far, -e), (-far, e, far, far), (-far, -e, -e, e), (e, -e, far, e)]:
        m.face([(ax, y, az), (ax, y, bz), (bx, y, bz), (bx, y, az)], col)


def build(name: str, colored: bool) -> int:
    b = Builder()
    m = Mesher(b, colored)
    build_ground(m, colored)
    for piece in S.pieces():
        m.mesa(piece)
    for r in S.ramp_list():
        m.ramp(r)
    obj = b.to_object(name)
    return triangles(obj)


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "levels"), exist_ok=True)
    reset_scene()
    tris = build("terrain", True)
    build("terrain-colonly", False)
    print("TERRAIN", tris, "Dreiecke")
    export_glb(os.path.join(ROOT, "assets", "models", "levels", "klapperklippen_terrain.glb"))


if __name__ == "__main__":
    main()
