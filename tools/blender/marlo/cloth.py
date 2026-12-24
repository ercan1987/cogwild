"""Hut mit Band, Seerosenblättern und Blüte. Alles aus Ringen und Streifen, also saubere Quads."""
import math

import numpy as np

import kit
import pose
from flora import lotus

Z0, TILT, BACK = 2.215, math.radians(-10), 0.02      # Höhe des Kronenansatzes, Neigung nach hinten, Versatz nach hinten
CROWN = [(0.445, 0.0), (0.443, 0.048), (0.435, 0.109), (0.415, 0.169), (0.38, 0.224), (0.33, 0.267), (0.26, 0.309), (0.17, 0.339), (0.06, 0.355)]     # Krone: (Radius, Höhe)
LEAN = -0.03                                          # die Kuppe der Krone hängt etwas zu seiner Rechten
BRIM = 9                                              # Reihen der Krempe
EDGE, ROLL = (1.74, 0.545), 0.015                       # Krempenkante: tiefste Stelle (hinten), Anstieg bis vorn; seine linke Seite steht höher
REACH = (0.66, 0.08)                                  # Abstand der Kante von der Hutachse vorn, Zuwachs bis hinten
if pose.GAME:                                         # im Spiel sitzt Odette hinter ihm im Rucksack: Die Krempe hängt hinten nicht tief herab
    EDGE, ROLL, REACH = (1.98, 0.305), 0.0, (0.66, 0.05)


def place(th, r, h):
    """Punkt des Huts: th = Winkel (0 = vorn), r = Abstand von der Hutachse, h = Höhe über dem Kronenansatz."""
    t = min(max(h / CROWN[-1][1], 0.0), 1.0)
    x, y = r * math.sin(th) + LEAN * t * t * (3 - 2 * t), -r * math.cos(th) + BACK
    c, s = math.cos(TILT), math.sin(TILT)
    return (x, y * c - h * s, Z0 + y * s + h * c)


def brim(th, t, lift=0.0):
    """Krempe eines Schlapphuts, t = 0 (Krone) .. 1 (Kante): vorn hochgeschlagen, zu den Seiten fällt sie ab, hinten hängt sie tief.
    Die Kante folgt dem Umriss der Vorlage; dazwischen wölbt sich die Krempe erst hinaus, dann hinab."""
    u = (1 - math.cos(th)) / 2
    x0, y0, z0 = place(th, CROWN[0][0], 0.0)
    far = REACH[0] + REACH[1] * u ** 0.6
    z1 = EDGE[0] + EDGE[1] * (1 - u ** 1.5) ** 2 + ROLL * math.sin(th)
    k = 1 - (1 - t) ** 1.4
    return (x0 + (far * math.sin(th) - x0) * k, y0 + (-far * math.cos(th) + BACK - y0) * k, z0 + (z1 - z0) * t ** 1.2 + lift)


def crown(th, h, out=0.0):
    return place(th, float(np.interp(h, [q[1] for q in CROWN], [q[0] for q in CROWN])) + out, h)


def drape(q, out):
    """Den Punkt q auf die Krone legen (nächster Punkt der Drehfläche), um out abgehoben."""
    c, s = math.cos(TILT), math.sin(TILT)
    y0, h = q[1] * c + (q[2] - Z0) * s, -q[1] * s + (q[2] - Z0) * c
    hs = np.linspace(0.0, CROWN[-1][1] + 0.004, 240)
    rs = np.interp(hs, [p[1] for p in CROWN] + [CROWN[-1][1] + 0.004], [p[0] for p in CROWN] + [0.0])
    t = np.clip(hs / CROWN[-1][1], 0, 1)
    x0 = q[0] - LEAN * t * t * (3 - 2 * t)
    i = int(np.argmin((np.hypot(x0, y0 - BACK) - rs) ** 2 + (hs - h) ** 2))
    j, k = max(i - 1, 0), min(i + 1, len(hs) - 1)
    nr, nh = hs[k] - hs[j], rs[j] - rs[k]
    n = math.hypot(nr, nh)
    return place(math.atan2(x0[i], -(y0 - BACK)), rs[i] + out * nr / n, hs[i] + out * nh / n)


def rings(name, rows, closed_top=False):
    n = len(rows[0])
    v = [p for row in rows for p in row]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    if closed_top:
        v.append(tuple(np.mean(rows[-1], axis=0)))
        f += [((len(rows) - 1) * n + j, (len(rows) - 1) * n + (j + 1) % n, len(v) - 1) for j in range(n)]
    return kit.mesh(name, v, f)


def hat():
    n = 56
    ang = [i / n * math.tau for i in range(n)]
    felt = rings("Hut", [[brim(a, 1 - i / BRIM) for a in ang] for i in range(BRIM)] + [[place(a, r, h) for a in ang] for r, h in CROWN], True)
    kit.apply(felt, "SOLIDIFY", thickness=0.022, offset=-1)
    kit.apply(felt, "BEVEL", width=0.006, segments=2, limit_method="ANGLE")
    kit.apply(felt, "SUBSURF", levels=1)
    kit.color(felt, felt_color)
    parts = [felt]
    rows = []
    for i in range(23):   # geripptes Band
        h = 0.006 + i * 0.0038
        rows.append([crown(a, h, 0.010 + 0.0045 * math.sin(i / 22 * math.pi * 9) ** 2 - (0.008 if i in (0, 22) else 0)) for a in ang])
    band = rings("Band", rows)
    kit.color(band, lambda p, nr: kit.speckle(p, "#574528", 0.12))
    parts.append(band)
    parts.append(seam(ang))
    for th, h, rad, turn in ((-0.06, 0.215, 0.185, 3.6), (-1.52, 0.035, 0.075, 1.2), (2.55, 0.140, 0.125, -0.6)):
        parts.append(pad(th, h, rad, turn))
    parts += flower(0.80, 0.055)
    rivet = kit.ball("Niete", crown(-0.95, 0.15, 0.004), 0.011, 12)
    kit.color(rivet, lambda p, nr: kit.flat(p, "#8D8C88"), 0.7)
    return parts + [rivet]


def seam(ang):
    """Naht kurz vor der Krempenkante."""
    o = kit.tube("Naht", [brim(a, 0.93, 0.004) for a in ang], 0.0035, closed=True, sides=5)
    kit.color(o, lambda p, nr: kit.flat(p, "#5B5034"))
    return o


def felt_color(p, n):
    """Filz: oben oliv, die Unterseite der Krempe dunkelbraun (wie gezeichnet)."""
    rad = p[:, :2] - np.array((0.0, BACK))
    rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-6)
    under = np.clip(0.5 - (n[:, 2] * 0.7 + (n[:, :2] * rad).sum(1) * 0.7) * 4, 0, 1) * ((p[:, 2] - Z0) * math.cos(TILT) - p[:, 1] * math.sin(TILT) < 0.02)
    return kit.speckle(p, "#575339", 0.10) * (1 - under)[:, None] + kit.speckle(p, "#4A3317", 0.10) * under[:, None]


def pad(th, h, rad, turn):
    """Seerosenblatt: Scheibe mit Kerbe (bei turn), liegt auf der Krone auf, Adern als leichte Rippen."""
    nr, na = 7, 40
    c = np.array(crown(th, h))
    eu = np.array(crown(th + 0.01, h)) - c
    ew = np.array(crown(th, h + 0.004)) - np.array(crown(th, h - 0.004))
    eu, ew = eu / np.linalg.norm(eu), ew / np.linalg.norm(ew)
    v, f = [], []
    for i in range(nr + 1):
        for j in range(na + 1):
            a = turn + 0.17 + j / na * (math.tau - 0.34)
            r = rad * i / nr * (1 + 0.018 * math.sin(a * 9))
            rib = 0.0022 * max(0.0, math.cos((a - turn) * 11)) * (i / nr) + 0.006 * (i / nr) ** 6
            v.append(drape(c + eu * r * math.cos(a) + ew * r * math.sin(a), 0.014 + rib))
    for i in range(nr):
        for j in range(na):
            q = i * (na + 1) + j
            f.append((q, q + 1, q + na + 2, q + na + 1))
    o = kit.mesh("Seerosenblatt", v, f)
    kit.apply(o, "SOLIDIFY", thickness=0.008, offset=1)
    c = np.array(drape(c, 0.014))
    kit.color(o, lambda p, nrm: kit.mix("#8C9A4E", "#4F6E30", np.clip(np.linalg.norm(p - c, axis=1) / rad * 5.0, 0, 1)) * (0.92 + 0.16 * veins(p, c, rad)[:, None]), 0.4)
    return o


def veins(p, c, rad):
    d = p - c
    a = np.arctan2(d[:, 2], d[:, 0])
    return np.clip(np.cos(a * 11) * 6 - 5, 0, 1) * np.clip(1.1 - np.linalg.norm(d, axis=1) / rad, 0, 1) * 4


def flower(th, h):
    """Rosa Seerose am Hutband."""
    from mathutils import Matrix, Vector
    base = Vector(crown(th, h, -0.022))
    up = Vector((math.sin(th) * 0.60, -math.cos(th) * 1.15, 0.50)).normalized()
    return lotus(Matrix.Translation(base) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1.12, 4), "#CB3C70", "#EE9AB0", spread=(1.12, 0.80, 0.52), stamens=(22, 0.0070, 0.062, 1.6))
