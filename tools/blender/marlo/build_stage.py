"""Kleine Moor-Bühne für die Figurenansicht: runder Holzsteg, Seerosen, Schilf, Steine, Leuchtpilze, Messingzahnrad."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np

import kit

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
parts = []


def add(o, h, amount=0.08, gloss=0.12):
    parts.append(kit.color(o, lambda p, n: kit.speckle(p, h, amount) * (0.82 + 0.28 * np.clip(n[:, 2:3], 0, 1)), gloss))


def board(x, half, w, z):
    bpy.ops.mesh.primitive_cube_add(size=2, location=(x, random.uniform(-0.04, 0.04), z))
    o = bpy.context.object
    o.scale, o.rotation_euler = (w, half, 0.05), (0, 0, random.uniform(-0.012, 0.012))
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    kit.apply(o, "BEVEL", width=0.022, segments=3)
    bpy.ops.object.shade_smooth()
    add(o, random.choice(["#A9743F", "#9C6836", "#B5804A", "#8F5D30"]), 0.06)


n, w = 11, 0.165
for i in range(n):
    x = (i - (n - 1) / 2) * (w * 2 + 0.018)
    board(x, math.sqrt(max(0.1, 1.95 ** 2 - x * x)), w, -0.055 + random.uniform(-0.006, 0.006))
for a in np.linspace(0, math.tau, 9)[:-1] + 0.2:
    p = (1.72 * math.cos(a), 1.72 * math.sin(a))
    add(kit.tube("Pfahl", [(*p, -0.9), (*p, 0.10), (*p, 0.16)], [0.13, 0.125, 0.09], sides=14), "#7A4C28")
    add(kit.tube("Tau", [(p[0] + 0.137 * math.cos(b), p[1] + 0.137 * math.sin(b), 0.0) for b in np.linspace(0, math.tau, 20)[:-1]], 0.022, True, 7), "#C49A50", 0.2)
for x, y, r in ((-2.6, -1.1, 0.55), (2.7, -0.9, 0.62), (-3.3, 0.9, 0.7), (3.4, 1.2, 0.5), (1.7, -2.4, 0.42), (-1.5, -2.6, 0.5), (0.6, 3.2, 0.7), (-2.2, 2.9, 0.6)):
    t = random.uniform(0, 6)
    v, f = [(x, y, -0.39)], []
    for i in range(1, 6):
        for j in range(33):
            a = t + 0.18 + j / 32 * (math.tau - 0.36)
            v.append((x + r * i / 5 * math.cos(a), y + r * i / 5 * math.sin(a), -0.39 + 0.05 * (i / 5) ** 5))
    f += [(0, 1 + j, 2 + j) for j in range(32)] + [(1 + i * 33 + j, 1 + (i + 1) * 33 + j, 2 + (i + 1) * 33 + j, 2 + i * 33 + j) for i in range(4) for j in range(32)]
    add(kit.mesh("Blatt", v, f), random.choice(["#4E9A45", "#62AE4C", "#458C44"]), 0.03, 0.5)
for x, y in ((-2.55, 1.6), (-2.75, 1.85), (-2.35, 1.95), (2.5, 2.0), (2.75, 1.75), (2.9, 2.15), (-3.0, 1.5)):
    h, b = random.uniform(1.5, 2.3), random.uniform(-0.2, 0.2)
    pts = [(x + b * q * q, y, -0.5 + h * q) for q in np.linspace(0, 1, 10)]
    add(kit.tube("Halm", pts, [0.028 - 0.016 * q for q in np.linspace(0, 1, 10)], sides=8), "#6E9A3F")
    e = pts[-2]
    add(kit.tube("Kolben", [(e[0], e[1], e[2] + d) for d in (-0.20, -0.17, 0.0, 0.17, 0.20)], [0.02, 0.055, 0.06, 0.055, 0.02], sides=12), "#6B3D22", 0.1)
    for s in (-1, 1):
        add(kit.tube("Schilfblatt", [(x + s * 0.32 * q ** 1.6, y + 0.05 * s, -0.5 + h * 0.8 * q) for q in np.linspace(0, 1, 9)],
                     [0.05 * math.sin(math.pi * (0.15 + 0.83 * q)) for q in np.linspace(0, 1, 9)], False, 6, 0.15, [(0, 1, 0)] * 9), "#5F8E3A")
for x, y, r in ((-2.0, -1.55, 0.20), (-2.25, -1.4, 0.14), (2.1, -1.5, 0.22), (1.9, 2.4, 0.3), (-1.7, 2.3, 0.26)):
    add(kit.ball("Stein", (x, y, -0.38), r, 20, (1.25, 1.0, 0.75)), "#8E8AA0")
glow = []
for x, y, r in ((-1.62, 1.02, 0.13), (-1.42, 1.22, 0.09), (1.60, 1.08, 0.12), (-1.78, 0.80, 0.07)):
    add(kit.tube("Stiel", [(x, y, -0.02), (x + 0.02, y, r * 1.7)], [r * 0.30, r * 0.22], sides=10), "#E9DFC4")
    cap = kit.ball("Hut", (x + 0.02, y, r * 1.75), r, 24, (1, 1, 0.72))
    glow.append(kit.color(cap, lambda p, n: kit.mix("#1E8E86", "#8FFFE2", np.clip(n[:, 2] * 0.6 + 0.5, 0, 1)), 0.4))
teeth = 12
ring = []
for i in range(teeth * 8):
    a = i / (teeth * 8) * math.tau
    ring.append((a, 0.62 if (i % 8) in (0, 1, 2, 3) else 0.50))
v = [(r * math.cos(a), s * 0.07, r * math.sin(a)) for s in (-1, 1) for a, r in ring] + [(0.24 * math.cos(a), s * 0.07, 0.24 * math.sin(a)) for s in (-1, 1) for a, _ in ring]
m = len(ring)
f = []
for i in range(m):
    j = (i + 1) % m
    f += [(i, j, m + j, m + i), (2 * m + i, 3 * m + i, 3 * m + j, 2 * m + j), (i, 2 * m + i, 2 * m + j, j), (m + i, m + j, 3 * m + j, 3 * m + i)]
g = kit.mesh("Zahnrad", v, f, False)
kit.apply(g, "BEVEL", width=0.018, segments=2, limit_method="ANGLE")
g.location, g.rotation_euler = (1.05, 2.25, 0.05), (0.15, 0.35, 0.4)
kit.active(g)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
add(g, "#D29A3A", 0.03, 0.75)


def join(name, objs, mat):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    kit.paint(o, kit.material(mat, "#ffffff"))


join("Buehne", parts, "buehne")
join("Pilze", glow, "pilze")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "assets/models/marlo/buehne.glb"), export_format="GLB", use_selection=True, export_apply=True,
                          export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_animations=False)
