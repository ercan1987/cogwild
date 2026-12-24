"""Odettes Körper nach docs/konzept/odette/ (234 px = 1): Kopf, Schnabel, Hals, Rumpf und Schenkel als EINE Skulptur.
Der Schnabel wächst glatt aus der Stirn; die Mundlinie entsteht dort, wo er auf Wange und Kinn trifft."""
import math

import numpy as np
from sdf import Grid, both, cone, cut, ell, spline, tube, union

EYE = (0.148, -0.104, 1.566)
EYE_R = 0.128
LID = (0.074, 0.037, 0.047, math.radians(13))        # halbe Breite, Höhe oben, Höhe unten, Neigung (außen höher)


class Points:
    """Punktwolke mit derselben Schnittstelle wie Grid, um die Formeln an beliebigen Stellen auszuwerten."""

    def __init__(self, p):
        self.X, self.Y, self.Z = p[:, 0].astype(np.float32), p[:, 1].astype(np.float32), p[:, 2].astype(np.float32)


def almond(g, s, grow=0.0):
    """Mandelform des Auges in der Ansicht von vorn (< 0 = Öffnung)."""
    w, t, b, a = LID
    x, z = (g.X * s - EYE[0]), g.Z - EYE[2]
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    ro, ru = (w * w + t * t) / (2 * t), (w * w + b * b) / (2 * b)
    return np.maximum(np.sqrt((x + 0.006) ** 2 + (z - t + ro) ** 2) - ro, np.sqrt((x - 0.004) ** 2 + (z + b - ru) ** 2) - ru) - grow


def face(g):
    k = ell(g, (0, 0.012, 1.562), (0.262, 0.250, 0.240))
    k = union(k, ell(g, (0, -0.075, 1.462), (0.212, 0.180, 0.135)), 0.07)                      # Wangen
    k = union(k, ell(g, (0, -0.160, 1.386), (0.122, 0.142, 0.090)), 0.06)                      # Kinn
    k = union(k, both(lambda s: ell(g, (s * 0.140, -0.176, 1.478), (0.060, 0.056, 0.046))), 0.045)   # Apfelbäckchen
    return k


def beak(g):
    b = tube(g, [(0, -0.190, 1.660), (0, -0.244, 1.605), (0, -0.300, 1.540), (0, -0.344, 1.468), (0, -0.356, 1.408), (0, -0.342, 1.374)], [0.034, 0.045, 0.057, 0.045, 0.024, 0.005], 40)
    return union(b, both(lambda s: cone(g, (s * 0.060, -0.216, 1.528), (s * 0.014, -0.308, 1.458), 0.036, 0.032)), 0.040)


def cranium(g):
    """Gesicht mit Lidwölbungen, noch ohne Schnabel."""
    return union(face(g), both(lambda s: ell(g, (s * EYE[0], EYE[1], EYE[2]), (EYE_R + 0.009,) * 3)), 0.022)


def head(g, carve=None):
    """carve = Schlauch der Mundlinie: wird VOR dem Schnabel eingekerbt, dessen Haken sich dann darüberlegt."""
    f = cranium(g)
    if carve is not None:
        f = cut(f, carve, 0.005)
    k = 0.005 + 0.055 * np.clip((g.Z - 1.455) / 0.050, 0, 1)
    return union(f, beak(g), k)


MOUTH_R = [(0.000, 1.402), (0.030, 1.404), (0.060, 1.411), (0.088, 1.424), (0.112, 1.443), (0.128, 1.466), (0.133, 1.488)]     # ihre rechte Seite: höher gezogen
MOUTH_L = [(0.030, 1.403), (0.058, 1.408), (0.084, 1.418), (0.104, 1.433), (0.116, 1.452)]


def mouth_line():
    """Schiefes Lächeln: in der Ansicht von vorn gezeichnet und auf das Gesicht projiziert."""
    xz = spline([(-x, z) for x, z in MOUTH_R[::-1]] + MOUTH_L, 140).astype(float)
    p = np.column_stack([xz[:, 0], np.full(140, -0.60), xz[:, 1]])
    for _ in range(90):
        p[:, 1] += 0.8 * cranium(Points(p))
    p[:, 1] = np.convolve(np.pad(p[:, 1], 4, mode="edge"), np.ones(9) / 9, "valid")
    return p


def torso(g):
    b = ell(g, (0, 0.000, 0.940), (0.222, 0.190, 0.220))
    b = union(b, ell(g, (0, -0.030, 0.690), (0.212, 0.205, 0.260)), 0.11)
    b = union(b, ell(g, (0, 0.045, 0.500), (0.190, 0.185, 0.150)), 0.10)
    b = union(b, cone(g, (0, 0.17, 0.50), (0, 0.32, 0.43), 0.100, 0.045), 0.08)
    b = union(b, both(lambda s: tube(g, [(s * 0.105, 0.03, 0.50), (s * 0.135, 0.015, 0.36), (s * 0.150, 0.010, 0.215)], [0.118, 0.090, 0.044], 14)), 0.05)
    return union(b, tube(g, [(0, 0.025, 1.02), (0, 0.045, 1.14), (0, 0.030, 1.26), (0, 0.00, 1.40)], [0.150, 0.108, 0.098, 0.120], 16), 0.09)


def fur_body(h=0.0052):
    g = Grid((-0.34, -0.42, 0.12), (0.34, 0.46, 1.86), h)
    t = np.linspace(0, 1, 47)
    d = union(torso(g), head(g, tube(g, mouth_line()[::3], np.interp(t, [0, .2, .42, .58, .8, 1], [.002, .005, .008, .008, .005, .002]), 80)), 0.045)
    for s in (-1, 1):                                                          # Augen öffnen
        d = cut(d, np.maximum(almond(g, s), np.maximum(g.Y - EYE[1], 0.02 - g.X * s)), 0.004)
    d = cut(d, both(lambda s: ell(g, (s * 0.026, -0.296, 1.588), (0.007, 0.014, 0.005))), 0.006)      # Nasenlöcher
    return g.mesh(d)


def foot(h=0.004):
    """Lauf, drei lange Zehen vorn, eine hinten (linke Seite, wird gespiegelt), leicht nach außen gedreht."""
    g = Grid((0.0, -0.30, 0.0), (0.40, 0.20, 0.32), h)
    a = (0.165, 0.004, 0.046)
    d = tube(g, [(0.150, 0.010, 0.30), (0.152, 0.020, 0.19), (0.160, 0.016, 0.10), a], [0.034, 0.026, 0.027, 0.038], 14)
    for x, y in ((0.090, -0.165), (0.205, -0.215), (0.310, -0.130)):
        m = (a[0] + (x - a[0]) * 0.52, a[1] + (y - a[1]) * 0.52, 0.054)
        d = union(d, tube(g, [a, m, (x, y, 0.024)], [0.030, 0.028, 0.019], 10), 0.014)
        d = union(d, ell(g, m, (0.031, 0.031, 0.026)), 0.012)
    d = union(d, tube(g, [a, (0.155, 0.060, 0.036), (0.145, 0.125, 0.020)], [0.028, 0.024, 0.017], 10), 0.014)
    return g.mesh(np.maximum(d, 0.004 - g.Z))


TOES = ((0.090, -0.165), (0.205, -0.215), (0.310, -0.130), (0.145, 0.125))
