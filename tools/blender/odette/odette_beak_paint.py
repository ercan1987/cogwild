"""Farben auf Odettes Schnabel und Mund: der Schnabel hell wie das Gesicht mit schattigen Flanken, Nasenlöcher und Sommersprosse;
das schiefe Lächeln als dunkler Strich in der Fuge unter dem Oberschnabel. Ihre rechte Seite folgt in Stellen und Strichstärken der
Vorlage (docs/konzept/odette/gesicht_vorn_gross.png, Gegenprobe: vorlage_abgreifen.py). Ihre linke zeigt die Vorlage kaum: dort ist
dieselbe Bemalung etwas feiner gezogen, damit der Schnabel von beiden Seiten gleich gut zu lesen ist."""
import numpy as np
from scipy.spatial import cKDTree

import odette_beak as beak
import odette_body as body
from kit import lin
from paint import soft


def blend(col, h, a):
    a = np.clip(a, 0, 1)[:, None]
    return col * (1 - a) + (lin(h) if isinstance(h, str) else h) * a


def paint(col, p, n, front):
    """Malt Schnabel und Mund in die Farben col: p Punkte, n Normalen, front = die Gesichtsseite des Kopfs."""
    x, y, z, ax = p[:, 0], p[:, 1], p[:, 2], np.abs(p[:, 0])
    # Schnabel: hell wie das Gesicht; First leicht rosig, Flanken im Schatten (ihre rechte wie gemalt stärker), Hakenspitze und Unterschnabel wärmer
    ed, rise = beak.edge(x), beak.upper(ax, z)
    top = np.clip(rise / 0.02, 0, 1) * front * (z > ed)
    crown = np.clip(rise / (beak.CULMEN(np.clip(z, 1.38, 1.64)) + 1e-4), 0, 1)                 # 1 auf dem First, 0 am Rand der Kuppel
    col = blend(col, "#D8B694", top * np.clip((crown - 0.55) / 0.4, 0, 1) * 0.45)                 # First: eine Spur dunkler und rosiger, sonst brennt der Glanz aus
    shade = top * np.clip(1 - np.abs(crown - 0.55) / 0.45, 0, 1) * np.clip((z - 1.43) / 0.05, 0.35, 1) * np.clip((1.60 - z) / 0.05, 0, 1)
    col = blend(col, "#9E735C", shade * np.where(x < 0, 0.62, 0.36))
    col = blend(col, "#C9A27C", top * np.clip((1.415 - z) / 0.03, 0, 1) * crown * 0.35)
    col = blend(col, "#E0A068", np.clip(1 - (ed - z) / 0.095, 0, 1) * np.clip((0.15 - ax) / 0.04, 0, 1) * front * (z <= ed) * np.clip(-x / 0.03 + 0.5, 0.65, 1) * 0.50)       # warmer Schatten unter dem Oberschnabel
    nx, nz = beak.NOSTRIL
    for sx, sz, r, al in ((-nx, nz - 0.002, 0.0085, 0.72), (nx, nz - 0.002, 0.0080, 0.64), (*beak.FRECKLE, 0.0060, 0.48)):  # Nasenlöcher als weiche dunkle Tupfer, Sommersprosse
        col = blend(col, "#5A3A2A", np.clip(1 - np.hypot(x - sx, (z - sz) / 1.25) / r, 0, 1) ** 0.7 * front * al)
    # Mund: schiefes Lächeln – die Fuge unter dem Oberschnabel, an ihrem rechten Mundwinkel ein dunkler Tupfer, neben der Hakenspitze die dunkle Öffnung;
    # links läuft der Strich feiner bis ins Grübchen
    line = body.mouth_line()
    lx = line[:, 0].copy()
    near = np.flatnonzero((y < -0.10) & (z > 1.33) & (z < 1.56) & (ax < 0.20))
    if len(near):                                                                    # Linie auf das tatsächliche Netz legen, sonst reißt sie an der Schneide ab
        line = p[near[cKDTree(p[near]).query(line, workers=-1)[1]]]
        line[10:-10] = np.mean([line[10 + k:len(line) - 10 + k] for k in range(-10, 11)], axis=0)  # glätten: sonst wird der Strich zackig
    d, i = cKDTree(line).query(p, workers=-1)
    t = (lx[i] + 0.137) / 0.272                                                       # 0 = ihr rechter Mundwinkel, 0.504 = Spitze, 1 = linker Mundwinkel
    wide = np.interp(t, [0, .035, .07, .12, .30, .36, .42, .47, .504, .54, .60, .70, .93, .955, .975, 1], [.0088, .0088, .0072, .0068, .0070, .0088, .0120, .0120, .0065, .0090, .0066, .0060, .0060, .0060, 0, 0])
    crease = soft(d - wide, 0.0050) * (wide > 0) * front                              # links eine Spur feiner als rechts: das schiefe Lächeln bleibt
    under = np.clip((ed - z + 0.004) / 0.004, 0, 1) * np.clip(-n[:, 2] * 1.6 - 0.35, 0, 1) * np.exp(-((z - ed) / 0.012) ** 2) * np.clip((0.13 - ax) / 0.03, 0, 1) * front * np.clip(-x / 0.02 + 0.5, 0.8, 1)
    tip = np.maximum(np.exp(-((x + 0.022) / 0.045) ** 2), 0.85 * np.exp(-((x - 0.020) / 0.040) ** 2))       # die Stufe an der Hakenspitze ist in der Vorlage die dunkelste Stelle
    step = np.clip((ed + 0.007 - z) / 0.004, 0, 1) * np.clip((z - ed + 0.012) / 0.004, 0, 1) * np.clip(-n[:, 2] * 2.2 - 0.25, 0, 1) * tip * front
    col = blend(col, "#B27A52", np.clip(1 - np.hypot((x + 0.012) / 0.040, (z - 1.376) / 0.016), 0, 1) * front * (z <= ed) * 0.45)       # Schatten der Hakenspitze auf dem Kinn
    col = blend(col, "#3A1D10", np.maximum.reduce([crease, under * 0.6, step]))
    col = blend(col, "#8C7038", np.clip(1 - np.hypot(x - beak.DIMPLE[0], z - beak.DIMPLE[1]) / 0.016, 0, 1) ** 0.8 * front * 0.78)       # Grübchen am linken Mundwinkel
    return col
