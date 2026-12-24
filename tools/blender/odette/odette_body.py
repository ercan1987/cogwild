"""Odettes Körper nach docs/konzept/odette/: Kopf, Schnabel, Hals, Rumpf und Schenkel als EINE Skulptur. Rumpf in Körpermaßen
(234 px = 1), Kopf in den Maßen des Gesichtsausschnitts (odette_scale). Die Kopfform folgt dem Umriss der Vorlage
(vorlage_vorschau.py umriss). Der Schnabel ist ein schmaler Haken wie eine Nase; die Mundlinie ist die Unterkante der Oberlippe."""
import math

import numpy as np
from odette_scale import HEAD_PIVOT, HEAD_SCALE, NECK, Settled, settle, settled, unsettle  # noqa: F401 – gehören zur Körperform, stehen aber für sich
from sdf import Grid, both, cone, cut, ell, spline, tube, union

AIM = (0.161, 1.578)                                  # Mitte der Augenöffnung von vorn (x, z) – mit vorlage_messen.py an der Vorlage gemessen
EYE = (0.148, -0.075, 1.584)                          # Mittelpunkt des Augapfels: liegt vertieft hinter Stirn und Schnabelwurzel
EYE_R = 0.115
LID = (0.083, 0.035, 0.058, math.radians(7.4))        # halbe Breite, Höhe oben (flach unter dem Lidstrich), Höhe unten (rund), Neigung (außen höher)
TOP, LOW = 2.6, 2.0                                   # Form der Lidbögen: oben fast gerade mit runden Ecken, unten ein Halbkreis
POSE, PIVOT = (math.radians(-4), math.radians(2), math.radians(2)), (0, 0.03, 1.27)      # Kopfhaltung: Neigung, Drehung, Nicken um den Halsansatz


class Points:
    """Punktwolke mit derselben Schnittstelle wie Grid, um die Formeln an beliebigen Stellen auszuwerten."""

    def __init__(self, p):
        self.X, self.Y, self.Z = p[:, 0].astype(np.float32), p[:, 1].astype(np.float32), p[:, 2].astype(np.float32)


def lid_axes(x, z, s):
    """Achsen der Augenöffnung: u nach außen, v nach oben (um die Neigung gedreht)."""
    x, z = x * s - AIM[0], z - AIM[1]
    return x * math.cos(LID[3]) + z * math.sin(LID[3]), -x * math.sin(LID[3]) + z * math.cos(LID[3])


def lid_top(u):
    """Höhe der oberen Lidkante über der Augenachse."""
    return LID[1] * np.clip(1 - (np.abs(u) / LID[0]) ** TOP, 0, 1) ** (1 / TOP)


def almond(g, s, grow=0.0):
    """Augenöffnung in der Ansicht von vorn (< 0 = offen): großes rundes Auge, oben vom schweren Lid gerade abgeschnitten."""
    w, t, b, _a = LID
    u, v = lid_axes(g.X, g.Z, s)
    r = np.sqrt(u * u + v * v) + 1e-9
    h, n = np.where(v > 0, t, b), np.where(v > 0, TOP, LOW)
    rim = np.maximum((np.abs(u) / r / w) ** n + (np.abs(v) / r / h) ** n, 1e-6) ** (-1 / n)       # Abstand der Kante von der Mitte in dieser Richtung
    return (r - rim - grow).astype(np.float32)


def melt(a, b, k):
    """Weiche Vereinigung wie sdf.union, aber krümmungsstetig: am Rand des Übergangs bleibt keine sichtbare Kante im glatten Gesicht."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * h * k / 6


def dish(a, b, k):
    """b aus a herausnehmen (Mulde), krümmungsstetig gerundet."""
    return -melt(-a, b, k)


def face(g):
    """Kopfform nach dem Umriss der Vorlage: hohe, breite Stirn, breite Gesichtsmaske (Schläfen, Wangen), schmaler Hinterkopf,
    unten ein voller Kiefer, der in den Hals läuft; Augenhöhlen eingedrückt, Lider gewölbt."""
    k = ell(g, (0, 0.020, 1.605), (0.236, 0.235, 0.215))                                                      # Hinterkopf und Scheitel
    k = melt(k, ell(g, (0, -0.005, 1.470), (0.308, 0.215, 0.225)), 0.09)                                      # Wangen- und Kieferpartie
    k = melt(k, both(lambda s: ell(g, (s * 0.105, -0.070, 1.550), (0.174, 0.135, 0.235))), 0.09)             # Gesichtsmaske
    k = melt(k, ell(g, (0, -0.103, 1.712), (0.2375, 0.125, 0.118)), 0.075)                                     # hohe, breite Stirn
    k = melt(k, both(lambda s: ell(g, (s * 0.150, -0.090, 1.402), (0.121, 0.100, 0.072))), 0.045)            # Wangen unten, vorn voll
    k = melt(k, both(lambda s: ell(g, (s * 0.094, -0.040, 1.300), (0.084, 0.090, 0.054))), 0.0375)           # Kieferwinkel
    k = melt(k, both(lambda s: ell(g, (s * 0.168, 0.040, 1.475), (0.124, 0.120, 0.150))), 0.06)              # volles Gefieder hinter den Wangen
    k = melt(k, ell(g, (0, 0.060, 1.276), (0.162, 0.135, 0.064)), 0.045)                                      # Gefiederkragen im Nacken
    k = dish(k, both(lambda s: ell(g, (s * 0.172, -0.292, 1.594), (0.094, 0.105, 0.078))), 0.0825)           # Augenhöhlen
    k = melt(k, both(lambda s: ell(g, (s * EYE[0], EYE[1], EYE[2]), (EYE_R + 0.010,) * 3)), 0.030)            # Lider
    k = melt(k, ell(g, (0, -0.128, 1.362), (0.125, 0.118, 0.066)), 0.075)                                     # Unterschnabel und Kinn
    return melt(k, both(lambda s: ell(g, (s * 0.172, -0.148, 1.462), (0.060, 0.044, 0.046))), 0.075).astype(np.float32)       # Bäckchen


# Schnabel über der Höhe z: Tiefe des Grats, halbe Breite (dort ist die Wand halb so tief wie der Grat), Steilheit der Wände
BZ = [1.368, 1.385, 1.395, 1.410, 1.425, 1.445, 1.470, 1.500, 1.530, 1.560, 1.600, 1.660, 1.720]
RIDGE = (BZ, [.270, .291, .299, .304, .307, .305, .296, .270, .251, .236, .222, .202, .150])
HOOK = (BZ, [.021, .025, .030, .039, .050, .066, .082, .092, .094, .094, .096, .100, .100])
STEEP = (BZ, [3.2, 3.2, 3.2, 3.2, 3.2, 3.0, 2.7, 2.3, 2.0, 2.0, 2.0, 2.0, 2.0])
TIP = 0.276                                           # Tiefe der Hakenspitze


def edge(x):
    """Mundlinie: von der Hakenspitze nach außen in die Mundwinkel; ihr rechter Mundwinkel ist höher gezogen (schiefes Lächeln)."""
    r = np.interp(-x, [0, .005, .014, .030, .052, .075, .096, .118, .134, .142, .20], [1.372, 1.378, 1.403, 1.412, 1.420, 1.432, 1.447, 1.465, 1.482, 1.492, 1.66])
    l = np.interp(x, [0, .005, .014, .030, .052, .075, .096, .127, .135, .20], [1.372, 1.378, 1.401, 1.410, 1.419, 1.428, 1.440, 1.460, 1.468, 1.66])
    return np.where(x < 0, r, l)


def hook(g):
    """Schmaler Hakenschnabel wie eine Nase: runder Grat, steile Wände, kleine überhängende Spitze; oben wächst er breit aus der Stirn."""
    ax, rd, hw, n = np.abs(g.X), np.interp(g.Z, *RIDGE), np.interp(g.Z, *HOOK), np.interp(g.Z, *STEEP)
    depth = rd * np.exp(-0.6931 * (ax / hw) ** n)                             # Wände laufen tief in den Kopf, damit nichts durchdrückt
    under = edge(g.X) + 0.35 * np.clip(TIP + g.Y, 0, 0.06)                    # die Unterseite steigt hinter der Spitze an
    front, low = (-depth - g.Y) * 0.55, (under - g.Z) * 0.8
    k = 0.007
    m = np.maximum(front, low) + np.maximum(k - np.abs(front - low), 0) ** 2 / (4 * k)
    m = np.maximum(np.maximum(m, g.Y + 0.02), g.Z - 1.76)
    return np.maximum(m, ax - 0.17).astype(np.float32)                        # seitlich endet er: sonst bläht sein Feld die Schläfen auf


def beak(g):
    return hook(g)


def head(g):
    f = face(g)
    ax = np.abs(g.X)
    rise = 0.013 * np.interp(g.X, [-0.03, 0.03], [1.0, 0.25]) * np.clip((0.152 - ax) / 0.035, 0, 1) * np.clip((1.52 - g.Z) / 0.05, 0, 1)
    lip = union(f, np.maximum(f - rise, (edge(g.X) - g.Z) * 0.75), 0.0025)    # Oberlippe: ihre Unterkante ist das Lächeln (rechts kräftig, links angedeutet)
    d = f + (lip - f) * np.clip(rise / 0.003, 0, 1)                           # nur am Mund – sonst liefe die Stufe als feine Kante bis zur Schläfe
    k = 0.014 + 0.036 * np.clip((g.Z - 1.455) / 0.07, 0, 1)                   # Haken wächst weich aus dem Gesicht, an der Wurzel ganz fließend
    return union(d, hook(g), k)


def mouth_line(n=200):
    """Mundlinie auf dem Gesicht, von ihrem rechten zum linken Mundwinkel."""
    x = np.linspace(-0.137, 0.135, n)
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
    return union(b, tube(g, [(0, 0.025, 1.02), (0.008, 0.045, 1.14), (0.014, 0.030, 1.26), (0.010, 0.00, 1.40)], [0.152, 0.126, 0.120, 0.130], 16), 0.09)


def fur_body(h=0.0052):
    g = Grid((-0.34, -0.42, 0.12), (0.34, 0.46, 1.86), h)
    w = Settled(g)
    d = union(torso(w) / w.s, head(g), 0.040)                                  # Rumpf in Körpermaßen, Kopf in den Maßen des Gesichtsausschnitts
    for s in (-1, 1):                                                          # Augen öffnen
        d = cut(d, np.maximum(almond(g, s), np.maximum(g.Y - EYE[1], 0.02 - g.X * s)), 0.004)
    d = cut(d, both(lambda s: ell(g, (s * 0.031, -0.250, 1.534), (0.006, 0.014, 0.0045))), 0.004)     # Nasenlöcher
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
