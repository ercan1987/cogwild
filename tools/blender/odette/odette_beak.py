"""Odettes Schnabel (Maße des Gesichtsausschnitts): der Oberschnabel wölbt sich als breite Kuppel von der Schnabelwurzel zwischen
den Augen bis zur Hakenspitze, der Unterschnabel sitzt als kleinere Kuppel darunter. Die Mundlinie der Vorlage (schiefes Lächeln)
ist die Schneide zwischen beiden: der Oberschnabel steht dort über, am meisten an der Spitze. Gebaut wird er nicht als eigenes
Teil, sondern als Vorsprung der Gesichtsfläche (offset) – so wächst er ohne Naht aus dem Gesicht und lässt die Augen unberührt."""
import numpy as np
from scipy.interpolate import PchipInterpolator

# Oberschnabel über der Höhe z: Vorsprung des Firsts vor der Gesichtsfläche und halbe Breite, an der er ins Gesicht ausläuft
BZ = [1.340, 1.380, 1.390, 1.405, 1.430, 1.460, 1.490, 1.520, 1.550, 1.580, 1.610, 1.640, 1.700]
CULMEN = PchipInterpolator(BZ, [.030, .058, .078, .096, .105, .103, .092, .077, .057, .034, .013, .000, .000])
SPAN = PchipInterpolator(BZ, [.165, .165, .165, .165, .165, .163, .155, .136, .110, .080, .058, .042, .042])
CORNERS = (-0.127, 0.135)                             # Mundwinkel: ihr rechter, ihr linker
# An der Vorlage abgegriffen (vorlage_abgreifen.py prüft sie nach): Nasenlöcher (|x|, Höhe), Sommersprosse neben dem Schnabel, Grübchen links
NOSTRIL, FRECKLE, DIMPLE = (0.0394, 1.5335), (-0.0662, 1.516), (0.1214, 1.4562)
# Mundlinie (Schneide): Höhe über |x|, ihre rechte und ihre linke Seite. Die rechte ist an der Vorlage abgegriffen: zu jedem Bildpunkt
# der Linie die Stelle, an der die Fuge unter dem Oberschnabel genau dort erscheint. Die linke zeigt die Vorlage nicht (nur das Grübchen).
EDGE_R = PchipInterpolator([0, .0106, .0229, .0372, .0489, .0584, .0667, .0743, .0818, .0891, .0964, .1038, .1112, .1186, .1287, .137, .20],
                           [1.382, 1.3962, 1.4044, 1.4121, 1.4181, 1.4226, 1.4268, 1.4319, 1.4359, 1.4408, 1.4487, 1.4565, 1.4644, 1.4733, 1.4815, 1.490, 1.66])
EDGE_L = PchipInterpolator([0, .005, .015, .030, .052, .075, .096, .127, .135, .20], [1.382, 1.3885, 1.397, 1.407, 1.418, 1.428, 1.440, 1.460, 1.468, 1.66])
SOFT = PchipInterpolator([-.20, -.137, -.1287, -.1112, -.0964, -.0818, -.0667, -.0489, -.0229, 0, .030, .052, .075, .096, .127, .135, .20],
                         [1.66, 1.490, 1.4815, 1.4644, 1.4487, 1.4359, 1.4268, 1.4181, 1.4075, 1.402, 1.408, 1.418, 1.428, 1.440, 1.460, 1.468, 1.66])


def edge(x):
    """Mundlinie: von der Hakenspitze nach außen in die Mundwinkel; ihr rechter Mundwinkel ist höher gezogen (schiefes Lächeln)."""
    ax = np.clip(np.abs(x), 0, 0.20)
    return np.where(x < 0, EDGE_R(ax), EDGE_L(ax))


def seam(x):
    """Höhe der Fuge zwischen Ober- und Unterschnabel: dort sitzt der gemalte Strich, und dort ist der Mund ins Netz geschnitten."""
    return edge(x) - 0.006


def soft_edge(x):
    """Dieselbe Linie ohne die Kerbe der Hakenspitze: daran hängt der Unterschnabel, sonst bekäme er unter der Spitze eine Falte."""
    return SOFT(np.clip(x, -0.20, 0.20))


def dome(u):
    """Querschnitt einer Kuppel: 1 in der Mitte, läuft bei u = 1 ohne Knick und ohne Kante aus."""
    return (1 - np.clip(u, 0, 1) ** 2) ** 2.5


def upper(ax, z):
    """Vorsprung des Oberschnabels."""
    z = np.clip(z, BZ[0], BZ[-1])
    return CULMEN(z) * dome(ax / SPAN(z))


def smirk(x):
    """Schiefes Lächeln: an ihrer rechten Seite steht der Oberschnabel am deutlichsten über, an der linken etwas weniger – aber genug,
    dass der Schnabel auch von links eine Kante hat. Rechts von der Mitte unverändert (dort ist alles an der Vorlage gemessen)."""
    return 0.75 - np.where(x < 0, 0.25 * np.tanh(x / 0.03), 0.07 * np.tanh(x / 0.0084))


def rim(x):
    """Vorsprung des Unterschnabels direkt unter der Schneide: zur Hakenspitze hin immer weiter zurückgesetzt."""
    notch = np.exp(-(x / np.where(x < 0, 0.040, 0.032)) ** 2)                      # Kerbe unter der Hakenspitze; auf ihrer linken Seite läuft sie etwas früher aus
    back = smirk(x) * (0.10 + 0.55 * notch)
    return np.maximum(upper(np.abs(x), soft_edge(x) + 0.004) * (1 - back) - 0.030 * notch, 0)


def lower(x, z):
    """Vorsprung des Unterschnabels: unter der Schneide am größten, läuft nach unten weich ins Kinn aus."""
    high = 0.095 * np.sqrt(np.clip(1 - (x / 0.17) ** 2, 0.02, 1))
    return rim(x) * dome((soft_edge(x) - z) / high)


def offset(x, z):
    """Vorsprung der Gesichtsfläche: Oberschnabel über der Mundlinie, Unterschnabel darunter, dazwischen eine feine Fuge."""
    zr, ax = edge(x), np.abs(x)
    t = np.clip((z - zr) / 0.008 + 0.5, 0, 1)                                 # Schneide über gut eine Gitterzelle, sonst wird sie im Netz zackig
    t = t * t * (3 - 2 * t)
    gap = 0.006 * smirk(x) * np.exp(-((z - zr + 0.006) / 0.004) ** 2) * np.clip(upper(ax, zr + 0.004) / 0.010, 0, 1)
    return (lower(x, z) * (1 - t) + upper(ax, z) * t - gap).astype(np.float32)
