"""Farben auf Odettes Körper: glattes, cremefarbenes Gesicht mit Lidschatten, Lidstrich, Brauen und Lächeln; pflaumenfarbene Kappe."""
import math

import numpy as np
from scipy.spatial import cKDTree

import odette_body as body
from kit import lin
from odette_body import AIM, LID, Points
from paint import noise, soft
from sdf import spline

PLUM_D, PLUM_L = "#2B1B30", "#55344E"
CREAM_D, CREAM_L = "#BC8F60", "#DDB885"


def cream(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    xk = x / np.interp(z, [1.26, 1.36], [1.0, body.WIDE])
    top = np.interp(xk, [0, .02, .06, .10, .16, .20, .235, .26], [1.664, 1.681, 1.722, 1.754, 1.766, 1.748, 1.694, 1.60])
    side = np.interp(z, [1.28, 1.34, 1.40, 1.46, 1.54, 1.62, 1.70], [.104, .150, .194, .219, .224, .220, .212])
    edge = np.interp(z, [1.28, 1.36, 1.46, 1.56, 1.70], [-.05, -.055, -.055, -.050, -.050])
    face = np.maximum.reduce([z - top, 1.30 - z, y - edge, xk - side])
    w = np.interp(z, [.31, .36, .44, .58, .74, .92, 1.06, 1.18, 1.34], [.0, .06, .115, .160, .176, .168, .118, .064, .094])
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
    side = np.clip((ax - 0.10) / 0.13, 0, 1) * np.clip((z - 1.30) / 0.08, 0, 1)
    fur = blend(fur, "#7A3658", np.clip((z - 1.62) / 0.08, 0, 1) * (1 - side) * 0.42)       # Stirn und Scheitel magenta
    fur = blend(fur, "#3A3660", side * 0.55)                                         # Seiten blauviolett
    fur = blend(fur, "#3A3038", np.clip((0.40 - z) / 0.12, 0, 1) * 0.6)            # Schenkel dunkler
    inface = np.clip((z - 1.04) / 0.06, 0, 1)
    c = soft(cream(p) + warp * (0.034 - 0.029 * inface), 0.012 - 0.004 * inface)
    skin = lin(CREAM_D) * (1 - st * 0.5 - 0.35)[:, None] + lin(CREAM_L) * (st * 0.5 + 0.35)[:, None]
    skin = blend(skin, "#B98755", np.clip(0.55 - (n[:, 2] * 0.5 + 0.5), 0, 1) * 0.8) * (0.95 + 0.10 * big)[:, None]
    col = fur * (1 - c)[:, None] + skin * c[:, None]
    ln = (1 - c) * 0.75 + c * 0.10
    front = (y < -0.02) & (z > 1.30)
    nx = n[:, 0]
    # Modellierung wie gemalt: Schatten in Augenhöhlen und an der Schnabelwurzel, Licht auf Wangen
    for s in (-1, 1):
        xe, ze = x * s - AIM[0], z - AIM[1]
        h = np.exp(-((xe + 0.050) / 0.042) ** 2 - ((ze - 0.045) / 0.075) ** 2) * front * (x * s > 0)
        col = blend(col, "#7B4B45", np.clip(h * 0.85, 0, 1) * c)
        h = np.exp(-((xe - 0.010) / 0.075) ** 2 - ((ze - 0.105) / 0.040) ** 2) * front * (x * s > 0)
        col = blend(col, "#A06C52", np.clip(h * 0.90, 0, 1) * c)                       # warmer Schatten unter der Braue
    col = blend(col, "#B07C58", np.clip((1.345 - z) / 0.05, 0, 1) * np.clip((z - 1.12) / 0.12, 0, 1) * 0.55 * c)                 # unter dem Kinn
    # Schnabel: kühleres, helles Horn, Grat hell, Spitze dunkler
    bk, fc, ed = body.beak(g), body.face(g), body.edge(x)
    b = soft(bk - 0.003, 0.012) * np.clip((fc - 0.001) / 0.016, 0, 1) * front * np.clip((1.620 - z) / 0.07, 0, 1)
    flank = np.clip(ax / (np.interp(z, *body.WIDTH) * body.WIDE + 1e-4), 0, 1)
    col = blend(col, "#B0967A", b * 0.85)
    col = blend(col, "#6B5344", b * np.clip((flank - 0.18) / 0.60, 0, 1) * 0.72)
    col = blend(col, "#D6BE98", b * np.clip(1 - ax / 0.028, 0, 1) * np.clip((z - 1.40) / 0.04, 0, 1) * 0.6)
    col = blend(col, "#8D7460", b * np.clip((1.412 - z) / 0.040, 0, 1) * 0.75)
    sp = soft(0.885 - noise(p * 75.0, 12), 0.04) * b * np.clip(1 - np.abs(z - 1.525) / 0.03, 0, 1)
    col = blend(col, "#6B4A3A", sp * 0.6)
    # Mund: Unterseite des Schnabels und Kante dunkel, Mundwinkel laufen in ein Grübchen aus
    line = body.mouth_line()
    d, i = cKDTree(line).query(p, workers=-1)
    t = i / (len(line) - 1)
    crease = soft(d - np.interp(t, [0, .05, .18, .36, .50, .64, .82, .95, 1], [.0012, .0040, .0060, .0085, .0060, .0085, .0060, .0040, .0012]), 0.0035) * (z < ed + 0.006)
    under = np.clip((ed - z + 0.001) / 0.003, 0, 1) * np.clip(-n[:, 2] * 1.6 - 0.35, 0, 1) * np.exp(-((z - ed) / 0.012) ** 2) * np.clip((0.115 - ax) / 0.03, 0, 1) * front
    for s in (-1, 1):
        col = blend(col, "#D08A70", np.clip(1 - np.linalg.norm((p - np.array((s * 0.198, -0.150, 1.462))) / np.array((0.052, 0.07, 0.036)), axis=1), 0, 1) * 0.65 * c)
    col = blend(col, "#3A1A1C", np.maximum(crease, under))
    # Augen: breites Lid mit Lidschatten bis zur Braue, kräftiger Lidstrich mit Schwung, zartes Unterlid
    for s in (-1, 1):
        a = body.almond(g, s)
        side = front & (x * s > 0.02)
        xe, ze = x * s - AIM[0], z - AIM[1]
        ca, sa = math.cos(LID[3]), math.sin(LID[3])
        u, v = xe * ca + ze * sa, -xe * sa + ze * ca                                  # Achsen der schrägen Augenöffnung
        up = np.clip((v + 0.004) / 0.012, 0, 1)
        fade = np.clip((u + 0.082) / 0.035, 0, 1) * np.clip((0.106 - u) / 0.035, 0, 1)
        col = blend(col, "#744842", np.clip(1 - (a - 0.040) / 0.055, 0, 1) * up * side * fade * 0.95)           # Höhle bis unter die Braue
        col = blend(col, "#B07884", np.clip(1 - np.abs(a - 0.020) / 0.013, 0, 1) * up * side * fade * 0.75)     # gewölbtes Lid, rosig hell
        col = blend(col, "#54303A", np.clip(1 - np.abs(a - 0.037) / 0.006, 0, 1) * up * side * fade * 0.60)     # Lidfalte
        col = blend(col, "#B98468", np.clip(1 - a / 0.028, 0, 1) * (1 - up) * side * 0.40)
        liner = np.interp(u, [-0.080, -0.05, 0.0, 0.05, 0.080], [0.0035, 0.0090, 0.0165, 0.0215, 0.0190])
        col = blend(col, "#170B11", soft(a - liner, 0.003) * up * side * (a > -0.0015))
        col = blend(col, "#4A2A2C", soft(a - 0.0036, 0.003) * (1 - up) * side * (a > -0.0015))
        col = blend(col, "#7A4A42", ((a <= -0.0015) & side).astype(float))            # Innenwand der Augenöffnung
        # Brauen: innen breit und stumpf, hoher Bogen, außen spitz
        lift = -0.004 if s > 0 else 0.0
        bx = ax / body.WIDE
        bow = np.interp(bx, [.074, .095, .125, .155, .185, .215, .245], [1.706, 1.721, 1.737, 1.742, 1.732, 1.706, 1.666]) + lift
        th = np.interp(bx, [.074, .080, .092, .110, .150, .200, .238], [.0070, .0118, .0142, .0138, .0110, .0070, .0006])
        brow = soft(np.maximum.reduce([np.abs(z - bow) - th * np.sqrt(np.clip(1 - np.clip((0.092 - bx) / 0.018, 0, 1) ** 2, 0, 1)), 0.074 - bx, bx - 0.238]) + warp * 0.003, 0.003) * side
        col = blend(col, "#1E0F1B", brow)
        ln = np.where(brow > 0.5, 0.0, ln)
    # Sommersprossen
    fr = soft(0.905 - noise(p * 58.0, 9), 0.05) * np.clip(1 - np.abs(z - 1.485) / 0.05, 0, 1) * np.clip((ax - 0.10) / 0.03, 0, 1) * c * front
    col = blend(col, "#B07A55", fr * 0.45)
    # Fell nur am Körper; Gesicht glatt
    ln = np.where(front & (c > 0.5), 0.0, ln)
    ln = np.where((c > 0.5) & (z > 1.05), 0.0, ln)
    ln *= 1 - 0.45 * np.clip((z - 1.35) / 0.1, 0, 1)
    ln *= np.clip((z - 0.185) / 0.05, 0.1, 1)
    d, _i = cKDTree(gear).query(p, workers=-1)
    ln *= np.clip((d - 0.012) / 0.030, 0.05, 1)
    return np.clip(col, 0, 1), np.clip(ln, 0, 1), st
