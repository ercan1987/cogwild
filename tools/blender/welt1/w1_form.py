"""Formänderungen von Welt 1 gegenüber Klapperklippen 2.0: Das Gelände zwischen den Orten, Wegen und Aufgaben wird rauer –
zusätzliche Graskuppen (kleine Felsmassive, zum Draufspringen) und lose Felsbrocken und Felszähne. Orte, Wege, Rampen und
alles, was im Level steht, behalten ihren Platz: Die Zusätze halten Abstand dazu (Orte aus der bisherigen Szene gelesen).
apply() trägt die Zusätze in island_shape ein – nur im laufenden Programm, die Datei bleibt unverändert. Geländebau
(w1_plan) und Szenen-Generator (gen_w1.py) rufen es beide auf und sehen so dieselbe Form."""
import math
import os
import re

import numpy as np

import island_shape as S

SCENE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scenes/levels/klapperklippen.tscn")
KNOLLS, ROCKS = 30, 80
BOULDERS = []        # lose Brocken: ((x, Mitte y, z), (Halbmesser x, y, z)) in Welt-Achsen
_applied = False


def things():
    """Orte (x, z) von allem, was die bisherige Szene ins Level stellt, samt der Punkte der Schraubenpfade."""
    text = open(SCENE).read()
    out = [(float(v[9]), float(v[11])) for v in (m.group(1).split(",") for m in re.finditer(r"instance=ExtResource[^\n]*\ntransform = Transform3D\(([^)]*)\)", text))]
    for m in re.finditer(r'"points": PackedVector3Array\(([^)]*)\)', text):
        v = [float(t) for t in m.group(1).split(",")]
        out += [(v[i + 6], v[i + 8]) for i in range(0, len(v), 9)]
    return np.array(out)


def _outline_gap(poly, x, z):
    """Abstand eines Punkts zum Umriss (0 = innen)."""
    if S.inside(poly, x, z):
        return 0.0
    best = 1e9
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ex, ez = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((x - a[0]) * ex + (z - a[1]) * ez) / max(ex * ex + ez * ez, 1e-9)))
        best = min(best, math.hypot(x - a[0] - ex * t, z - a[1] - ez * t))
    return best


def _free(x, z, stuff, polys, lines, to_things, to_rock, to_path):
    if len(stuff) and np.hypot(stuff[:, 0] - x, stuff[:, 1] - z).min() < to_things:
        return False
    if any(abs(x - cx) < r + to_rock and abs(z - cz) < r + to_rock and _outline_gap(p, x, z) < to_rock for p, cx, cz, r in polys):
        return False
    for (ax, az), (bx, bz), w in lines:
        ex, ez = bx - ax, bz - az
        t = max(0.0, min(1.0, ((x - ax) * ex + (z - az) * ez) / max(ex * ex + ez * ez, 1e-9)))
        if math.hypot(x - ax - ex * t, z - az - ez * t) < w * 0.5 + to_path:
            return False
    return True


def apply():
    global _applied
    if _applied:
        return
    _applied = True
    stuff = things()
    rng = np.random.default_rng(8)
    polys = [(S.blob(m[1], m[2], m[3], m[4], m[9], m[10]), m[1], m[2], max(m[3], m[4]) * 1.25) for m in S.MESAS]
    lines = [(a, b, 3.4) for line in S.PATHS for a, b in zip(line, line[1:])] + [((r[0], r[1]), (r[3], r[4]), r[6]) for r in S.ramp_list()]
    knolls = []
    for _ in range(6000):                                   # Graskuppen auf der Wiese, ein paar nackte Felsen im Sand
        if len(knolls) >= KNOLLS:
            break
        a, d = rng.uniform(0, math.tau), 64.0 * math.sqrt(rng.uniform(0.02, 1.0))
        x, z = d * math.cos(a), d * math.sin(a)
        ground = S.base(x, z)
        if S.region(x, z) != "land" or ground < 0.9 or S.land_factor(x, z) < 0.9:
            continue
        r = rng.uniform(1.7, 3.3)
        if not _free(x, z, stuff, polys, lines, r + 3.6, r + 2.6, r + 2.6) or any(math.hypot(x - k[1], z - k[2]) < r + k[3] + 5.0 for k in knolls):
            continue
        grassy = ground > 1.75
        top = round(ground + rng.uniform(0.8, 2.6 if r > 2.3 else 1.7), 1)
        knolls.append((f"Kuppe{len(knolls)}", round(x, 1), round(z, 1), round(r, 1), round(r * rng.uniform(0.72, 0.95), 1), -1, top,
                       "grass" if grassy else "rock", round(rng.uniform(0.03, 0.10), 2), 70 + len(knolls), 12))
    S.MESAS.extend(knolls)
    S._PIECES = None
    S._RAMPS = None
    polys += [(S.blob(m[1], m[2], m[3], m[4], m[9], m[10]), m[1], m[2], max(m[3], m[4]) * 1.25) for m in knolls]
    for _ in range(20000):                                  # lose Brocken und Felszähne
        if len(BOULDERS) >= ROCKS:
            break
        a, d = rng.uniform(0, math.tau), 70.0 * math.sqrt(rng.uniform(0.02, 1.0))
        x, z = d * math.cos(a), d * math.sin(a)
        ground = S.base(x, z)
        if S.region(x, z) != "land" or ground < 0.5 or S.land_factor(x, z) < 0.8:
            continue
        tooth = rng.uniform() < 0.18
        rx = rng.uniform(0.4, 0.65) if tooth else rng.uniform(0.5, 1.5)
        ry = rng.uniform(1.3, 2.3) if tooth else rx * rng.uniform(0.6, 0.95)
        if not _free(x, z, stuff, polys, lines, rx + 2.4, rx + 0.9, rx + 1.4) or any(math.hypot(x - c[0], z - c[2]) < rx + r_[0] + 0.6 for c, r_ in BOULDERS):
            continue
        BOULDERS.append(((round(x, 2), round(ground + ry * (0.55 if tooth else 0.32), 2), round(z, 2)), (round(rx, 2), round(ry, 2), round(rx * rng.uniform(0.75, 1.1), 2))))
    return knolls
