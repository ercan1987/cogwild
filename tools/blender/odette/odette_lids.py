"""Odettes Augenlider (wie tools/blender/marlo/lids.py): je Auge eine Kappe auf der Kugel knapp über dem Augapfel. Sichtbar ist nur,
was in der mandelförmigen Augenöffnung liegt – alles andere steckt hinter der Gesichtsfläche. Offen liegt die Kappe zusammengeschoben
über der Öffnung; die Formschlüssel „Lid_1“ … „Lid_zu“ ziehen sie wie einen Vorhang bis zum unteren Rand (Stufen, zwischen denen das
Spiel überblendet: src/visual/duo_look.gd). Farbe: der malvenfarbene Lidschatten der Vorlage mit dunkler Wimpernkante."""
import math

import numpy as np

import kit
from odette_body import AIM, EYE, EYE_R, LID, LOW, lid_top

KEYS = ("Lid_1", "Lid_2", "Lid_3", "Lid_zu")         # Stufen des Schließens: ein Viertel, halb, drei Viertel, ganz
COLS, ROWS, LIFT, EDGE = 20, 9, 0.0045, 0.008         # Maschen quer und hoch, Abstand vom Augapfel, Überstand über den Rand der Öffnung
DEEP, SHADOW, LASH = "#6E4070", "#A97A98", "#160B12"       # oben dunkel wie der Lidschatten im Gesicht, zur Wimpernkante hin heller, Kante dunkel


def at(s, u, v, r):
    """Punkt auf der Kugel ums Auge, der von vorn gesehen an der Stelle (u nach außen, v nach oben) der Augenöffnung liegt."""
    tilt = LID[3]
    x, z = AIM[0] + u * math.cos(tilt) - v * math.sin(tilt), AIM[1] + u * math.sin(tilt) + v * math.cos(tilt)
    return np.array((s * x, EYE[1] - math.sqrt(max(r * r - (x - EYE[0]) ** 2 - (z - EYE[2]) ** 2, 1e-6)), z))


def lid_low(u):
    """Tiefe der unteren Lidkante unter der Augenachse."""
    return LID[2] * max(1 - (abs(u) / LID[0]) ** LOW, 0.0) ** (1 / LOW)


def lid(s):
    """Ein Lid: (Punkte offen, [Punkte je Stufe], Flächen, Reihe je Punkt)."""
    hidden, steps, row = [], [[] for _ in KEYS], []
    for u in np.linspace(-LID[0] - EDGE, LID[0] + EDGE, COLS + 1):
        top, bottom = float(lid_top(np.array(u))) + EDGE, -lid_low(u) - EDGE
        for j in range(ROWS + 1):
            k = j / ROWS
            hidden.append(at(s, u, top + 0.012 * (1 - k), EYE_R + LIFT))
            for i, points in enumerate(steps):          # Vorhang: Die unterste Reihe steht bei Stufe i auf (i + 1) / Stufen des Wegs
                points.append(at(s, u, top + (bottom - top) * k * (i + 1) / len(KEYS), EYE_R + LIFT))
            row.append(k)
    n = ROWS + 1
    faces = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(COLS) for j in range(ROWS)]
    a, b, c = (np.array(steps[-1][k]) for k in faces[len(faces) // 2][:3])
    if np.cross(b - a, c - a) @ (a - np.array((s * EYE[0], EYE[1], EYE[2]))) < 0:       # die Flächen des geschlossenen Lids zeigen vom Auge weg
        faces = [f[::-1] for f in faces]
    return np.array(hidden), [np.array(p) for p in steps], faces, np.array(row)


def build():
    """Beide Lider als ein Netz „Odette_Lider“ (noch ohne Formschlüssel) und die Punkte je Stufe: Die Stufen werden erst mit dem Kopf
    aufgestellt (build_odette.attitude) und dann mit keys() eingetragen."""
    parts = [lid(s) for s in (-1, 1)]
    count = len(parts[0][0])
    faces = [tuple(i + k * count for i in f) for k, part in enumerate(parts) for f in part[2]]
    o = kit.mesh("Odette_Lider", np.vstack([p[0] for p in parts]), faces)
    row = np.concatenate([p[3] for p in parts])
    edge = np.clip((row - 0.80) / 0.12, 0, 1)[:, None]
    o = kit.color(o, lambda p, n: kit.mix(DEEP, SHADOW, np.clip(row / 0.6, 0, 1)) * (1 - edge) + kit.lin(LASH) * edge, 0.14)
    return o, [np.vstack([p[1][i] for p in parts]) for i in range(len(KEYS))]


def keys(o, steps):
    o.shape_key_add(name="Basis")
    for key, points in zip(KEYS, steps):
        o.shape_key_add(name=key).data.foreach_set("co", np.asarray(points, float).ravel())
