"""Marlos Körper als eine durchgehende Skulptur (Kopf, Rumpf, Arme, Beine, Schweif) sowie Ohren, Nase und Zunge.
Maße aus docs/konzept/stil_otter_moor_entdecker.png (300 px = 1); Gegenprobe: vorlage_marlo.py. Kopfteile stehen in Kopfmaßen (pose.py)."""
import limbs
import pose
from sdf import Grid, both, cone, cut, ell, union

EYE = (0.200, -0.283, 1.990)       # Mitte des Augapfels (x gespiegelt); nur die Kappe schaut heraus
EYE_R = 0.105
NOSE = (0.0, -0.575, 1.897)
MOUTH = (0.0, -0.46, 1.700)
NOSTRIL = (0.066, NOSE[1] - 0.048, NOSE[2] - 0.006)
MOUTH_R, SMILE = (0.262, 0.22, 0.105), 1.55   # Halbachsen der Mundhöhle, Bogen der Mundwinkel
EAR_DISH = (0.512, -0.048, 1.985)        # Mitte der Ohrmulde (x gespiegelt)
PAD = ((0.128, -0.462, 1.812), (0.158, 0.142, 0.095))     # Schnauzenpolster (x gespiegelt): Mitte, Halbachsen


CHEST = (((0, 0.03, 1.22), (0.360, 0.300, 0.38)), ((0, 0.04, 1.47), (0.338, 0.320, 0.21)))       # Brust, Schultern: (Mitte, Halbachsen)
HIPS = (((0, 0.0, 0.84), (0.378, 0.345, 0.42)), ((0, 0.06, 0.52), (0.418, 0.380, 0.33)))         # Bauch, Becken
LEG = ((0.26, 0.03, 0.42), (0.300, 0.0, 0.165), 0.192, 0.140)                                     # Bein (x gespiegelt): Hüfte, Knöchel, Radien


def leg(g, s):
    return cone(g, (s * LEG[0][0], LEG[0][1], LEG[0][2]), (s * LEG[1][0], LEG[1][1], LEG[1][2]), LEG[2], LEG[3])


def torso(g):
    """Rumpf mit Beinen, Armen und Schweif (limbs.py)."""
    t = union(ell(g, *CHEST[0]), ell(g, *CHEST[1]), 0.13)
    t = union(t, ell(g, *HIPS[0]), 0.14)
    t = union(t, ell(g, *HIPS[1]), 0.14)
    t = union(t, both(lambda s: leg(g, s)), 0.07)
    t = union(t, limbs.tail(g), 0.13)
    return union(t, limbs.arms(g), 0.08)


def skull(g):
    """Kopf ohne Öffnungen: Schädel, breite Wangen, Kinn, Nasenrücken."""
    k = ell(g, (0, 0.03, 1.98), (0.44, 0.42, 0.44))
    k = union(k, ell(g, (0, -0.02, 1.750), (0.535, 0.44, 0.252)), 0.13)
    k = union(k, ell(g, (0, -0.33, 1.605), (0.25, 0.185, 0.125)), 0.08)
    return union(k, ell(g, (0, -0.42, 1.91), (0.115, 0.13, 0.095)), 0.09)


def head(g):
    """Kopf in Kopfmaßen: Augenhöhlen, Mundhöhle mit hochgezogenen Winkeln, darüber die Schnauzenpolster."""
    k = cut(skull(g), both(lambda s: ell(g, (s * EYE[0], EYE[1], EYE[2]), (EYE_R + 0.004,) * 3)), 0.016)
    k = cut(k, ell(g, MOUTH, MOUTH_R, bend=SMILE), 0.020)
    return union(k, both(lambda s: ell(g, (s * PAD[0][0], PAD[0][1], PAD[0][2]), PAD[1])), 0.030)


def field(g):
    """Der ganze Fellkörper in seiner Haltung: Rumpf, dazu der Kopf, leicht gedreht (pose.py)."""
    return union(torso(g), head(pose.Unturned(g)), 0.10)


def fur_body(h=0.0085):
    g = Grid((-1.0, -0.75, -0.04), (1.0, 1.7 if pose.GAME else 1.0, 2.45), h)        # in Spielhaltung reicht der Schweif weit nach hinten
    return g.mesh(field(g))


def ear_field(g):
    """Ohr (seine linke Seite, x > 0) in Kopfmaßen: runde Muschel mit Mulde nach vorn außen."""
    d = ell(g, (0.482, 0.02, 1.985), (0.080, 0.064, 0.094))
    return cut(d, ell(g, (EAR_DISH[0], EAR_DISH[1], EAR_DISH[2]), (0.050, 0.050, 0.060)), 0.018)


def ear(h=0.004):
    g = Grid((0.36, -0.14, 1.84), (0.66, 0.18, 2.16), h)
    return g.mesh(ear_field(g))


def nose(h=0.004):
    g = Grid((-0.17, -0.70, 1.77), (0.17, -0.42, 2.02), h)
    d = ell(g, (0, NOSE[1] + 0.02, NOSE[2] + 0.016), (0.113, 0.080, 0.058))
    d = union(d, ell(g, (0, NOSE[1] + 0.022, NOSE[2] - 0.022), (0.060, 0.068, 0.044)), 0.05)
    d = cut(d, both(lambda s: ell(g, (s * NOSTRIL[0], NOSTRIL[1], NOSTRIL[2]), (0.019, 0.03, 0.014))), 0.012)
    return g.mesh(d)


def tongue(h=0.005):
    g = Grid((-0.2, -0.6, 1.5), (0.2, -0.2, 1.78), h)
    d = ell(g, (0, -0.375, 1.612), (0.122, 0.135, 0.060))
    d = cut(d, cone(g, (0, -0.62, 1.707), (0, -0.3, 1.707), 0.012, 0.012), 0.015)
    return g.mesh(d)
