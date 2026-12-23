"""Baut das Gelände der Moorprobe (M0) mit dem Volumen-Verfahren:
  assets/models/moorprobe/moor_terrain.glb  – Moor-Kammer: Klippen mit Überhängen, Felsbogen, Felsnadel,
                                              versunkene Becken, Werkstatt-Gänge, hohler Kuckucksstumpf, Tunnel
  assets/models/moorprobe/berg_terrain.glb  – hohler Berg (nachgeladene Zelle) mit Spiralsims und Oberlicht
  assets/models/moorprobe/berg_far.glb      – Fernsicht-Silhouette des Bergs
Aufruf: python3 tools/blender/build_moorprobe_terrain.py [moor|berg|far]"""
import math
import os
import sys

import bpy  # noqa: I001 – bpy zuerst, sonst fehlt bmesh
import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "levelgen", "moorprobe"))
from blendkit import export_glb, reset_scene  # noqa: E402
from volume_rock import Volume, to_blender  # noqa: E402
import mp_layout as L  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "models", "moorprobe")
MUD, WET, MOSS, MOSS2 = (0.33, 0.29, 0.2), (0.46, 0.4, 0.26), (0.42, 0.62, 0.28), (0.36, 0.55, 0.25)
ROCK, ROCK2, UNDER = (0.58, 0.52, 0.43), (0.47, 0.43, 0.37), (0.31, 0.29, 0.26)
BARK, BARK2, BARK_IN, BARK_IN2, WOOD = (0.47, 0.31, 0.18), (0.39, 0.25, 0.15), (0.72, 0.52, 0.33), (0.64, 0.45, 0.28), (0.9, 0.7, 0.42)
CAVE, CAVE2, CRYSTAL = (0.66, 0.63, 0.7), (0.57, 0.55, 0.62), (0.6, 0.92, 1.0)
IN_FLOOR, IN_WALL, IN_WALL2, IN_CEIL = (0.8, 0.68, 0.48), (0.74, 0.66, 0.54), (0.66, 0.58, 0.47), (0.56, 0.5, 0.44)
INTERIORS = [L.WERKSTATT, L.PASSAGE, ((L.RAMP[0][0], -8.0, L.RAMP[0][1] - 2.0), (L.RAMP[1][0], 8.0, L.RAMP[1][1] + 2.0)),
             ((L.EXIT[0][0], 2.0, L.EXIT[0][1]), (L.EXIT[1][0], 8.0, L.EXIT[1][1])), L.TUNNEL, L.TUNNEL_NICHE]


def ground_height(v: Volume):
    return L.ground(v.X[:, 0, :], v.Z[:, 0, :]).astype(np.float32)[:, None, :]


def cliffs(v: Volume):
    X, Y, Z = v.X, v.Y, v.Z
    calm = np.clip((np.abs(Z + 14.0) - 17.0) / 4.0, 0, 1) * np.clip((np.abs(Z - 25.0) - 17.0) / 4.0, 0, 1)
    lip = 3.0 * np.clip((Y - 17.0) / 3.0, 0, 1) * np.clip((25.0 - Y) / 2.0, 0, 1)   # Überhang oben
    wob = 1.6 * np.sin(Y * 0.33 + Z * 0.11) + 0.9 * np.sin(Z * 0.27)
    west = np.maximum((X - (L.CLIFF_WEST_X + (wob + lip) * calm)) * 0.7, Y - (26.0 + 2.0 * np.sin(Z * 0.08)))
    nwob = 1.8 * np.sin(Y * 0.29 + X * 0.13) + 1.2 * np.sin(X * 0.23)
    north = np.maximum((Z - (L.CLIFF_NORTH_Z + nwob + lip)) * 0.7, Y - (22.0 + 3.0 * np.sin(X * 0.07)))
    ewob = 1.4 * np.sin(Y * 0.37 + Z * 0.15) + lip * 0.8
    east = np.maximum((L.CLIFF_EAST_X - ewob - X) * 0.7, Y - (14.0 + 2.0 * np.sin(Z * 0.1)))
    south = np.maximum((L.CLIFF_SOUTH_Z - Z - 1.2 * np.sin(Y * 0.4 + X * 0.1)) * 0.7, Y - (9.0 + 1.5 * np.sin(X * 0.12)))
    return np.minimum(np.minimum(west, north), np.minimum(east, south))


def stump(v: Volume):
    cx, cz = L.STUMP
    r_out = L.STUMP_R_OUT + (L.STUMP_R_BASE - L.STUMP_R_OUT) * np.clip((8.0 - v.Y) / 8.0, 0, 1)
    r_out = r_out + 0.25 * np.sin(np.arctan2(v.Z - cz, v.X - cx) * 9.0)
    d = v.cylinder(cx, cz, r_out, -6.0, L.STUMP_TOP)
    d = np.maximum(d, -v.cylinder(cx, cz, L.STUMP_R_IN, L.STUMP_FLOOR, L.STUMP_TOP - 0.9))
    for (y, (a0, a1), r0) in ((L.F2_Y, L.F2_ARC, 3.4), (L.F3_Y, L.F3_ARC, L.F3_R0), (L.F4_Y, L.F4_ARC, L.F4_R0)):
        d = np.minimum(d, v.sector(cx, cz, r0, L.STUMP_R_IN + 0.6, y - 1.0, y, a0, a1))
    for (lo, hi) in (((cx - 1.3, L.STUMP_FLOOR, cz + 4.0), (cx + 1.3, L.STUMP_FLOOR + 3.6, cz + 10.0)),       # Tür unten
                     ((cx - 1.1, L.F4_Y, cz + 4.0), (cx + 1.1, L.F4_Y + 2.8, cz + 9.0)),                      # Kuckucksloch
                     (L.NICHE[0], L.NICHE[1]), (L.DUCT[0], L.DUCT[1]),
                     ((cx + 4.0, 15.0, cz - 0.8), (cx + 8.0, 16.6, cz + 0.8)), ((cx - 8.0, 24.0, cz - 0.8), (cx - 4.0, 25.4, cz + 0.8))):
        d = np.maximum(d, -v.box(lo, hi))
    d = np.minimum(d, v.box((cx - 2.6, L.F4_Y - 0.8, cz + 6.2), (cx + 2.6, L.F4_Y, cz + 10.0)))           # Balkon
    return d


def build_moor():
    v = Volume(*L.BOUNDS, 0.6)
    v.add(v.heightfield(ground_height(v)))
    v.add(cliffs(v), 2.0)
    rockmask = np.clip((v.Y - L.MOOR_FLOOR - 1.0) / 3.0, 0, 1)
    v.roughen(0.7, 0.33, rockmask, 1.3)
    v.strata(0.35, 2.2, rockmask)
    ax0, ax1, az, atop = L.ARCH
    arch = np.maximum(v.box((ax0 - 2.0, 3.0, az - 2.0), (ax1 + 2.0, atop, az + 2.0)),
                      -((np.sqrt(((v.X - (ax0 + ax1) / 2) / 13.0) ** 2 + (v.Y / 14.5) ** 2) - 1.0) * 13.0))
    v.add(arch, 1.0)
    px, pz, pr, ptop = L.PILLAR
    v.add(np.minimum(v.cylinder(px, pz, pr + 0.4 * np.sin(v.Y * 0.6), -6.0, ptop), v.cylinder(px, pz, pr + 1.4, ptop - 2.4, ptop)), 1.0)
    for (x, top, z) in L.LEDGES:
        v.add(v.box((L.CLIFF_WEST_X - 2.0, top - 1.2, z - 1.5), (x + 1.5, top, z + 1.5)), 0.4)
    v.add(v.cylinder(L.STUMP[0], L.STUMP[1], L.ROOT_MOUND_R, -6.0, L.STUMP_FLOOR), 2.0)
    v.d = np.minimum(v.d, stump(v))
    for (lo, hi) in ((L.WERKSTATT[0], L.WERKSTATT[1]), (L.PASSAGE[0], L.PASSAGE[1]),
                     ((L.BASIN_X[0], L.BASIN_FLOOR, L.BASIN_Z["A"][0] - L.WALL_T), (L.BASIN_X[1] + L.WALL_T, 12.0, L.BASIN_Z["C"][1] + L.WALL_T))):
        v.cut(v.box(lo, hi))
    (rx0, rz0), (rx1, rz1) = L.RAMP
    floor = L.BASIN_FLOOR + (L.DECK_Y - L.BASIN_FLOOR) * np.clip((v.Z - rz0) / (rz1 - rz0), 0, 1)
    ramp = np.maximum(np.maximum(np.abs(v.X - (rx0 + rx1) / 2) - (rx1 - rx0) / 2, np.maximum(rz0 - 1.5 - v.Z, v.Z - rz1 - 1.0)),
                      np.maximum(floor - v.Y, v.Y - floor - 3.6))
    v.cut(ramp)
    (ex0, ez0), (ex1, ez1) = L.EXIT
    v.cut(v.box((ex0, L.DECK_Y, ez0), (ex1, L.DECK_Y + 3.6, ez1)))
    v.cut(v.box(*L.TUNNEL, round_=0.6))
    v.cut(v.box(*L.TUNNEL_NICHE, round_=0.4))
    v.cut(v.ellipsoid((51.0, -0.6, 6.0), (6.5, 2.8, 4.5)), 0.8)          # Ebbe-Grotte
    v.cut(v.box((44.0, -2.6, 4.0), (50.0, 0.6, 8.0)))
    verts, faces = v.mesh()
    print("Moor: MC-Dreiecke", len(faces))
    return verts, faces


def interior_color(y, n):
    """Helle Innenraum-Palette: Höhlen und Gänge bekommen kein Sonnenlicht von vorn – sonst würden sie schwarz."""
    if n[1] > 0.6:
        return IN_FLOOR
    if n[1] < -0.5:
        return IN_CEIL
    return IN_WALL if int((y + 20) // 1.6) % 2 == 0 else IN_WALL2


def moor_color(c, n):
    x, y, z = c
    for (lo, hi) in INTERIORS:
        if lo[0] - 0.9 < x < hi[0] + 0.9 and lo[1] - 0.9 < y < hi[1] + 0.9 and lo[2] - 0.9 < z < hi[2] + 0.9:
            return interior_color(y, n)
    ds = math.hypot(x - L.STUMP[0], z - L.STUMP[1])
    if ds < L.STUMP_R_BASE + 1.0 and y > L.STUMP_FLOOR - 0.3:
        if ds < L.STUMP_R_IN + 0.7:
            return WOOD if n[1] > 0.7 else (BARK_IN if int(y // 1.4) % 2 else BARK_IN2)
        return BARK if int(math.degrees(math.atan2(z - L.STUMP[1], x - L.STUMP[0])) // 12) % 2 == 0 else BARK2
    if n[1] < -0.35:
        return UNDER
    if y < -2.6:
        return MUD
    if y < 0.45:
        return WET
    if n[1] > 0.72:
        return MOSS if math.sin(x * 0.3 + z * 0.2) > -0.3 else MOSS2
    return ROCK if int(y // 2.2) % 2 == 0 else ROCK2


def spiral(v: Volume):
    cx, cz = L.MOUNTAIN
    dx, dz = v.X - cx, v.Z - cz
    r = np.sqrt(dx * dx + dz * dz)
    phi = (90.0 - np.degrees(np.arctan2(dz, dx))) % 360.0
    turns = (L.SPIRAL_Y1 - L.SPIRAL_Y0) / L.SPIRAL_PITCH
    k = np.clip(np.round((v.Y - L.SPIRAL_Y0 - phi / 360.0 * L.SPIRAL_PITCH) / L.SPIRAL_PITCH), 0, math.floor(turns))
    prog = k * 360.0 + phi
    top = L.SPIRAL_Y0 + prog / 360.0 * L.SPIRAL_PITCH
    rad = np.vectorize(L.cave_radius)(np.clip(top, 0, 60)) - 1.6
    d = np.maximum(np.abs(r - rad) - 1.7, np.abs(v.Y - (top - 0.6)) - 0.6)
    gap = (prog % 70.0) < 6.0
    return np.where(gap | (prog > turns * 360.0), 30.0, d)


def build_berg(voxel=0.7):
    lo, hi = L.MOUNTAIN_BOUNDS
    v = Volume(lo, hi, voxel)
    cx, cz = L.MOUNTAIN
    v.add(v.ellipsoid((cx, L.OUTER_CY, cz), (L.OUTER_R, L.OUTER_RY, L.OUTER_R)))
    v.add(v.box((-46, -6, -125), (46, 20, -100)), 3.0)                    # Vorberg mit dem Tunnel
    v.add(v.box((-46, -6, -192), (46, 13, -100)), 4.0)                    # Hochebene rund um den Berg
    v.roughen(1.2, 0.18, None, 2.1)
    v.strata(0.4, 2.6)
    v.cut(v.cylinder(cx, cz, L.CAVE_R, L.DECK_Y, L.CAVE_TOP_CYL))
    v.cut(v.ellipsoid((cx, L.CAVE_TOP_CYL, cz), (L.CAVE_R, L.DOME_RY, L.CAVE_R)))
    v.cut(v.cylinder(cx, cz, L.SKYLIGHT_R, 38.0, 70.0))
    v.cut(v.cylinder(cx + 8.0, cz - 5.0, 8.0, 0.0, L.DECK_Y + 1.0), 1.0)  # Teich
    v.cut(v.box((L.TUNNEL[0][0], L.DECK_Y, cz + L.CAVE_R - 3.0), (L.TUNNEL[1][0], L.TUNNEL[1][1], -100.0), round_=0.6))
    v.add(spiral(v))
    for (x, y, z, rr) in floaters():
        v.add(v.ellipsoid((x, y - 1.0, z), (rr, 1.4, rr)), 0.5)
    verts, faces = v.mesh()
    print("Berg: MC-Dreiecke", len(faces))
    return verts, faces


def floaters():
    """Schwebende Felsen vom Ende der Spirale bis unter das Oberlicht (x, Oberkante, z, Radius)."""
    cx, cz = L.MOUNTAIN
    turns = (L.SPIRAL_Y1 - L.SPIRAL_Y0) / L.SPIRAL_PITCH
    phi = math.radians(90.0 - (turns * 360.0) % 360.0)
    r_end = L.cave_radius(L.SPIRAL_Y1) - 1.6
    out = []
    for i in range(1, 5):
        t = i / 4.5
        rr = r_end * (1 - t)
        out.append((cx + rr * math.cos(phi), L.SPIRAL_Y1 + 1.4 * i, cz + rr * math.sin(phi), 2.2 if i < 4 else 3.0))
    return out


def berg_color(c, n):
    x, y, z = c
    r = math.hypot(x - L.MOUNTAIN[0], z - L.MOUNTAIN[1])
    inside = r < L.cave_radius(y) + 0.8 and y < 50 and z < -103
    if n[1] > 0.72:
        return (MOSS if not inside else CAVE) if y > L.DECK_Y - 0.5 else MUD
    if n[1] < -0.35:
        return UNDER
    if inside:
        return CRYSTAL if math.sin(x * 1.7) * math.sin(y * 1.3) * math.sin(z * 1.9) > 0.93 else (CAVE if int(y // 2.6) % 2 == 0 else CAVE2)
    return ROCK if int(y // 2.6) % 2 == 0 else ROCK2


def export(name, verts, faces, color_fn, ratio, col_ratio):
    reset_scene()
    vis = to_blender(name, verts, faces, color_fn, ratio, bpy, bmesh)
    print(name, "Dreiecke", len(vis.data.polygons))
    if col_ratio:
        col = to_blender(name + "-colonly", verts, faces, None, col_ratio, bpy, bmesh)
        print(name, "Kollision", len(col.data.polygons))
    os.makedirs(OUT, exist_ok=True)
    export_glb(os.path.join(OUT, name + ".glb"))


def main():
    what = sys.argv[-1] if sys.argv[-1] in ("moor", "berg", "far") else "all"
    if what in ("moor", "all"):
        v, f = build_moor()
        export("moor_terrain", v, f, moor_color, 24000 / len(f), 16000 / len(f))
    if what in ("berg", "all"):
        v, f = build_berg()
        export("berg_terrain", v, f, berg_color, 14000 / len(f), 10000 / len(f))
    if what in ("far", "all"):
        v, f = build_berg(3.0)
        export("berg_far", v, f, berg_color, min(1.0, 700 / len(f)), 0)


if __name__ == "__main__":
    main()
