"""Kleine SDF-Werkbank: weiche Skulpturen aus Ellipsoiden und Rundkegeln auf einem numpy-Gitter,
danach Marching Cubes. Koordinaten wie Blender: x rechts, -y vorn, z oben."""
import numpy as np
from skimage.measure import marching_cubes


class Grid:
    def __init__(self, lo, hi, h):
        self.lo, self.h = np.array(lo, np.float32), float(h)
        n = np.ceil((np.array(hi) - np.array(lo)) / h).astype(int) + 1
        ax = [self.lo[i] + np.arange(n[i], dtype=np.float32) * h for i in range(3)]
        self.X, self.Y, self.Z = np.meshgrid(*ax, indexing="ij", sparse=True)
        self.shape = tuple(n)

    def mesh(self, d):
        v, f, _n, _q = marching_cubes(d, 0.0, spacing=(self.h,) * 3)
        return v + self.lo, f


def ell(g, c, r, bend=0.0):
    """Ellipsoid; bend hebt die Enden in x an (z' = z - bend*x²) – für Lächeln und Brauen."""
    x, y, z = g.X - c[0], g.Y - c[1], g.Z - c[2]
    if bend:
        z = z - bend * x * x
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return (k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)).astype(np.float32)


def cone(g, a, b, ra, rb):
    """Kapsel mit linear verlaufendem Radius von a nach b."""
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    ab = b - a
    x, y, z = g.X - a[0], g.Y - a[1], g.Z - a[2]
    t = np.clip((x * ab[0] + y * ab[1] + z * ab[2]) / float(ab @ ab), 0, 1)
    t = t * t * (3 - 2 * t) * 0.35 + t * 0.65
    d = np.sqrt((x - ab[0] * t) ** 2 + (y - ab[1] * t) ** 2 + (z - ab[2] * t) ** 2)
    return (d - (ra + (rb - ra) * t)).astype(np.float32)


def union(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def cut(a, b, k):
    """b aus a herausnehmen, Kante mit k gerundet."""
    return -union(-a, b, k)


def tube(g, pts, radii, n=26):
    """Glatter Schlauch entlang einer Catmull-Rom-Kurve mit weich verlaufenden Radien (Arme, Schwanz)."""
    p, r = spline(pts, n), spline([[q] for q in radii], n)[:, 0]
    d = None
    for i in range(len(p) - 1):
        ab = p[i + 1] - p[i]
        x, y, z = g.X - p[i][0], g.Y - p[i][1], g.Z - p[i][2]
        t = np.clip((x * ab[0] + y * ab[1] + z * ab[2]) / float(ab @ ab), 0, 1)
        e = np.sqrt((x - ab[0] * t) ** 2 + (y - ab[1] * t) ** 2 + (z - ab[2] * t) ** 2) - (r[i] + (r[i + 1] - r[i]) * t)
        d = e if d is None else np.minimum(d, e)
    return d.astype(np.float32)


def spline(pts, n):
    p = np.array(pts, np.float32)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    m = len(p) - 3
    u = np.linspace(0, m - 1e-4, n)
    i = u.astype(int)
    t = (u - i)[:, None].astype(np.float32)
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def both(fn):
    """Spiegelbildlich auf beiden Seiten: fn(s) mit s = -1 / +1, hart vereinigt."""
    return np.minimum(fn(-1), fn(1))


class Frame:
    """Die Punkte eines Gitters in einem gedrehten, verschobenen Achsenkreuz (Ursprung o, Achsen ex/ey/ez): damit lassen sich Formen
    schräg im Raum bauen (Hände), ohne ihre Maße umzurechnen."""

    def __init__(self, g, o, ex, ey, ez):
        d = (g.X - o[0], g.Y - o[1], g.Z - o[2])
        self.X, self.Y, self.Z = (sum(d[i] * float(e[i]) for i in range(3)) for e in (ex, ey, ez))


class Points:
    """Punktwolke (N, 3) mit derselben Schnittstelle wie ein Gitter, um Formen an beliebigen Stellen auszuwerten."""

    def __init__(self, p):
        self.X, self.Y, self.Z = p[:, 0], p[:, 1], p[:, 2]
