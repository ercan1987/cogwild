"""Augenlider der Spielfigur: je Auge eine Kappe knapp über dem Augapfel. Offen liegt sie zusammengeschoben im Augapfel unter dem
oberen Rand der Augenhöhle (unsichtbar); die Formschlüssel ziehen sie wie einen Vorhang bis zum unteren Rand. Es sind mehrere Stufen
(„Lid_1“ ... „Lid_zu“), zwischen denen das Spiel überblendet: Ein einzelner Schlüssel führte die Punkte auf gerader Linie quer durch
den Augapfel, das halb geschlossene Lid wäre unsichtbar. Damit kann Marlo blinzeln, die Augen zukneifen und vor Freude schließen
(src/visual/duo_look.gd)."""
import math

import numpy as np

import body
import kit
from body import EYE, EYE_R
from sdf import Points

KEYS = ("Lid_1", "Lid_2", "Lid_3", "Lid_zu")         # Stufen des Schließens: ein Viertel, halb, drei Viertel, ganz
COLS, ROWS, LIFT = 22, 9, 0.008                       # Maschen quer und hoch, Abstand der Kappe vom Augapfel
SKIN, LASH = "#6B4022", "#22100A"                     # Lidfarbe (wie das Fell über dem Auge), dunkle Wimpernkante


def at(s, th, ph, r):
    """Punkt auf der Kugel ums Auge: th seitlich, ph von vorn (0) nach oben (+) bzw. unten (-)."""
    return np.array((s * EYE[0], EYE[1], EYE[2])) + r * np.array((math.sin(th), -math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph)))


def outside(p):
    return float(body.skull(Points(p[None]))[0]) > 0


def edge(s, th, sign):
    """Winkel, bei dem der Augapfel nach oben (sign = 1) bzw. unten (-1) im Kopf verschwindet."""
    lo, hi = 0.0, sign * 2.2
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if outside(at(s, th, mid, EYE_R)) else (lo, mid)
    return lo


def lid(s):
    """Ein Lid: (Punkte offen, [Punkte je Stufe], Flächen, Reihe je Punkt)."""
    seen = [th for th in np.linspace(-1.3, 1.3, 131) if outside(at(s, th, 0.0, EYE_R))]
    cols = np.linspace(min(seen) + 0.01, max(seen) - 0.01, COLS + 1)
    hidden, steps, row = [], [[] for _ in KEYS], []
    for th in cols:
        top, bottom = edge(s, th, 1) + 0.10, edge(s, th, -1) - 0.04
        for j in range(ROWS + 1):
            k = j / ROWS
            hidden.append(at(s, th, top + 0.02 * (1 - k), EYE_R - 0.004))
            for i, points in enumerate(steps):          # Vorhang: Die unterste Reihe steht bei Stufe i auf (i + 1) / Stufen des Wegs
                points.append(at(s, th, top + (bottom - top) * k * (i + 1) / len(KEYS), EYE_R + LIFT))
            row.append(k)
    n = ROWS + 1
    faces = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(COLS) for j in range(ROWS)]
    a, b, c = (np.array(steps[-1][k]) for k in faces[len(faces) // 2][:3])
    if np.cross(b - a, c - a) @ (a - np.array((s * EYE[0], EYE[1], EYE[2]))) < 0:       # die Flächen des geschlossenen Lids zeigen vom Auge weg
        faces = [f[::-1] for f in faces]
    return np.array(hidden), [np.array(p) for p in steps], faces, np.array(row)


def build(shape_points):
    """Beide Lider als ein Netz „Marlo_Lider“ mit Formschlüsseln. shape_points(Punkte) bringt Kopfmaße in die fertige Lage (abflachen, drehen)."""
    parts = [lid(s) for s in (-1, 1)]
    count = len(parts[0][0])
    faces = [tuple(i + k * count for i in f) for k, part in enumerate(parts) for f in part[2]]
    o = kit.mesh("Marlo_Lider", shape_points(np.vstack([p[0] for p in parts])), faces)
    o.shape_key_add(name="Basis")
    for i, key in enumerate(KEYS):
        o.shape_key_add(name=key).data.foreach_set("co", shape_points(np.vstack([p[1][i] for p in parts])).ravel())
    row = np.concatenate([p[3] for p in parts])
    return kit.color(o, lambda p, n: kit.mix(SKIN, LASH, np.clip((row - 0.82) / 0.12, 0, 1)), 0.10)
