"""Odettes Körper als eine Skulptur (Kopf, Hals, Rumpf, Schenkel), Schnabel, Füße. Maße aus docs/konzept/odette/ (240 px = 1)."""
import numpy as np
from sdf import Grid, both, cone, cut, ell, tube, union

EYE = (0.120, -0.152, 1.548)
EYE_R = 0.090
MOUTH, MOUTH_R, SMILE = (0.0, -0.195, 1.392), (0.150, 0.118, 0.022), 4.2


def fur_body(h=0.006):
    g = Grid((-0.36, -0.40, 0.14), (0.36, 0.52, 1.86), h)
    b = ell(g, (0, 0.000, 0.90), (0.225, 0.205, 0.25))
    b = union(b, ell(g, (0, -0.015, 0.655), (0.240, 0.232, 0.27)), 0.10)
    b = union(b, ell(g, (0, 0.120, 0.520), (0.170, 0.210, 0.165)), 0.10)
    b = union(b, cone(g, (0, 0.20, 0.50), (0, 0.36, 0.41), 0.115, 0.050), 0.08)
    b = union(b, both(lambda s: cone(g, (s * 0.115, 0.01, 0.50), (s * 0.125, 0.005, 0.255), 0.125, 0.052)), 0.06)
    b = union(b, tube(g, [(0, 0.015, 1.00), (0, 0.035, 1.15), (0, 0.020, 1.30), (0, -0.01, 1.42)], [0.165, 0.122, 0.112, 0.130], 16), 0.09)
    k = ell(g, (0, -0.005, 1.560), (0.226, 0.224, 0.215))
    k = union(k, ell(g, (0, -0.050, 1.440), (0.212, 0.182, 0.130)), 0.07)
    k = cut(k, both(lambda s: ell(g, (s * EYE[0], EYE[1], EYE[2]), (EYE_R + 0.003,) * 3)), 0.012)
    k = cut(k, ell(g, MOUTH, MOUTH_R, bend=SMILE), 0.010)
    return g.mesh(union(b, k, 0.06))


def beak_upper(h=0.0035):
    """Großer, gebogener Oberschnabel mit Wachshaut und Nasenlöchern."""
    g = Grid((-0.16, -0.46, 1.27), (0.16, -0.08, 1.68), h)
    d = tube(g, [(0, -0.158, 1.560), (0, -0.224, 1.536), (0, -0.282, 1.484), (0, -0.302, 1.422), (0, -0.288, 1.368)], [0.050, 0.066, 0.056, 0.033, 0.010], 30)
    d = union(d, both(lambda s: ell(g, (s * 0.040, -0.198, 1.462), (0.056, 0.074, 0.038))), 0.045)
    d = cut(d, both(lambda s: ell(g, (s * 0.030, -0.272, 1.553), (0.008, 0.012, 0.007))), 0.008)
    d = cut(d, ell(g, (0, -0.190, 1.386), (0.155, 0.090, 0.044), bend=3.6), 0.012)
    return g.mesh(d)


def beak_lower(h=0.0035):
    g = Grid((-0.13, -0.36, 1.28), (0.13, -0.08, 1.44), h)
    d = ell(g, (0, -0.182, 1.368), (0.066, 0.086, 0.034), bend=3.0)
    d = cut(d, ell(g, (0, -0.186, 1.397), (0.054, 0.072, 0.024), bend=3.0), 0.010)
    return g.mesh(d)


def tongue(h=0.0035):
    g = Grid((-0.09, -0.32, 1.33), (0.09, -0.08, 1.44), h)
    return g.mesh(ell(g, (0, -0.174, 1.380), (0.038, 0.060, 0.014)))


def foot(h=0.004):
    """Lauf, drei Zehen vorn, eine hinten (rechte Seite, wird gespiegelt)."""
    g = Grid((0.0, -0.24, 0.0), (0.30, 0.20, 0.34), h)
    a = (0.130, 0.006, 0.042)
    d = tube(g, [(0.125, 0.005, 0.32), (0.126, 0.012, 0.19), (0.130, 0.012, 0.09), a], [0.030, 0.025, 0.026, 0.034], 14)
    for x, y in ((0.055, -0.120), (0.142, -0.165), (0.222, -0.110)):
        m = (a[0] + (x - a[0]) * 0.55, a[1] + (y - a[1]) * 0.55, 0.044)
        d = union(d, tube(g, [a, m, (x, y, 0.022)], [0.026, 0.025, 0.018], 10), 0.014)
    d = union(d, tube(g, [a, (0.128, 0.060, 0.034), (0.124, 0.115, 0.020)], [0.026, 0.022, 0.016], 10), 0.014)
    return g.mesh(np.maximum(d, 0.004 - g.Z))
