"""Marlos Haltung wie in der Vorderansicht der Vorlage: Der Kopf ist leicht zu seiner Linken gedreht und sitzt eine Spur zu seiner
Rechten. Gebaut wird der Kopf gerade (Kopfmaße, spiegelbildlich); turn() bringt fertige Teile in die Haltung, Unturned liefert zu
Punkten der Haltung die Kopfmaße zurück. Drehung und Versatz laufen am Hals weich aus und sind genau umkehrbar (Drehung um die
Hochachse, die Höhe bleibt). Mit --neutral bleibt der Kopf gerade und mittig (für das spätere Skelett)."""
import math
import sys

import numpy as np

GAME = "--spiel" in sys.argv                          # Spielhaltung fürs Skelett: Kopf gerade, Arme frei, Schweif mittig (limbs.py)
YAW, SIDE = (0.0, 0.0) if GAME or "--neutral" in sys.argv else (math.radians(11.5), -0.03)   # Kopf nach links gedreht (zu +x), Versatz in x
NECK, AXIS = (1.42, 1.60), (0.0, 0.03)                                  # Höhe, über die die Drehung einsetzt; Drehachse (x, y)


def blend(z):
    t = np.clip((z - NECK[0]) / (NECK[1] - NECK[0]), 0, 1)
    return t * t * (3 - 2 * t)


def angle(z):
    return YAW * blend(z)


def spin(x, y, a):
    c, s = np.cos(a), np.sin(a)
    return AXIS[0] + (x - AXIS[0]) * c - (y - AXIS[1]) * s, AXIS[1] + (x - AXIS[0]) * s + (y - AXIS[1]) * c


def turn(p):
    """Punkte in Kopfmaßen -> Haltung."""
    x, y = spin(p[:, 0], p[:, 1], angle(p[:, 2]))
    return np.column_stack([x + SIDE * blend(p[:, 2]), y, p[:, 2]])


def unturn(p):
    """Punkte der Haltung -> Kopfmaße (für die Bemalung des Gesichts)."""
    x, y = spin(p[:, 0] - SIDE * blend(p[:, 2]), p[:, 1], -angle(p[:, 2]))
    return np.column_stack([x, y, p[:, 2]])


class Unturned:
    """Ein Gitter der Haltung in Kopfmaßen: darauf werden die Formen des Kopfes ausgewertet."""

    def __init__(self, g):
        self.X, self.Y = spin(g.X - SIDE * blend(g.Z), g.Y, -angle(g.Z))
        self.Z = g.Z
