"""Farben auf Odettes Körper: glattes, cremefarbenes Gesicht mit Lidschatten, Lidstrich, Brauen und Lächeln; pflaumenfarbene Kappe."""
import math

import numpy as np
from scipy.spatial import cKDTree

import odette_body as body
from kit import lin
from odette_body import EYE, LID, Points
from paint import noise, soft
from sdf import spline

PLUM_D, PLUM_L = "#2B1B30", "#55344E"
CREAM_D, CREAM_L = "#C39A6A", "#E2C190"


def cream(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    top = np.interp(x, [0, .025, .06, .10, .15, .19, .23], [1.676, 1.694, 1.722, 1.738, 1.736, 1.716, 1.670])
    edge = np.interp(z, [1.28, 1.36, 1.46, 1.56, 1.66, 1.74], [-.070, -.092, -.116, -.122, -.115, -.110])
    side = np.interp(z, [1.28, 1.36, 1.44, 1.52, 1.60, 1.70], [.110, .150, .192, .222, .236, .226])
    face = np.maximum.reduce([z - top, 1.30 - z, y - edge, x - side])
    w = np.interp(z, [.31, .36, .44, .58, .74, .92, 1.06, 1.18, 1.34], [.0, .06, .115, .160, .176, .168, .125, .080, .110])
    front = np.maximum.reduce([x - w, y + 0.01, z - 1.36, 0.31 - z])
    return np.minimum(face, front)


def blend(col, h, a):
    a = np.clip(a, 0, 1)[:, None]
    return col * (1 - a) + (lin(h) if isinstance(h, str) else h) * a


def body_maps(p, n, gear):
    g = Points(p)
    st = noise(p * np.array([130, 130, 26]), 1) * 0.6 + noise(p * np.array([260, 260, 52]), 2) * 0.4
    big, x, ax, y, z = noise(p * 6.0, 3), p[:, 0], np.abs(p[:, 0]), p[:, 1], p[:, 2]
    warp = (noise(p * np.array([95, 95, 20]), 4) - 0.5)
    fur = lin(PLUM_D) * (1 - st)[:, None] + lin(PLUM_L) * st[:, None]
    warm = np.clip((z - 1.60) / 0.16, 0, 1)                                        # Scheitel rötlicher
    fur = blend(fur, "#653752", warm * 0.45) * (0.85 + 0.30 * big)[:, None]
    fur = blend(fur, "#3A3038", np.clip((0.40 - z) / 0.12, 0, 1) * 0.6)            # Schenkel dunkler
    inface = np.clip((z - 1.31) / 0.05, 0, 1)
    c = soft(cream(p) + warp * (0.034 - 0.026 * inface), 0.012 - 0.004 * inface)
    skin = lin(CREAM_D) * (1 - st * 0.5 - 0.35)[:, None] + lin(CREAM_L) * (st * 0.5 + 0.35)[:, None]
    skin = blend(skin, "#B98755", np.clip(0.55 - (n[:, 2] * 0.5 + 0.5), 0, 1) * 0.8) * (0.95 + 0.10 * big)[:, None]
    col = fur * (1 - c)[:, None] + skin * c[:, None]
    ln = (1 - c) * 0.75 + c * 0.10
    front = (y < -0.02) & (z > 1.30)
    # Schnabel: etwas kühleres Horn, Spitze dunkler, rosiger Hauch an der Wurzel
    bk = body.beak(g)
    b = soft(bk - 0.004, 0.030 * np.clip((z - 1.43) / 0.05, 0.15, 1)) * front * np.clip((1.640 - z) / 0.07, 0, 1)
    col = blend(col, lin("#CDBBA0") * (0.90 + 0.20 * big)[:, None], b * 0.80)
    col = blend(col, "#8A6A52", b * np.clip((1.420 - z) / 0.050, 0, 1) * 0.85)
    # Mundlinie: Schnabelkante unten + Lächeln
    line = body.mouth_line()
    d, i = cKDTree(line).query(p, workers=-1)
    crease = soft(d - np.interp(i / (len(line) - 1), [0, .08, .30, .55, .75, .92, 1], [.0012, .0040, .0068, .0120, .0064, .0034, .0010]), 0.0045) * np.clip((bk - 0.0005) / 0.0025, 0, 1)
    for s in (-1, 1):
        col = blend(col, "#D98872", np.clip(1 - np.linalg.norm((p - np.array((s * 0.172, -0.185, 1.482))) / np.array((0.050, 0.07, 0.034)), axis=1), 0, 1) * 0.7 * c)
    col = blend(col, "#38161B", crease)
    # Augen: Lidschatten, Lidstrich mit Schwung, Unterlid
    for s in (-1, 1):
        a = body.almond(g, s)
        side = front & (x * s > 0.02)
        xe, ze = x * s - EYE[0], z - EYE[2]
        up = np.clip((ze - np.sin(LID[3]) * xe + 0.004) / 0.012, 0, 1)
        lid = np.clip(1 - np.abs(a - 0.016) / 0.036, 0, 1) ** 0.8 * up * side * np.clip((xe + 0.074) / 0.03, 0, 1) * np.clip((0.100 - xe) / 0.03, 0, 1)
        col = blend(col, "#93566C", lid * 0.95)
        col = blend(col, "#5A2F4A", np.clip(1 - np.abs(a - 0.034) / 0.010, 0, 1) * up * side * 0.55 * np.clip((xe + 0.07) / 0.03, 0, 1) * np.clip((0.09 - xe) / 0.03, 0, 1))       # Lidfalte
        col = blend(col, "#C98F86", np.clip(1 - a / 0.030, 0, 1) * (1 - up) * side * 0.45)
        liner = np.interp(xe, [-0.078, -0.04, 0.03, 0.078], [0.0040, 0.0075, 0.0105, 0.0125])
        col = blend(col, "#1B0E16", soft(a - liner, 0.0035) * up * side * (a > -0.0015))
        col = blend(col, "#5A2F38", soft(a - 0.0032, 0.003) * (1 - up) * side * (a > -0.0015))
        col = blend(col, "#BFA890", ((a <= -0.0015) & side).astype(float))      # Innenwand der Augenöffnung
        # Brauen: kräftiger Bogen, innen breit, außen spitz
        lift = 0.009 if s > 0 else 0.0
        bow = 0.116 + lift - np.where(xe > -0.005, 5.6, 4.2) * (xe + 0.005) ** 2
        th = np.interp(xe, [-0.078, -0.066, -0.03, 0.03, 0.07, 0.088], [0.003, 0.0095, 0.0125, 0.0105, 0.0055, 0.0])
        brow = soft(np.maximum.reduce([np.abs(ze - bow) - th, -0.080 - xe, xe - 0.088]) + warp * 0.004, 0.0035) * side
        col = blend(col, "#24121F", brow)
        ln = np.where(brow > 0.5, 0.25, ln)
    # Sommersprossen
    fr = soft(0.905 - noise(p * 58.0, 9), 0.05) * np.clip(1 - np.abs(z - 1.485) / 0.05, 0, 1) * np.clip((ax - 0.10) / 0.03, 0, 1) * c * front
    col = blend(col, "#B07A55", fr * 0.45)
    # Fell nur am Körper; Gesicht glatt
    ln = np.where(front & (c > 0.5), 0.0, ln)
    ln *= 1 - 0.45 * np.clip((z - 1.35) / 0.1, 0, 1)
    ln *= np.clip((z - 0.185) / 0.05, 0.1, 1)
    d, _i = cKDTree(gear).query(p, workers=-1)
    ln *= np.clip((d - 0.012) / 0.030, 0.05, 1)
    return np.clip(col, 0, 1), np.clip(ln, 0, 1), st
