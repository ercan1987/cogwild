"""Hut mit Band, Seerosenblättern und Blüte. Alles aus Ringen und Streifen, also saubere Quads."""
import math

import numpy as np

import kit

Z0, TILT = 2.232, math.radians(-11)
PROFILE = [(0.735, -0.115), (0.70, -0.098), (0.60, -0.055), (0.50, -0.022), (0.43, -0.006), (0.402, 0.004), (0.396, 0.04), (0.392, 0.10),
           (0.382, 0.18), (0.366, 0.25), (0.338, 0.305), (0.29, 0.34), (0.21, 0.352), (0.12, 0.346), (0.045, 0.340)]


def hat_point(th, r, z):
    """Hutfläche: th = Winkel (0 = vorn), r/z aus dem Profil; Krempe seitlich und hinten tiefer, Kniff in der Krone."""
    x, y = r * math.sin(th), -r * math.cos(th) * 0.98 + 0.03
    brim = max(0.0, (r - 0.41) / 0.33) if z < 0.02 else 0.0
    z -= brim * (0.085 * math.sin(th) ** 2 + 0.05 * max(0.0, -math.cos(th))) - 0.03 * brim * max(0.0, math.cos(th))
    top = max(0.0, min(1.0, (z - 0.26) / 0.08))
    z -= 0.050 * top * math.exp(-(x / 0.085) ** 2) * (0.75 + 0.25 * math.cos(2 * th))
    c, s = math.cos(TILT), math.sin(TILT)
    return (x, y * c - z * s, Z0 + y * s + z * c)


def crown(th, h, out=0.0):
    r = float(np.interp(h, [p[1] for p in PROFILE[5:12]], [p[0] for p in PROFILE[5:12]])) + out
    return hat_point(th, r, max(h, 0.0201))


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
    felt = rings("Hut", [[hat_point(a, r, z) for a in ang] for r, z in PROFILE], True)
    kit.apply(felt, "SOLIDIFY", thickness=0.022, offset=-1)
    kit.apply(felt, "BEVEL", width=0.006, segments=2, limit_method="ANGLE")
    kit.apply(felt, "SUBSURF", levels=1)
    kit.color(felt, lambda p, nr: kit.speckle(p, "#7C6F4B", 0.10))
    parts = [felt]
    rows = []
    for i in range(23):   # geripptes Band
        h = 0.006 + i * 0.0038
        rows.append([crown(a, h, 0.010 + 0.0045 * math.sin(i / 22 * math.pi * 9) ** 2 - (0.008 if i in (0, 22) else 0)) for a in ang])
    band = rings("Band", rows)
    kit.color(band, lambda p, nr: kit.speckle(p, "#574528", 0.12))
    parts.append(band)
    parts.append(seam(ang))
    for th, h, rad, turn in ((-0.16, 0.165, 0.158, 2.8), (-1.45, 0.150, 0.125, 1.2), (2.55, 0.150, 0.135, -0.6)):
        parts.append(pad(th, h, rad, turn))
    parts += flower(0.80, 0.135)
    rivet = kit.ball("Niete", crown(-0.78, 0.17, 0.004), 0.011, 12)
    kit.color(rivet, lambda p, nr: kit.flat(p, "#8D8C88"), 0.7)
    return parts + [rivet]


def seam(ang):
    """Naht kurz vor der Krempenkante."""
    line = [hat_point(a, 0.682, -0.0885) for a in ang] 
    o = kit.tube("Naht", [(x, y, z + 0.004) for x, y, z in line], 0.0035, closed=True, sides=5)
    kit.color(o, lambda p, nr: kit.flat(p, "#5B5034"))
    return o


def pad(th, h, rad, turn):
    """Seerosenblatt: Scheibe mit Kerbe, schmiegt sich an die Krone, Adern als leichte Rippen."""
    nr, na = 7, 40
    v, f = [], []
    for i in range(nr + 1):
        for j in range(na + 1):
            a = turn + 0.17 + j / na * (math.tau - 0.34)
            r = rad * i / nr * (1 + 0.018 * math.sin(a * 9))
            u, w = r * math.cos(a), r * math.sin(a)
            rib = 0.0022 * max(0.0, math.cos((a - turn) * 11)) * (i / nr) + 0.006 * (i / nr) ** 6
            v.append(crown(th + u / 0.40, min(h + w, 0.325), 0.016 + rib))
    for i in range(nr):
        for j in range(na):
            q = i * (na + 1) + j
            f.append((q, q + 1, q + na + 2, q + na + 1))
    o = kit.mesh("Seerosenblatt", v, f)
    kit.apply(o, "SOLIDIFY", thickness=0.008, offset=1)
    c = np.array(crown(th, h, 0.016))
    kit.color(o, lambda p, nrm: kit.mix("#B9D872", "#5C9A45", np.clip(np.linalg.norm(p - c, axis=1) / rad * 5.0, 0, 1)) * (0.92 + 0.16 * veins(p, c, rad)[:, None]), 0.4)
    return o


def veins(p, c, rad):
    d = p - c
    a = np.arctan2(d[:, 2], d[:, 0])
    return np.clip(np.cos(a * 11) * 6 - 5, 0, 1) * np.clip(1.1 - np.linalg.norm(d, axis=1) / rad, 0, 1) * 4


def flower(th, h):
    """Rosa Seerose am Hutband."""
    from mathutils import Matrix, Vector
    base = Vector(crown(th, h, -0.022))
    up = Vector((math.sin(th) * 0.75, -math.cos(th) * 0.75, 0.75)).normalized()
    return lotus(Matrix.Translation(base) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4())


def lotus(m, inner="#D93A78", outer="#F79ABB", slim=1.0, more=1.0):
    """Seerose: drei Kränze gewölbter, spitzer Blütenblätter, gelbe Staubfäden; m = Lage (auch skaliert)."""
    from mathutils import Vector
    v, f, t = [], [], []
    for count, lean, length, wid, off in [(round(a * more), b, c, d * slim, e) for a, b, c, d, e in ((9, 1.05, 0.165, 0.046, 0.0), (8, 0.66, 0.152, 0.043, 0.4), (6, 0.32, 0.120, 0.034, 0.1))]:
        for k in range(count):
            a = off + k / count * math.tau
            s = len(v)
            for i in range(8):
                q = i / 7
                w = wid * max(0.30 * (1 - q), (4 * q * (1 - q)) ** 0.62) * (0.85 + 0.3 * q)
                for j in range(5):
                    b = (j - 2) / 2
                    out = 0.012 + length * q * math.sin(lean) - 0.022 * q * q
                    hh = length * q * math.cos(lean) + 0.030 * q * q + 0.011 * b * b
                    v.append(m @ Vector((out * math.cos(a) - b * w * math.sin(a), out * math.sin(a) + b * w * math.cos(a), hh)))
                    t.append(q)
            f += [(s + i * 5 + j, s + i * 5 + j + 1, s + i * 5 + j + 6, s + i * 5 + j + 5) for i in range(7) for j in range(4)]
    o = kit.mesh("Bluete", v, f)
    t = np.array(t)
    kit.color(o, lambda p, nr: kit.mix(inner, outer, np.clip(t * 1.2, 0, 1)))
    kit.apply(o, "SOLIDIFY", thickness=0.0035 * m.median_scale, offset=0)
    parts = [o]
    for k in range(16):
        a, r = k * 2.4, 0.006 + 0.0015 * k
        p0, p1 = m @ Vector((r * math.cos(a), r * math.sin(a), 0.0)), m @ Vector((r * 1.7 * math.cos(a), r * 1.7 * math.sin(a), 0.085))
        s = kit.tube("Staub", [p0, p1], 0.0055 * m.median_scale, sides=5)
        kit.color(s, lambda p, nr: kit.flat(p, "#F2B632"))
        parts.append(s)
    return parts
