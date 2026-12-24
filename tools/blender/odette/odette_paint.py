"""Farben auf Odettes Körper: glattes, cremefarbenes Gesicht mit Lidschatten, Lidstrich, Brauen und Lächeln; pflaumenfarbene Kappe."""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import odette_body as body
from kit import lin
from odette_body import AIM, LID, Points
from paint import noise, soft
from sdf import spline

PLUM_D, PLUM_L = "#2B1B30", "#55344E"
CREAM_D, CREAM_L = "#BC8F62", "#DDBB90"
# Brauen je Seite (-1 = ihre rechte): |x|, Höhe der Mittellinie, halbe Dicke – an der Vorlage abgegriffen (vorlage_abgreifen.py).
# Ihre linke ist hochgezogen: innen fällt sie steil ab, außen läuft sie um die Schläfe.
BROWS = {-1: ([.077, .082, .091, .105, .118, .139, .160, .181, .203, .213, .217], [1.717, 1.720, 1.7265, 1.735, 1.741, 1.748, 1.750, 1.749, 1.7417, 1.729, 1.726], [.001, .007, .009, .0085, .0073, .0078, .008, .008, .0088, .005, .001]),
         1: ([.109, .116, .125, .135, .145, .160, .178, .192, .208, .218, .224, .229], [1.703, 1.712, 1.723, 1.7325, 1.738, 1.7418, 1.7444, 1.7437, 1.7394, 1.732, 1.723, 1.713], [.002, .011, .0107, .008, .008, .008, .0074, .0075, .0084, .010, .008, .003])}
# Gesichtsfeld, ebenso abgegriffen (Maße des Gesichtsausschnitts): Oberkante = Rand der Kappe mit der Spitze über der Schnabelwurzel,
# links läuft sie auf der hochgezogenen Braue; Unterkante = Kiefer. Ihre rechte Seite (x < 0) zeigt die Vorlage ganz: dort fällt das
# Gefieder schräg über Kieferwinkel und Hals. An der linken reicht das helle Feld bis an den Umriss.
TOP = PchipInterpolator([-.297, -.286, -.274, -.266, -.252, -.241, -.231, -.219, -.207, -.200, -.185, -.169, -.155, -.133, -.112, -.092, -.072, -.049, -.025, -.001, .011,
                         .025, .039, .053, .067, .083, .097, .114, .130, .144, .161, .180, .195, .215, .229, .236, .240, .245, .254, .266, .274, .286, .297],
                        [1.50, 1.545, 1.569, 1.593, 1.640, 1.664, 1.687, 1.711, 1.734, 1.740, 1.754, 1.768, 1.775, 1.776, 1.769, 1.756, 1.737, 1.727, 1.718, 1.707, 1.700,
                         1.706, 1.715, 1.721, 1.728, 1.734, 1.740, 1.745, 1.748, 1.749, 1.752, 1.754, 1.753, 1.748, 1.736, 1.716, 1.693, 1.668, 1.640, 1.593, 1.569, 1.545, 1.50], extrapolate=False)
LOW = PchipInterpolator([-.297, -.286, -.278, -.273, -.265, -.256, -.245, -.225, -.200, -.171, -.143, -.122, -.090, -.075, -.058, .120, .131, .150, .189, .203, .218, .235, .244, .255, .266, .273, .276, .279, .286, .297],
                        [1.60, 1.545, 1.521, 1.497, 1.448, 1.424, 1.399, 1.373, 1.346, 1.317, 1.289, 1.262, 1.230, 1.209, 1.19, 1.19, 1.205, 1.262, 1.283, 1.305, 1.326, 1.345, 1.372, 1.396, 1.425, 1.467, 1.497, 1.521, 1.545, 1.60], extrapolate=False)
CHEST = ([.31, .36, .44, .58, .74, .92, 1.06, 1.196, 1.23], [.0, .06, .115, .160, .176, .168, .118, .060, .070])       # Brust unter dem Tuch, in Körpermaßen


def smax(a, b, k):
    """Weiches Maximum: rundet die Ecke, an der zwei Grenzen zusammenlaufen."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k / 4


def cream(p):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    top, low = np.nan_to_num(TOP(x), nan=1.4), np.nan_to_num(LOW(x), nan=1.7)
    face = smax(smax(z - top, low - z, 0.03), y + 0.05, 0.01)
    fx, fy, fz, _s = body.settled(x, y, z)
    chest = np.maximum.reduce([np.abs(fx) - np.interp(fz, *CHEST), fy + 0.01, fz - 1.23, 0.31 - fz])
    neck = np.maximum.reduce([-fx, fy - 0.045, fz - 1.31, 1.08 - fz])                # ihre linke Halsseite ist in der Vorlage hell bis an den Rand
    return np.minimum.reduce([face, chest, neck])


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
    field = cream(p)
    c = soft(field + warp * (0.034 - 0.029 * inface), 0.012 - 0.004 * inface)
    skin = lin(CREAM_D) * (1 - st * 0.5 - 0.35)[:, None] + lin(CREAM_L) * (st * 0.5 + 0.35)[:, None]
    skin = blend(skin, "#B98755", np.clip(0.55 - (n[:, 2] * 0.5 + 0.5), 0, 1) * 0.8) * (0.95 + 0.10 * big)[:, None]
    col = fur * (1 - c)[:, None] + skin * c[:, None]
    ln = (1 - c) * 0.75 + c * 0.10
    front = (y < -0.02) & (z > 1.30)
    nx = n[:, 0]
    # Modellierung wie gemalt: weiche Schatten zwischen Auge und Schnabelwurzel und unter den Brauen
    for s in (-1, 1):
        xe, ze = x * s - AIM[0], z - AIM[1]
        h = np.exp(-((xe + 0.062) / 0.036) ** 2 - ((ze - 0.030) / 0.070) ** 2) * front * (x * s > 0)
        col = blend(col, "#B48674", np.clip(h * 0.55, 0, 1) * c)
        h = np.exp(-((xe - 0.005) / 0.080) ** 2 - ((ze - 0.132) / 0.026) ** 2) * front * (x * s > 0)
        col = blend(col, "#B78A64", np.clip(h * 0.55, 0, 1) * c)
    col = blend(col, "#B07C58", np.clip((1.345 - z) / 0.05, 0, 1) * np.clip((z - 1.12) / 0.12, 0, 1) * 0.55 * c)                 # unter dem Kinn
    # Schnabel: elfenbeinhell wie das Gesicht, Grat am hellsten, Wände und Spitze rosig-beige beschattet
    bk, fc, ed = body.hook(g), body.face(g), body.edge(x)
    b = soft(bk - 0.003, 0.012) * np.clip((fc - 0.001) / 0.016, 0, 1) * front * np.clip((1.60 - z) / 0.08, 0, 1)
    flank = np.clip(ax / (np.interp(z, *body.HOOK) + 1e-4), 0, 1)
    col = blend(col, "#D9C09A", b * 0.35)
    col = blend(col, "#E2CDA8", b * np.clip(1 - flank / 0.55, 0, 1) * 0.25)
    col = blend(col, "#E0A68E", b * np.clip((flank - 0.30) / 0.5, 0, 1) * np.clip((1.52 - z) / 0.06, 0, 1) * 0.65)
    col = blend(col, "#A8866A", b * np.clip((1.400 - z) / 0.022, 0, 1) * 0.55)
    for sx, sz, r, al in ((-0.031, 1.534, 0.0060, 0.75), (0.031, 1.534, 0.0055, 0.45), (-0.046, 1.521, 0.0045, 0.35)):      # Nasenlöcher, Sommersprosse
        col = blend(col, "#5A3A2A", np.clip(1 - np.hypot(x - sx, z - sz) / r, 0, 1) ** 0.7 * front * al)
    # Mund: schiefes Lächeln – rechts eine kräftige Linie mit Schwung am Ende, neben der Hakenspitze die dunkle Öffnung, links nur ein Grübchen
    line = body.mouth_line()
    near = np.flatnonzero((y < -0.10) & (z > 1.33) & (z < 1.56) & (ax < 0.20))
    if len(near):                                                                    # Linie auf das tatsächliche Netz legen, sonst reißt sie an der Lippenkante ab
        line = p[near[cKDTree(p[near]).query(line, workers=-1)[1]]]
    d, i = cKDTree(line).query(p, workers=-1)
    t = i / (len(line) - 1)                                                          # 0 = ihr rechter Mundwinkel (dort ein dunkler Tupfer), 0.504 = Spitze, 1 = linker Mundwinkel
    wide = np.interp(t, [0, .025, .08, .30, .43, .475, .504, .53, .57, .65, .74, 1], [.0068, .0060, .0064, .0076, .0088, .0105, .0045, .0020, 0, 0, 0, 0])
    crease = soft(d - wide, 0.0030) * (wide > 0) * front
    under = np.clip((ed - z + 0.004) / 0.004, 0, 1) * np.clip(-n[:, 2] * 1.6 - 0.35, 0, 1) * np.exp(-((z - ed) / 0.012) ** 2) * np.clip((0.115 - ax) / 0.03, 0, 1) * front * np.interp(x, [-0.03, 0.03], [1.0, 0.35])
    for s in (-1, 1):
        col = blend(col, "#D08A70", np.clip(1 - np.linalg.norm((p - np.array((s * 0.198, -0.150, 1.462))) / np.array((0.052, 0.07, 0.036)), axis=1), 0, 1) * 0.65 * c)
    col = blend(col, "#2C1810", np.maximum(crease, under))
    col = blend(col, "#8C7038", np.clip(1 - np.hypot(x - 0.127, z - 1.460) / 0.011, 0, 1) ** 0.8 * front * 0.65)       # Grübchen am linken Mundwinkel
    # Augen: großes rundes Auge unter schwerem Lid – breiter Lidstrich, rosiger Lidschatten bis zur Lidfalte, zartes Unterlid
    for s in (-1, 1):
        a = body.almond(g, s)
        side = front & (x * s > 0.02)
        u, v = body.lid_axes(x, z, s)
        up = np.clip((v + 0.004) / 0.012, 0, 1)
        lid = up * side * np.clip((u + 0.090) / 0.030, 0, 1) * np.clip((0.125 - u) / 0.040, 0, 1)
        lid = lid * c                                                                 # Lidschatten nur auf der Haut, nicht ins Gefieder der Schläfe
        col = blend(col, "#7C4459", np.clip((0.073 - a) / 0.012, 0, 1) * lid * 0.88)
        col = blend(col, "#35181F", np.clip((u + 0.01) / 0.06, 0, 1) * np.clip((0.062 - a) / 0.03, 0, 1) * lid * 0.80)      # außen rauchig dunkel
        col = blend(col, "#BC8AA0", np.clip(1 - np.abs(a - 0.046) / 0.016, 0, 1) * lid * np.clip(1 - u / 0.03, 0, 1) * 0.22)
        col = blend(col, "#7A4C3E", np.clip(1 - np.abs(a - 0.076) / 0.006, 0, 1) * lid * 0.65)                # Lidfalte
        col = blend(col, "#C39A7A", np.clip(1 - (a - 0.080) / 0.035, 0, 1) * (a > 0.078) * lid * 0.45)
        col = blend(col, "#B98468", np.clip(1 - a / 0.028, 0, 1) * (1 - up) * side * c * 0.40)
        liner = np.interp(u, [-0.080, -0.05, 0.0, 0.05, 0.080, 0.12], [0.0060, 0.0170, 0.0260, 0.0280, 0.0270, 0.0200])
        col = blend(col, "#140A0E", soft(a - liner, 0.003) * up * side * (a > -0.0015))
        du = u - LID[0] * 0.8                                                         # Schwung: der Lidstrich läuft außen breit weiter
        wing = soft(np.abs(v - float(body.lid_top(LID[0] * 0.8)) - 0.013 - 0.10 * du) - 0.013 * np.sqrt(np.clip(1 - (du / 0.085) ** 2, 0, 1)), 0.003) * (du > 0) * side
        col = blend(col, "#140A0E", wing)
        col = blend(col, "#5A3628", soft(a - 0.0030, 0.003) * (1 - up) * side * (a > -0.0015))
        col = blend(col, "#7A4A42", ((a <= -0.0015) & side).astype(float))            # Innenwand der Augenöffnung
        # Brauen wie in der Vorlage ungleich: ihre rechte reicht tief zur Schnabelwurzel, die linke sitzt weiter außen (hochgezogen)
        bx, bz, bt = BROWS[s]
        bow, th = np.interp(ax, bx, bz), np.interp(ax, bx, bt)
        brow = soft(np.maximum.reduce([np.abs(z - bow) - th, bx[0] - ax, ax - bx[-1]]) + warp * 0.002, 0.0025) * side
        col = blend(col, "#1E0F1B", brow)
        ln = np.where(brow > 0.5, 0.0, ln)
    # Sommersprossen
    fr = soft(0.905 - noise(p * 58.0, 9), 0.05) * np.clip(1 - np.abs(z - 1.485) / 0.05, 0, 1) * np.clip((ax - 0.10) / 0.03, 0, 1) * c * front
    col = blend(col, "#B07A55", fr * 0.45)
    # Fell nur am Körper; Gesicht glatt
    ln = np.where(front & (c > 0.5), 0.0, ln)
    ln = np.where((c > 0.5) & (z > 1.05), 0.0, ln)
    ln *= 1 - 0.45 * np.clip((z - 1.22) / 0.1, 0, 1)                                # am Kopf kurzes, glattes Gefieder
    ln *= np.where(z > 1.25, np.clip(0.35 + field / 0.06, 0.35, 1), 1.0)            # zum Gesichtsfeld hin läuft es dünn aus
    ln *= body.settled(x, y, z)[3]                                                  # der Kopf wird beim Aufstellen kleiner, sein Gefieder mit
    ln *= np.clip((z - 0.185) / 0.05, 0.1, 1)
    d, _i = cKDTree(gear).query(p, workers=-1)
    ln *= np.clip((d - 0.012) / 0.030, 0.05, 1)
    return np.clip(col, 0, 1), np.clip(ln, 0, 1), st
