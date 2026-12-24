"""Odettes Körper nach docs/konzept/odette/: Kopf, Schnabel, Hals, Rumpf und Schenkel als EINE Skulptur. Rumpf in Körpermaßen
(234 px = 1), Kopf in den Maßen des Gesichtsausschnitts (odette_scale). Die Kopfform folgt dem Umriss der Vorlage
(vorlage_vorschau.py umriss). Der Schnabel (odette_beak) wächst als Vorsprung aus der Gesichtsfläche; seine Schneide ist die Mundlinie der Vorlage."""
import math
from functools import lru_cache

import numpy as np
from odette_beak import CORNERS, NOSTRIL, edge, offset  # noqa: F401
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


class Pushed:
    """Dieselben Punkte, vorn um den Vorsprung des Schnabels nach hinten versetzt: die Gesichtsfläche wandert dort um ihn nach vorn."""

    def __init__(self, g):
        self.X, self.Z = g.X, g.Z
        self.Y = g.Y + offset(g.X, g.Z) * np.clip((-g.Y - 0.05) / 0.08, 0, 1)


@lru_cache(maxsize=None)
def face_depth(x, z):
    """Tiefe (y) der Gesichtsfläche ohne Schnabel an einer Stelle – dort sitzt, was in den Schnabel geschnitten wird."""
    p = np.array([[x, -0.60, z]])
    for _ in range(160):
        p[:, 1] += 0.45 * face(Points(p))
    return float(p[0, 1])


def head(g):
    """Kopf mit Schnabel (odette_beak) und Nasenlöchern an der Schnabelwurzel."""
    p, deep = Pushed(g), face_depth(*NOSTRIL)
    return cut(face(p), both(lambda s: ell(p, (s * NOSTRIL[0], deep, NOSTRIL[1]), (0.0050, 0.006, 0.0045))), 0.004)


def mouth_line(n=400):
    """Mundlinie in der Fuge zwischen Ober- und Unterschnabel, von ihrem rechten zum linken Mundwinkel."""
    x = np.linspace(*CORNERS, n)
    p = np.column_stack([x, np.full(n, -0.60), edge(x) - 0.006])
    for _ in range(160):
        p[:, 1] += 0.45 * head(Points(p))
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
