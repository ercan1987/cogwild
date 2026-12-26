"""Grundgelände des Bergs in Blender-Achsen (x Osten, y Norden = -z der Welt, z Höhe): Strand und Meeresboden als Höhennetz,
das Meer als Wasserfläche und die Lauffläche des Strands für die Kollision. Der Fels darüber kommt aus berg_fels."""
import numpy as np

import berg_form as F


def _netz(ax, ay, h):
    """Höhennetz über zwei Achsen: (Punkte, Vierecke, von oben gesehen gegen den Uhrzeigersinn)."""
    x, y = np.meshgrid(ax, ay, indexing="ij")
    v = np.column_stack([x.ravel(), y.ravel(), np.asarray(h, np.float32).ravel()]).astype(np.float32)
    n = len(ay)
    i = (np.arange(len(ax) - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel()
    return v, np.column_stack([i, i + n, i + n + 1, i + 1]).astype(np.int32)


def _achse(zelle, halb, fern):
    return np.concatenate([-np.array(fern[::-1], float), np.arange(-halb, halb + zelle * 0.5, zelle), np.array(fern, float)])


def strand(zelle, halb=216.0, fern=(300.0, 520.0)):
    """Sand, Meeresboden und der grobe Rand bis in den Dunst. Unter dem Fels der ersten Stufe entfällt der Boden."""
    ax = _achse(zelle, halb, fern)
    x, y = np.meshgrid(ax, ax, indexing="ij")
    v, f = _netz(ax, ax, F.grund(x, -y))
    mitte = v[f].mean(axis=1)
    return v, f[F.STUFEN[0].fuss(mitte[:, 0], -mitte[:, 1]) > -(zelle + 3.5)]


def meer(zelle, halb=230.0, fern=(320.0, 520.0, 900.0)):
    """Meer auf Höhe 0: (Punkte, Vierecke, Tiefe 0..1, Ufernähe 0..1). Flächen ganz über Land entfallen."""
    ax = _achse(zelle, halb, fern)
    x, y = np.meshgrid(ax, ax, indexing="ij")
    grund = F.grund(x, -y)
    tiefe = np.clip(-grund, 0, 3.0)
    v, f = _netz(ax, ax, np.zeros(x.shape))
    f = f[(grund.ravel()[f] < 0.35).any(axis=1)]
    return v, f, (tiefe / 3.0).ravel(), (1 - np.clip(tiefe * 3.4 / 2.4, 0, 1)).ravel()


def lauf(zelle=3.0):
    """Lauffläche des Strands und des Meeresbodens für die Kollision."""
    return strand(zelle, 216.0, (420.0,))
