"""Marlos Arme, Hände, Füße und Schweif in der Haltung der Vorlage: Seine Rechte greift vor der Brust den Rucksackgurt, die Linke
stützt sich in die Hüfte, der Schweif schwingt an seiner rechten Seite nach vorn. Gelenke als Punktfolgen (x < 0 = seine rechte Seite)."""
import numpy as np

import pose
from sdf import Frame, Grid, cone, ell, tube, union

ARMS = {-1: [(-0.25, 0.05, 1.345), (-0.375, 0.07, 1.20), (-0.400, 0.0, 1.04), (-0.380, -0.19, 1.07), (-0.345, -0.31, 1.135)],      # Schulter .. Handgelenk
        1: [(0.25, 0.05, 1.345), (0.39, 0.10, 1.235), (0.490, 0.13, 1.10), (0.455, 0.08, 0.97), (0.400, 0.0, 0.885)]}
THICK = [0.118, 0.108, 0.097, 0.089, 0.080]
HANDS = {-1: ((0.75, -0.35, 0.56), (-0.30, -0.85, 0.43)), 1: ((-0.20, 0.45, -0.87), (0.85, -0.40, -0.35))}       # je Seite: Richtung der Finger, Handrücken
TAIL = [(0.0, 0.26, 0.48), (-0.17, 0.50, 0.30), (-0.40, 0.52, 0.17), (-0.59, 0.34, 0.19), (-0.685, 0.16, 0.38), (-0.715, 0.07, 0.56), (-0.740, 0.04, 0.660), (-0.755, 0.03, 0.705)]
TAIL_R = [0.21, 0.185, 0.155, 0.128, 0.100, 0.058, 0.026, 0.006]
if pose.GAME:                                         # Spielhaltung: Arme hängen frei neben dem Körper, Schweif liegt mittig nach hinten
    ARMS = {s: [(s * 0.25, 0.05, 1.345), (s * 0.42, 0.05, 1.20), (s * 0.53, 0.04, 1.02), (s * 0.575, 0.0, 0.87), (s * 0.60, -0.03, 0.74)] for s in (-1, 1)}
    HANDS = {s: ((s * 0.25, -0.15, -0.95), (s * 0.95, 0.05, 0.25)) for s in (-1, 1)}
    TAIL = [(0.0, 0.26, 0.48), (0.0, 0.50, 0.32), (0.0, 0.74, 0.20), (0.0, 0.96, 0.15), (0.0, 1.15, 0.16), (0.0, 1.30, 0.21), (0.0, 1.40, 0.27), (0.0, 1.455, 0.31)]
TOES = ((0.195, -0.270), (0.275, -0.315), (0.360, -0.315), (0.440, -0.270))


def arms(g):
    d = tube(g, ARMS[-1], THICK, 16)
    return np.minimum(d, tube(g, ARMS[1], THICK, 16))


def tail(g):
    return tube(g, TAIL, TAIL_R, 30)


def parts(p):
    """Zu Punkten der Oberfläche: 1 = rechter Arm, 2 = linker Arm, 3 = Schweif, 0 = Rest (für getrennte Abwicklung der Textur)."""
    from sdf import Points
    g = Points(p)
    arm = np.minimum(tube(g, ARMS[-1][1:], THICK[1:], 14), tube(g, ARMS[1][1:], THICK[1:], 14)) < 0.03
    return np.where(arm, np.where(p[:, 0] < 0, 1, 2), np.where((tail(g) < 0.03) & (p[:, 1] > 0.12) & (p[:, 2] < 0.85), 3, 0))


def axes(s):
    a, b = (np.array(v, float) for v in HANDS[s])
    a /= np.linalg.norm(a)
    b = b - a * (a @ b)
    b /= np.linalg.norm(b)
    return a, np.cross(b, a), b


def paw_field(g, s):
    """Hand am Handgelenk der Seite s als Form: Handteller, drei Finger, Daumen (zeigt zur Körpermitte)."""
    f = Frame(g, np.array(ARMS[s][-1]), *axes(s))      # x = entlang der Finger, y = quer, z = Handrücken
    d = cone(f, (0, 0, 0), (0.080, 0, -0.005), 0.086, 0.088)
    for y in (-0.054, 0.0, 0.054):
        d = union(d, cone(f, (0.108, y, -0.010), (0.185 - abs(y) * 0.25, y * 1.12, -0.052), 0.041, 0.036), 0.020)
    return union(d, cone(f, (0.030, s * -0.074, -0.018), (0.090, s * -0.130, -0.048), 0.040, 0.034), 0.022)


def paw(s, h=0.005):
    w = np.array(ARMS[s][-1])
    g = Grid(w - 0.30, w + 0.30, h)
    return g.mesh(paw_field(g, s))


def foot_field(g):
    """Fuß (seine linke Seite, x > 0) mit vier runden Zehen als Form."""
    d = ell(g, (0.318, -0.08, 0.066), (0.162, 0.215, 0.080))
    for x, y in TOES:
        d = union(d, ell(g, (x, y, 0.056), (0.046, 0.066, 0.054)), 0.024)
    return np.maximum(d, 0.006 - g.Z)


def foot(h=0.005):
    g = Grid((0.06, -0.46, 0.0), (0.62, 0.22, 0.26), h)
    return g.mesh(foot_field(g))
