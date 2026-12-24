"""Marlos Körper als eine durchgehende Skulptur (Kopf, Rumpf, Arme, Beine, Schwanz) sowie Pfoten,
Ohren, Nase, Augen, Zähne und Zunge. Maße aus docs/konzept/stil_otter_moor_entdecker.png (300 px = 1)."""
import numpy as np
from sdf import Grid, both, cone, cut, ell, tube, union

EYE = (0.196, -0.262, 1.985)       # Mitte des Augapfels (x gespiegelt); nur die Kappe schaut heraus
EYE_R = 0.130
NOSE = (0.0, -0.575, 1.885)
WRIST = (0.690, -0.09, 0.86)
MOUTH = (0.0, -0.46, 1.676)
MOUTH_R, SMILE = (0.300, 0.22, 0.126), 2.0   # Halbachsen der Mundhöhle, Bogen der Mundwinkel


def fur_body(h=0.0085):
    g = Grid((-1.0, -0.75, -0.04), (1.0, 1.6, 2.45), h)
    # Rumpf: Hals, Brust, Bauch, breite Hüfte
    t = ell(g, (0, 0.03, 1.22), (0.375, 0.305, 0.38))
    t = union(t, ell(g, (0, 0.04, 1.47), (0.395, 0.330, 0.21)), 0.13)
    t = union(t, ell(g, (0, 0.0, 0.84), (0.400, 0.355, 0.42)), 0.14)
    t = union(t, ell(g, (0, 0.06, 0.52), (0.470, 0.390, 0.33)), 0.14)
    t = union(t, both(lambda s: cone(g, (s * 0.26, 0.03, 0.42), (s * 0.285, 0.0, 0.165), 0.220, 0.140)), 0.07)
    t = union(t, tube(g, [(0, 0.25, 0.50), (0, 0.55, 0.33), (0, 0.86, 0.27), (0, 1.13, 0.37), (0, 1.29, 0.61), (0, 1.33, 0.86), (0, 1.29, 1.03)],
                      [0.21, 0.195, 0.185, 0.165, 0.130, 0.085, 0.036]), 0.13)
    t = union(t, both(lambda s: tube(g, [(s * 0.24, 0.05, 1.33), (s * 0.43, 0.06, 1.17), (s * 0.58, 0.03, 1.00), WRIST_AT(s)],
                                     [0.135, 0.142, 0.138, 0.105], 14)), 0.08)
    # Kopf: Schädel, breite Wangen, Kinn, Nasenrücken
    k = ell(g, (0, 0.03, 1.98), (0.435, 0.42, 0.37))
    k = union(k, ell(g, (0, -0.02, 1.74), (0.54, 0.44, 0.285)), 0.13)
    k = union(k, ell(g, (0, -0.33, 1.605), (0.25, 0.185, 0.125)), 0.08)
    k = union(k, ell(g, (0, -0.42, 1.90), (0.115, 0.13, 0.095)), 0.09)
    # Augenhöhlen (Augapfel + Luft), Mundhöhle mit hochgezogenen Winkeln, darüber die Schnauzenpolster
    k = cut(k, both(lambda s: ell(g, (s * EYE[0], EYE[1], EYE[2]), (EYE_R + 0.004,) * 3)), 0.016)
    k = cut(k, ell(g, MOUTH, MOUTH_R, bend=SMILE), 0.020)
    k = union(k, both(lambda s: ell(g, (s * 0.122, -0.462, 1.780), (0.172, 0.142, 0.106))), 0.030)
    return g.mesh(union(t, k, 0.10))


def WRIST_AT(s):
    return (s * WRIST[0], WRIST[1], WRIST[2])


def paws(h=0.005):
    """Dunkle Hände (rechte Seite, wird gespiegelt): Handteller, vier Finger, Daumen."""
    g = Grid((0.50, -0.42, 0.50), (0.98, 0.16, 1.02), h)
    d = cone(g, WRIST, (0.755, -0.125, 0.775), 0.098, 0.098)
    tips = [((0.810, -0.055, 0.725), (0.838, -0.060, 0.640), 0.045), ((0.805, -0.125, 0.715), (0.836, -0.145, 0.620), 0.047),
            ((0.785, -0.190, 0.715), (0.806, -0.225, 0.630), 0.045)]
    for a, b, r in tips:
        d = union(d, cone(g, a, b, r, r * 0.86), 0.022)
    d = union(d, cone(g, (0.705, -0.185, 0.785), (0.680, -0.262, 0.725), 0.046, 0.039), 0.025)
    return g.mesh(d)


def foot(h=0.005):
    """Fuß (rechte Seite) mit vier runden Zehen."""
    g = Grid((0.06, -0.42, 0.0), (0.56, 0.22, 0.24), h)
    d = ell(g, (0.295, -0.08, 0.062), (0.145, 0.205, 0.075))
    for i, (x, y) in enumerate(((0.185, -0.255), (0.255, -0.295), (0.330, -0.295), (0.402, -0.255))):
        d = union(d, ell(g, (x, y, 0.052), (0.042, 0.062, 0.050)), 0.022)
    d = np.maximum(d, 0.006 - g.Z)
    return g.mesh(d)


def ear(h=0.004):
    g = Grid((0.36, -0.14, 1.84), (0.66, 0.18, 2.16), h)
    d = ell(g, (0.482, 0.02, 1.985), (0.080, 0.064, 0.094))
    d = cut(d, ell(g, (0.512, -0.048, 1.985), (0.050, 0.050, 0.060)), 0.018)
    return g.mesh(d)


def nose(h=0.004):
    g = Grid((-0.17, -0.70, 1.76), (0.17, -0.42, 2.0), h)
    d = ell(g, (0, NOSE[1] + 0.02, NOSE[2] + 0.016), (0.124, 0.082, 0.062))
    d = union(d, ell(g, (0, NOSE[1] + 0.022, NOSE[2] - 0.03), (0.064, 0.070, 0.054)), 0.05)
    d = cut(d, both(lambda s: ell(g, (s * 0.062, NOSE[1] - 0.045, NOSE[2] - 0.018), (0.018, 0.03, 0.014))), 0.012)
    return g.mesh(d)


def tongue(h=0.005):
    g = Grid((-0.2, -0.6, 1.5), (0.2, -0.2, 1.75), h)
    d = ell(g, (0, -0.370, 1.578), (0.120, 0.135, 0.055))
    d = cut(d, cone(g, (0, -0.62, 1.668), (0, -0.3, 1.668), 0.012, 0.012), 0.015)
    return g.mesh(d)
