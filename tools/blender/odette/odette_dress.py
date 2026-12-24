"""Seidentuch mit Knoten und Zipfeln, Seerosen-Broschen, Monokel mit Kettchen, Lider und Wimpern."""
import math

import numpy as np
from mathutils import Matrix, Vector

import kit
from cloth import lotus
from odette_body import EYE, EYE_R
from sdf import Grid, cone, ell, tube, union

SAGE, SAGE_D, SAGE_L = "#6F8450", "#36472A", "#7C9358"
KNOT = (0.085, -0.262, 0.985)


def silk(p, n):
    """Seide: Falten oben heller, unten dunkler, feines Gewebe."""
    t = np.clip(n[:, 2] * 0.55 + 0.45, 0, 1)
    return kit.mix(SAGE_D, SAGE_L, t)


def scarf_wrap(h=0.005):
    """Mehrere locker gelegte Stoffbahnen, die zu einem weichen Tuch verschmelzen."""
    g = Grid((-0.36, -0.40, 0.84), (0.36, 0.34, 1.30), h)
    d = None
    for r, z, dip, thick, ph in ((0.198, 1.105, 0.105, 0.048, 0.3), (0.222, 1.050, 0.105, 0.040, 1.1), (0.158, 1.205, 0.075, 0.030, 0.0), (0.190, 1.165, 0.100, 0.034, 0.7), (0.222, 1.118, 0.118, 0.036, 1.5), (0.246, 1.065, 0.120, 0.034, 2.4), (0.258, 1.015, 0.085, 0.024, 3.1)):
        pts = []
        for a in np.linspace(0, math.tau, 26):
            front = 0.5 + 0.5 * math.cos(a)            # a = 0 vorn
            wob = 0.010 * math.sin(3 * a + ph)
            x = (r + wob) * math.sin(a)
            y = 0.022 - (r + wob) * (0.93 + 0.10 * front) * math.cos(a)
            pts.append((x + 0.070 * front ** 3, y, z - dip * front ** 1.6 + 0.008 * math.sin(4 * a + ph * 2)))
        e = tube(g, pts, [thick * (1 + 0.18 * math.sin(2.5 * a + ph)) for a in np.linspace(0, math.tau, 26)], 60)
        d = e if d is None else union(d, e, 0.013)
    d = union(d, ell(g, KNOT, (0.050, 0.040, 0.044)), 0.014)
    return g.mesh(d)


def cloth_tail(points, normals, widths, wave, seed):
    """Hängender Tuchzipfel, spitz zulaufend, mit Längsfalten."""
    from sdf import spline
    c, w = spline(points, 15).astype(float), np.interp(np.linspace(0, 1, 15), np.linspace(0, 1, len(widths)), widths)
    nr = spline(normals, 15).astype(float)
    v, f = [], []
    m = 9
    for i in range(15):
        t = c[min(i + 1, 14)] - c[max(i - 1, 0)]
        n = nr[i] - t * (nr[i] @ t) / (t @ t)
        n /= np.linalg.norm(n)
        s = np.cross(t, n)
        s /= np.linalg.norm(s)
        for j in range(m):
            u = j / (m - 1) * 2 - 1
            v.append(c[i] + s * u * w[i] + n * wave * math.sin(u * 4.5 + seed + i * 0.12) * min(1, i / 4) * (w[i] / max(widths)))
    f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(14) for j in range(m - 1)]
    o = kit.mesh("Zipfel", v, f)
    kit.apply(o, "SOLIDIFY", thickness=0.011, offset=0)
    kit.apply(o, "SUBSURF", levels=1)
    return kit.color(o, silk, 0.32)


def tails():
    k = np.array(KNOT)
    front = (0.15, -1, 0.1)
    return [cloth_tail([k + (0.0, -0.012, -0.01), k + (0.020, -0.012, -0.10), k + (0.030, 0.000, -0.19), k + (0.045, 0.012, -0.285)], [front] * 4, [0.026, 0.062, 0.058, 0.004], 0.012, 0.4),
            cloth_tail([k + (-0.012, -0.006, -0.01), k + (-0.045, -0.004, -0.08), k + (-0.060, 0.004, -0.15), k + (-0.085, 0.014, -0.215)], [(-0.25, -1, 0.1)] * 4, [0.024, 0.052, 0.046, 0.004], 0.010, 1.9),
            cloth_tail([(0.0, 0.262, 1.06), (0.004, 0.286, 0.97), (0.006, 0.290, 0.88), (0.010, 0.268, 0.77)], [(0, 1, 0.1)] * 4, [0.150, 0.120, 0.072, 0.004], 0.012, 0.9)]


def brooch(pos, facing, size):
    """Seerosen-Brosche: helle Blüte auf zwei Blättern mit Messingrand."""
    up = Vector(facing).normalized()
    rot = up.to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation(Vector(pos)) @ rot @ Matrix.Scale(size, 4)
    parts = lotus(m @ Matrix.Translation((0, 0, 0.012)), "#E58E8C", "#F7DCC6")
    for a0, r in ((0.5, 0.150), (2.7, 0.140), (4.5, 0.125)):
        v = [m @ Vector((0.09 * math.cos(a0), 0.09 * math.sin(a0), 0.0))]
        c = v[0]
        for i in range(1, 5):
            for j in range(25):
                a = a0 + 0.2 + j / 24 * (math.tau - 0.4)
                v.append(m @ (Vector((0.09 * math.cos(a0) + r * i / 4 * math.cos(a), 0.09 * math.sin(a0) + r * i / 4 * math.sin(a), 0.010 * (i / 4) ** 4))))
        f = [(0, 1 + j, 2 + j) for j in range(24)] + [(1 + i * 25 + j, 1 + (i + 1) * 25 + j, 2 + (i + 1) * 25 + j, 2 + i * 25 + j) for i in range(3) for j in range(24)]
        o = kit.mesh("Broschenblatt", v, f)
        kit.apply(o, "SOLIDIFY", thickness=0.010 * size, offset=0)
        parts.append(kit.color(o, lambda p, n: kit.speckle(p, "#3F7A4A", 0.06), 0.55))
        rim = [v[1 + 3 * 25 + j] for j in range(25)]
        parts.append(kit.color(kit.tube("Blattrand", rim, 0.0075 * size, sides=6), lambda p, n: kit.flat(p, "#D9A441"), 0.85))
    return parts


def monocle():
    """Messing-Monokel vor dem linken Auge, Kettchen bis zum Tuch. Gibt (Teile, Glas) zurück."""
    look = Vector((0.07, -1, 0.0)).normalized()
    c = Vector(EYE) + look * (EYE_R + 0.022)
    x = Vector((0, 0, 1)).cross(look).normalized()
    x = x if x.x > 0 else -x
    z = look.cross(x)
    z = z if z.z > 0 else -z
    at = lambda a, r, o=0.0: c + x * (r * math.cos(a)) + z * (r * math.sin(a)) + look * o
    R = 0.104
    brass = lambda p, n: kit.mix("#9A6420", "#E9B852", np.clip(n[:, 2] * 0.5 + 0.55, 0, 1))
    ring = kit.tube("Monokel", [at(a, R) for a in np.linspace(0, math.tau, 56, endpoint=False)], 0.0095, True, 10)
    lip = kit.tube("Monokelrand", [at(a, R - 0.008, 0.005) for a in np.linspace(0, math.tau, 56, endpoint=False)], 0.0045, True, 8)
    knob = kit.ball("Knopf", tuple(at(-0.15, R + 0.012)), 0.013, 14)
    a, b = at(-0.15, R + 0.020), Vector((0.165, -0.235, 1.045))
    line = [a.lerp(b, t) + Vector((0.060 * math.sin(math.pi * t), -0.012 * math.sin(math.pi * t), -0.10 * math.sin(math.pi * t) * (1 - t * 0.4))) for t in np.linspace(0, 1, 40)]
    parts = [kit.color(o, brass, 0.9) for o in (ring, lip, knob)]
    p, _t, fr = kit.frames(line)
    for k in range(2):                                     # gedrehtes Kettchen
        q = [p[i] + (fr[i][0] * math.cos(i * 1.1 + k * math.pi) + fr[i][1] * math.sin(i * 1.1 + k * math.pi)) * 0.0032 for i in range(len(p))]
        parts.append(kit.color(kit.tube("Kette", q, 0.0036, sides=5), brass, 0.9))
    v = [tuple(c)] + [tuple(at(t, R * r)) for r in (0.5, 0.97) for t in np.linspace(0, math.tau, 40, endpoint=False)]
    f = [(0, 1 + j, 1 + (j + 1) % 40) for j in range(40)] + [(1 + j, 41 + j, 41 + (j + 1) % 40, 1 + (j + 1) % 40) for j in range(40)]
    return parts, kit.mesh("Odette_Glas", v, f)


def lids(s):
    """Halb geschlossene Lider mit Lidschatten, dicker Wimpernkranz, drei lange Wimpern nach außen."""
    c = Vector((s * EYE[0], EYE[1], EYE[2]))
    seg, rows = 40, 8
    pt = lambda a, e, r: c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * r
    edge = lambda a: (0.86 if s > 0 else 0.76) + 0.07 * s * math.sin(a) - 0.42 * (1 - math.cos(a))      # linkes Auge etwas weiter offen
    v = []
    for i in range(rows + 1):
        for j in range(seg + 1):
            a = (j / seg - 0.5) * math.pi * 1.26
            v.append(tuple(pt(a, edge(a) + (1.5 - edge(a)) * i / rows, EYE_R + 0.0065)))
    f = [(i * (seg + 1) + j, i * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j) for i in range(rows) for j in range(seg)]
    parts = [kit.color(kit.mesh("Lid", v, f), lambda p, n: kit.mix("#8E4A7C", "#C98BAA", np.clip((p[:, 2] - c.z - 0.045) / 0.05, 0, 1)), 0.35)]
    dark = lambda p, n: kit.flat(p, "#1C0F1C")
    lash = [Vector(p) for p in v[:seg + 1]]
    parts.append(kit.color(kit.tube("Wimpernkranz", lash, [0.0080 * math.sin(math.pi * (0.06 + 0.88 * j / seg)) ** 0.5 for j in range(seg + 1)], sides=8), dark, 0.3))
    for a0, ln, up in ((0.62, 0.046, 0.55), (0.90, 0.062, 0.50), (1.16, 0.070, 0.35), (1.40, 0.058, 0.12)):
        a = s * a0
        p0 = pt(a, edge(a), EYE_R + 0.007)
        o = (p0 - c).normalized()
        q = [p0 + (o * 0.8 + Vector((s * 0.55, -0.25, 0))) * (ln * t) + Vector((0, 0, up * ln * 1.7 * t * t)) for t in np.linspace(0, 1, 9)]
        parts.append(kit.color(kit.tube("Wimper", q, [0.0062 * (1 - t) ** 0.7 + 0.0006 for t in np.linspace(0, 1, 9)], sides=6), dark, 0.3))
    low = lambda a: -0.66 + 0.40 * (1 - math.cos(a)) + 0.05 * s * math.sin(a)
    v = [tuple(pt((j / seg - 0.5) * math.pi * 1.22, low((j / seg - 0.5) * math.pi * 1.22) * (1 - i / 5) - 1.5 * i / 5, EYE_R + 0.0050)) for i in range(6) for j in range(seg + 1)]
    f = [(i * (seg + 1) + j, (i + 1) * (seg + 1) + j, (i + 1) * (seg + 1) + j + 1, i * (seg + 1) + j + 1) for i in range(5) for j in range(seg)]
    parts.append(kit.color(kit.mesh("Unterlid", v, f), lambda p, n: kit.mix("#E9C9A6", "#C98BAA", np.clip((p[:, 2] - c.z + 0.075) / 0.03, 0, 1)), 0.2))
    parts.append(kit.color(kit.tube("Unterlidkante", [Vector(p) for p in v[:seg + 1]], [0.0032 * math.sin(math.pi * (0.05 + 0.9 * j / seg)) ** 0.6 for j in range(seg + 1)], sides=6), lambda p, n: kit.flat(p, "#8F5F78"), 0.25))
    return parts
