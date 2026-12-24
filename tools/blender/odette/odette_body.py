"""Odettes Körper nach docs/konzept/odette/ (234 px = 1): Kopf, Schnabel, Hals, Rumpf und Schenkel als EINE Skulptur.
Der Schnabel wächst glatt aus der Stirn; die Mundlinie entsteht dort, wo er auf Wange und Kinn trifft."""
import math

import numpy as np
from sdf import Grid, both, cone, cut, ell, spline, tube, union

WIDE = 1.12                                           # Kopf in der Breite gegenüber den ersten Messwerten
AIM = (0.151, 1.572)                                  # Mitte der Augenöffnung in der Ansicht von vorn (x, z)
EYE = (0.131, -0.082, 1.570)                          # Mittelpunkt des Augapfels: liegt vertieft hinter Stirn und Schnabelwurzel
EYE_R = 0.109
LID = (0.078, 0.038, 0.055, math.radians(17))         # halbe Breite, Höhe oben, Höhe unten, Neigung (außen höher)


class Points:
    """Punktwolke mit derselben Schnittstelle wie Grid, um die Formeln an beliebigen Stellen auszuwerten."""

    def __init__(self, p):
        self.X, self.Y, self.Z = p[:, 0].astype(np.float32), p[:, 1].astype(np.float32), p[:, 2].astype(np.float32)


def almond(g, s, grow=0.0):
    """Mandelform des Auges in der Ansicht von vorn (< 0 = Öffnung)."""
    w, t, b, a = LID
    x, z = (g.X * s - AIM[0]), g.Z - AIM[1]
    x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    ro, ru = (w * w + t * t) / (2 * t), (w * w + b * b) / (2 * b)
    return np.maximum(np.sqrt((x + 0.006) ** 2 + (z - t + ro) ** 2) - ro, np.sqrt((x - 0.004) ** 2 + (z + b - ru) ** 2) - ru) - grow


def face(g):
    """Birnenförmiger Kopf: schmaler Oberkopf, volle Wangen, weiches Kinn; Augenhöhlen eingedrückt."""
    k = ell(g, (0, 0.022, 1.600), (0.268, 0.240, 0.200))
    k = union(k, ell(g, (0, 0.012, 1.466), (0.292, 0.232, 0.172)), 0.06)
    k = cut(k, both(lambda s: ell(g, (s * 0.164, -0.292, 1.590), (0.092, 0.105, 0.078))), 0.055)            # Augenhöhlen
    k = union(k, both(lambda s: ell(g, (s * EYE[0], EYE[1], EYE[2]), (EYE_R + 0.010,) * 3)), 0.020)           # Lider
    k = union(k, ell(g, (0, -0.128, 1.362), (0.125, 0.118, 0.066)), 0.050)                                    # Unterschnabel und Kinn
    return union(k, both(lambda s: ell(g, (s * 0.170, -0.148, 1.462), (0.060, 0.044, 0.046))), 0.050)       # Bäckchen


RIDGE = ([1.355, 1.373, 1.390, 1.420, 1.450, 1.480, 1.520, 1.560, 1.600, 1.660, 1.720], [.274, .290, .294, .291, .284, .271, .254, .234, .220, .210, .180])
SIDE = ([1.373, 1.400, 1.425, 1.479, 1.520, 1.572, 1.640], [.276, .270, .246, .204, .197, .180, .170])
WIDTH = ([1.373, 1.385, 1.400, 1.425, 1.450, 1.479, 1.520, 1.572, 1.640], [.011, .020, .036, .070, .098, .116, .092, .056, .040])


def edge(x):
    """Unterkante des Schnabels = Mund: läuft von der Spitze schräg nach oben in die Mundwinkel (ihre rechte Seite höher)."""
    x = x / WIDE
    r = np.interp(np.abs(x), [0, .010, .028, .055, .080, .102, .117, .127, .20], [1.364, 1.374, 1.397, 1.407, 1.424, 1.452, 1.483, 1.512, 1.66])
    l = np.interp(np.abs(x), [0, .010, .028, .055, .080, .102, .117, .127, .20], [1.364, 1.374, 1.395, 1.403, 1.417, 1.441, 1.469, 1.496, 1.66])
    return np.where(x < 0, r, l)


def beak(g):
    """Kurzer, breiter Hakenschnabel als Relief vor dem Gesicht: Grat, Flanken und die Mundkante als untere Begrenzung."""
    ax, rd, sd, wd = np.abs(g.X) / WIDE, np.interp(g.Z, *RIDGE), np.interp(g.Z, *SIDE), np.interp(g.Z, *WIDTH)
    q = ax / wd
    y = np.where(q < 1, sd + (rd - sd) * (1 - np.minimum(q, 1) ** 1.35), sd - (ax - wd) * 1.1)
    front, under = (-y - g.Y) * 0.72, (edge(g.X) - g.Z) * 0.75
    k = 0.012
    m = np.maximum(front, under) + np.maximum(k - np.abs(front - under), 0) ** 2 / (4 * k)
    return np.maximum(np.maximum(m, g.Y + 0.02), g.Z - 1.70).astype(np.float32)


def cranium(g):
    return face(g)


def head(g):
    k = 0.004 + 0.044 * np.clip((g.Z - edge(g.X) - 0.014) / 0.055, 0, 1)      # oben fließend, an der Mundkante scharf
    return union(face(g), beak(g), k)


def mouth_line(n=160):
    """Mundkante auf dem Gesicht, von ihrem rechten zum linken Mundwinkel, mit kleinem Grübchen am Ende."""
    x = np.linspace(-0.123, 0.119, n) * WIDE
    p = np.column_stack([x, np.full(n, -0.60), edge(x) - 0.003])
    for _ in range(90):
        p[:, 1] += 0.7 * head(Points(p))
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
    d = union(torso(g), head(g), 0.040)
    for s in (-1, 1):                                                          # Augen öffnen
        d = cut(d, np.maximum(almond(g, s), np.maximum(g.Y - EYE[1], 0.02 - g.X * s)), 0.004)
    d = cut(d, both(lambda s: ell(g, (s * 0.034, -0.262, 1.532), (0.006, 0.014, 0.004))), 0.005)      # Nasenlöcher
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
