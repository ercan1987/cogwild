"""Geflochtener Schilf-Rucksack: echte Flechtstreifen (Ketten und Schüsse mit Über-Unter), Deckel, Riemen, Schnallen, Karten.
Farben gedeckt graugrün wie in der Vorlage."""
import math

import numpy as np

import kit
import pose

C = np.array((0.0, 0.520, 1.06))        # Mitte
GAME_AT = (0.0, 0.52, 1.10)             # Lage im Spiel: mittig auf dem Rücken
HALF = (0.300, 0.190 if pose.GAME else 0.152, 0.335)      # im Spiel tiefer: Odette sitzt darin
GREEN = ["#55603A", "#626B44", "#4B5534", "#6B734C"]
STRAW = ["#7C794C", "#878355", "#716E43"]
LEATHER, BRASS = "#4A3D26", "#8A8174"


def loop(u, half, c, z, out=0.0):
    """Punkt auf dem abgerundet-rechteckigen Umfang (u in 0..1), Rucksack oben etwas schmaler."""
    a = u * math.tau
    co, si = math.cos(a), math.sin(a)
    e = 0.62
    k = 1.0 - 0.10 * max(0.0, (z - c[2]) / half[2]) - 0.05 * max(0.0, -(z - c[2]) / half[2])
    x, y = math.copysign(abs(co) ** e, co), math.copysign(abs(si) ** e, si)
    n = np.array((math.copysign(abs(co) ** 1.4, co), math.copysign(abs(si) ** 1.4, si), 0))
    n /= np.linalg.norm(n)
    return np.array((c[0] + x * half[0] * k, c[1] + y * half[1] * k, z)) + n * out, n


def weave(name, half, c, stakes, rows, sway=0.0070):
    parts = []
    core = [[tuple(loop(j / 48, half, c, c[2] - half[2] + i / 6 * 2 * half[2], -0.012)[0]) for j in range(48)] for i in range(7)]
    v = [p for r in core for p in r]
    f = [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(6) for j in range(48)]
    f += [tuple(range(48))[::-1], tuple(range(288, 336))]
    parts.append(kit.color(kit.mesh(name + "_Kern", v, f), lambda p, n: kit.flat(p, "#2F2A16")))
    us = np.linspace(0, 1, 400)
    ln = np.cumsum([0] + [np.linalg.norm(loop(us[i + 1], half, c, c[2])[0] - loop(us[i], half, c, c[2])[0]) for i in range(399)])
    at = lambda s: float(np.interp((s % 1.0) * ln[-1], ln, us))
    dz = 2 * half[2] / rows
    m = stakes * 3
    for r in range(rows):   # Schüsse: laufen rundum, abwechselnd über und unter den Ketten
        z = c[2] - half[2] + (r + 0.5) * dz
        q = [loop(at(k / m), half, c, z, sway * math.cos(math.pi * (k / 3) + math.pi * r) + 0.004) for k in range(m)]
        o = kit.tube(name + "_Schuss", [a for a, _ in q], dz * 0.47, True, 6, 0.16, [n for _, n in q])
        parts.append(kit.color(o, streak(GREEN[r % 4] if r % 3 else STRAW[r % 3], r)))
    w = ln[-1] / stakes * 0.40
    for s in range(stakes):   # Ketten: senkrecht, gegenläufig gewellt
        u = at(s / stakes)
        q = [loop(u, half, c, c[2] - half[2] - 0.005 + k / (rows * 2) * (2 * half[2] + 0.01),
                  sway * -math.cos(math.pi * (k / 2 - 0.5) + math.pi * s) + 0.004) for k in range(rows * 2 + 1)]
        o = kit.tube(name + "_Kette", [a for a, _ in q], w, False, 6, 0.2, [n for _, n in q])
        parts.append(kit.color(o, streak(STRAW[s % 3] if s % 2 else GREEN[(s + 1) % 4], s + 40)))
    return parts


def streak(h, seed):
    def fn(p, n):
        g = np.sin(p[:, 0] * 260 + seed) * np.sin(p[:, 1] * 240 + seed * 2) * np.sin(p[:, 2] * 280)
        return kit.flat(p, h) * (1 + 0.16 * g[:, None]) * (0.93 + 0.14 * ((seed * 0.618) % 1))
    return fn


def lid():
    """Deckel aus Schilfrohren, wölbt sich über den Rand und hängt hinten herab, mit Lederkante."""
    parts, path = [], []
    top = C[2] + HALF[2]
    for y, z in ((C[1] - 0.152, top - 0.01), (C[1] - 0.142, top + 0.035), (C[1] - 0.06, top + 0.062), (C[1] + 0.03, top + 0.062),
                 (C[1] + 0.130, top + 0.035), (C[1] + 0.176, top - 0.025), (C[1] + 0.186, top - 0.110), (C[1] + 0.186, top - 0.185)):
        path.append((0.0, y, z))
    from sdf import spline
    s = spline(path, 21)
    for i, p in enumerate(s):
        q = [(x, p[1], p[2] - 0.05 * (abs(x) / 0.30) ** 6) for x in np.linspace(-0.296, 0.296, 15)]
        parts.append(kit.color(kit.tube("Deckelrohr", q, 0.0165, sides=7), streak(STRAW[i % 3] if i % 4 else GREEN[i % 4], i)))
    for x in (-0.300, 0.300):
        n = [(1 if x > 0 else -1, 0, 0)] * len(s)
        parts.append(leather(kit.tube("Kante", [(x, p[1], p[2] - 0.046) for p in s], 0.024, False, 8, 0.5, n)))
    parts.append(leather(kit.tube("Kante", [(x, s[-1][1] + 0.004, s[-1][2] - 0.05 * (abs(x) / 0.30) ** 6 - 0.012) for x in np.linspace(-0.300, 0.300, 15)], 0.017)))
    h = [(0.075 * math.cos(a), C[1] - 0.05, top + 0.066 + 0.045 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
    parts.append(leather(kit.tube("Griff", h, 0.013)))
    parts.append(box("Lasche", (0, C[1] + 0.208, top - 0.155), (0.040, 0.010, 0.040), LEATHER))
    parts.append(box("Lasche", (0, C[1] + 0.196, top - 0.225), (0.021, 0.010, 0.050), LEATHER))
    return parts


def leather(o):
    return kit.color(o, lambda p, n: kit.speckle(p, LEATHER, 0.10))


def box(name, c, half, h, bev=0.007):
    import bpy
    bpy.ops.mesh.primitive_cube_add(size=2, location=c)
    o = bpy.context.object
    o.name, o.scale = name, half
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    kit.apply(o, "BEVEL", width=min(bev, min(half) * 0.9), segments=3)
    bpy.ops.object.shade_smooth()
    return kit.color(o, lambda p, n: kit.speckle(p, h, 0.08))


def backpack():
    parts = weave("Korb", HALF, C, 34, 16) + ([] if pose.GAME else lid())      # im Spiel offen, ohne Deckel
    back = C[1] + HALF[1]
    for x in (-0.135, 0.135):   # zwei Lederriemen mit Metallschnallen
        parts.append(leather(kit.tube("Riemen", [(x, back + 0.026, z) for z in np.linspace(C[2] + 0.18, C[2] - 0.21, 9)], 0.029, False, 8, 0.24, [(0, 1, 0)] * 9)))
        ring = [(x + 0.037 * sx, back + 0.038, C[2] - 0.055 + 0.030 * sz) for sx, sz in ((-1, -1), (0, -1.05), (1, -1), (1.05, 0), (1, 1), (0, 1.05), (-1, 1), (-1.05, 0))]
        parts.append(kit.color(kit.tube("Schnalle", ring, 0.0068, True, 6), lambda p, n: kit.flat(p, BRASS), 0.45))
        parts.append(kit.color(kit.tube("Dorn", [(x, back + 0.046, C[2] - 0.085), (x, back + 0.044, C[2] - 0.025)], 0.005, sides=6), lambda p, n: kit.flat(p, BRASS), 0.7))
    for s in (-1, 1):   # Seitentaschen mit Klappe, darin Kartenrollen
        c = np.array((s * (HALF[0] + 0.026), C[1] + 0.005, C[2] - 0.150))
        parts += weave("Tasche", (0.044, 0.100, 0.130), c, 12, 6, 0.006)
        parts.append(box("Klappe", c + np.array((s * 0.008, 0, 0.138)), (0.052, 0.108, 0.016), "#5B5A38", 0.012))
        parts.append(leather(kit.tube("Lasche", [c + np.array((s * 0.062, 0, z)) for z in (0.135, 0.105, 0.07, 0.025)], 0.020, False, 8, 0.25, [(s, 0, 0)] * 4)))
        for k, (dy, lean, ln) in enumerate(((-0.035, 0.05, 0.20), (0.030, 0.09, 0.16)) if s > 0 else ()):      # Karten nur an seiner linken Seite
            a = c + np.array((0, dy, 0.10))
            parts.append(kit.color(kit.tube("Karte", [a, a + np.array((s * lean, 0.012 * k, ln))], 0.026, sides=12), lambda p, n: kit.speckle(p, "#D9CDB4", 0.05)))
    return parts
