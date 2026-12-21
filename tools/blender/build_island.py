"""Baut das Terrain der Insel Klapperklippen als Höhen-Gitter mit Vertex-Farben + Kollisions-Kopie.
Aufruf: python3 tools/blender/build_island.py  ->  assets/models/levels/klapperklippen_terrain.glb"""
import math
import os
import sys

import bpy  # noqa: F401
import bmesh  # noqa: E402
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from blendkit import Builder, export_glb, reset_scene, triangles  # noqa: E402
import island_shape as S  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SIZE, STEP = 210.0, 2.5
SAND, SAND_WET = (0.96, 0.86, 0.6), (0.82, 0.7, 0.48)
GRASS, GRASS_2 = (0.47, 0.8, 0.3), (0.4, 0.72, 0.27)
ROCK, ROCK_2 = (0.78, 0.64, 0.47), (0.64, 0.5, 0.38)
LAKE_BED, CAVE = (0.42, 0.5, 0.38), (0.5, 0.44, 0.4)


def face_color(c: Vector, n: Vector) -> tuple:
    x, z, h = c.x, -c.y, c.z
    reg = S.region(x, z)
    steep = n.z < 0.72
    if reg == "arena":
        return SAND
    if reg == "cave":
        return CAVE if not steep else ROCK_2
    if steep:
        return ROCK if int(h / 2.2) % 2 == 0 else ROCK_2
    if reg == "lake" and h < 1.6:
        return LAKE_BED
    if h < 0.2:
        return SAND_WET
    if h < 1.75 or S.land_factor(x, z) < 0.6:
        return SAND
    return GRASS if (int(x / 7.0) + int(z / 5.0)) % 3 else GRASS_2


def build(name: str, colored: bool) -> int:
    b = Builder()
    bm = b.bm
    n = int(SIZE / STEP) + 1
    grid = []
    for j in range(n):
        row = []
        for i in range(n):
            x = -SIZE / 2 + i * STEP
            z = -SIZE / 2 + j * STEP
            row.append(bm.verts.new((x, -z, S.height(x, z))))
        grid.append(row)
    for j in range(n - 1):
        for i in range(n - 1):
            a, bb, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            f = bm.faces.new((a, d, c, bb))  # Normale nach oben (Blender-Z)
            f.smooth = False
    bm.normal_update()
    for f in bm.faces:
        col = face_color(f.calc_center_median(), f.normal) if colored else (1, 1, 1)
        for loop in f.loops:
            loop[b.col] = (col[0], col[1], col[2], 1.0)
    _cave_roof(b, colored)
    obj = b.to_object(name)
    return triangles(obj)


def _cave_roof(b: Builder, colored: bool) -> None:
    """Dach der Gezeitenhöhle: Felsblöcke über der Schlucht, oben bündig mit dem Hügel."""
    x = S.CAVE_X0 + 2.0
    while x < S.CAVE_X1 - 1.0:
        top = min(S.height(x, S.CAVE_Z - 4.2), S.height(x, S.CAVE_Z + 4.2))
        if top > 4.8:
            col = ROCK_2 if colored else (1, 1, 1)
            h = top + 0.3 - 4.2
            b.box((x, -S.CAVE_Z, 4.2 + h / 2), (3.3, 8.4, h), col)
        x += 3.0


def main() -> None:
    os.makedirs(os.path.join(ROOT, "assets", "models", "levels"), exist_ok=True)
    reset_scene()
    tris = build("terrain", True)
    build("terrain-colonly", False)
    print("TERRAIN", tris, "Dreiecke")
    export_glb(os.path.join(ROOT, "assets", "models", "levels", "klapperklippen_terrain.glb"))


if __name__ == "__main__":
    main()
