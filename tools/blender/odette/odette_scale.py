"""Maßstab zwischen Odettes Kopf und Körper. Der Kopf ist in den Einheiten des Gesichtsausschnitts der Vorlage gebaut (1000 px = 1),
damit die Messwerkzeuge (vorlage_messen, vorlage_vorschau) ihn direkt mit der Vorlage vergleichen können. Der Körper hat 234 px = 1
im Ganzkörperbild, der Gesichtsausschnitt ist 4,95-fach vergrößert: also gehört zum Körper der Faktor 1000 / (234 * 4,95).
build_odette bringt den Kopf beim Aufstellen auf diese Größe (settle); Teile in Körpermaßen rechnen vorher zurück (unsettle)."""
import numpy as np

HEAD_SCALE, HEAD_PIVOT, NECK = 0.8633, (0, 0, 1.30), (1.12, 1.22)                      # NECK: Übergang, liegt unter dem Tuch


def settled(x, y, z):
    """Endlage eines gebauten Punktes: oberhalb des Halses auf HEAD_SCALE um HEAD_PIVOT verkleinert. Liefert x, y, z und den Maßstab."""
    t = np.clip((z - NECK[0]) / (NECK[1] - NECK[0]), 0, 1)
    s = 1 + (HEAD_SCALE - 1) * t * t * (3 - 2 * t)
    c = HEAD_PIVOT
    return c[0] + (x - c[0]) * s, c[1] + (y - c[1]) * s, c[2] + (z - c[2]) * s, s


def settle(p):
    return np.column_stack(settled(p[:, 0], p[:, 1], p[:, 2])[:3])


def unsettle(p):
    """Umkehrung von settle: wo ein Teil in Körpermaßen (Tuch) gebaut werden muss, damit es nach dem Aufstellen bei p liegt."""
    zb = np.linspace(0.0, 2.4, 4801)
    z = np.interp(p[:, 2], settled(0, 0, zb)[2], zb)
    s, c = settled(0, 0, z)[3], HEAD_PIVOT
    return np.column_stack([c[0] + (p[:, 0] - c[0]) / s, c[1] + (p[:, 1] - c[1]) / s, z])


class Settled:
    """Dieselben Punkte in ihrer Endlage – für Formen in Körpermaßen (Rumpf), die neben dem größer gebauten Kopf stehen."""

    def __init__(self, g):
        self.X, self.Y, self.Z, self.s = settled(g.X, g.Y, g.Z)
