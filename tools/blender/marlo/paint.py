"""Fellzeichnung direkt auf die Textur: Für jeden Texel sind Position und Normale gebacken, daraus entstehen
Farbe (sRGB) und die Fellkarte (Rot = Haarlänge, Grün = Umgebungsverdeckung, Blau = Glanz)."""
import numpy as np
from scipy.spatial import cKDTree

import limbs
import pose
from body import EAR_DISH, EYE, EYE_R, MOUTH, MOUTH_R, PAD, SMILE, ear_field
from kit import lin
from sdf import Points

FUR, CREAM = ("#5A3319", "#744927"), ("#C2A57C", "#E8D4AA")           # Fell kastanienbraun (dunkel, hell), helles Fell – an der Vorlage abgegriffen
PAW = ("#2B170B", "#412515")                                          # Hände und Füße: dunkelbraun, kurz behaart


def noise(p, seed=0):
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                n = (i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791 ^ (seed * 2654435761)
                h = ((n ^ (n >> 13)) * 1274126177 & 0x7fffffff) / 0x7fffffff
                out = out + h * np.abs(1 - dx - f[:, 0]) * np.abs(1 - dy - f[:, 1]) * np.abs(1 - dz - f[:, 2])
    return out


def soft(d, w):
    """1 innerhalb (d < 0), 0 außerhalb, weich über Breite w."""
    return np.clip(0.5 - d / w, 0, 1)


def cream(p, q):
    """Helles Fell: Schnauze, Wangen und Kinn (q = Punkte in Kopfmaßen) sowie Brust und Bauch (p = Punkte der Haltung, ohne die Arme)."""
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    line = np.interp(x, [0, .07, .12, .20, .30, .38, .46, .52], [1.925, 1.935, 1.930, 1.922, 1.925, 1.930, 1.915, 1.885])
    face = np.maximum.reduce([z - line, 1.50 - z, y - np.interp(z, [1.45, 1.58, 1.72, 1.86, 1.95], [-0.12, 0.02, 0.07, 0.03, -0.10])])
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    w = np.interp(z, [.20, .27, .38, .58, .85, 1.10, 1.30, 1.45, 1.60], [.0, .13, .21, .285, .300, .280, .290, .310, .36])
    chest = np.maximum.reduce([x - w, y + 0.02, z - 1.62, 0.20 - z, 0.035 - limbs.arms(Points(p))])
    return np.minimum(face, chest)


def body_maps(p, n, gear):
    """p, n: (N, 3); gear: Punkte von Gurten/Seil/Hut, dort liegt das Fell an."""
    q = pose.unturn(p)                                # Gesicht wird in Kopfmaßen gemalt
    st = noise(p * np.array([95, 95, 20]), 1) * 0.6 + noise(p * np.array([190, 190, 42]), 2) * 0.4      # Strähnen nach unten
    big = noise(p * 5.0, 3)
    warp = (noise(p * np.array([70, 70, 16]), 4) - 0.5) * 0.050
    fur = lin(FUR[0]) * (1 - st)[:, None] + lin(FUR[1]) * st[:, None]
    fur *= (0.90 + 0.20 * big)[:, None]
    up = np.clip(n[:, 2] * 0.5 + 0.5, 0, 1)
    fur *= (0.80 + 0.28 * up)[:, None]
    fur *= (0.55 + 0.45 * np.clip((p[:, 2] - 0.12) / 0.30, 0, 1))[:, None]                        # Beine unten dunkler, wie gezeichnet
    fur *= (1 - 0.38 * soft(limbs.tail(Points(p)) - 0.03, 0.04) * (p[:, 2] < 0.9))[:, None]        # Schweif etwas dunkler
    cr = lin(CREAM[0]) * (1 - st)[:, None] + lin(CREAM[1]) * st[:, None]
    ax = np.abs(q[:, 0])
    mq = np.column_stack([ax, q[:, 1], q[:, 2]])
    ear = soft(ear_field(Points(mq)) - 0.008, 0.006)
    c = (soft(cream(p, q) + warp, 0.022) * (1 - ear))[:, None]
    col = fur * (1 - c) + cr * c
    # Hände und Füße: dunkles, kurzes Fell; Ohren kurzhaarig mit dunkler, glatter Mulde
    at = Points(p)
    limb = np.minimum(np.minimum(limbs.paw_field(at, -1), limbs.paw_field(at, 1)), limbs.foot_field(Points(np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]))))
    paw = soft(limb - 0.008, 0.006)
    col = col * (1 - paw)[:, None] + (lin(PAW[0]) * (1 - st)[:, None] + lin(PAW[1]) * st[:, None]) * ((0.85 + 0.30 * up) * paw)[:, None]
    dish = np.clip((1.22 - np.linalg.norm((mq - np.array(EAR_DISH)) / np.array((0.050, 0.050, 0.060)), axis=1)) / 0.12, 0, 1) * ear
    col = col * (1 - dish)[:, None] + lin("#3A1C11") * dish[:, None]
    ln = (1 - 0.74 * paw) * (1 - 0.45 * ear) * (1 - dish)
    # Brauen: kurzer, kräftiger dunkler Bogen über dem Auge, außen abfallend
    b = np.abs(q[:, 2] - (2.200 - np.where(ax > 0.21, 5.5, 2.6) * (ax - 0.21) ** 2)) - np.interp(ax, [.125, .14, .18, .24, .30, .32], [.0, .017, .024, .022, .011, .0])
    b = soft(np.maximum.reduce([b, 0.125 - ax, ax - 0.32, q[:, 1] + 0.15]) + warp * 0.12, 0.008)[:, None]
    col = col * (1 - b) + lin("#2C140B") * (0.8 + 0.5 * st)[:, None] * b
    ln = ln * (1 - 0.55 * b[:, 0])
    # Augenhöhle: dunkel bis an den Augenrand (face.rim), rund ums Auge ganz kurzes Fell, damit der Rand frei bleibt
    e = np.sqrt((ax - EYE[0]) ** 2 + (q[:, 1] - EYE[1]) ** 2 + (q[:, 2] - EYE[2]) ** 2)
    rim = soft(e - EYE_R - 0.012, 0.005)[:, None]
    col = col * (1 - rim) + lin("#2A140C") * rim
    ln *= np.clip((e - EYE_R - 0.022) / 0.05, 0, 1) * 0.88 + 0.12
    # Mundhöhle
    zz = q[:, 2] - MOUTH[2] - (SMILE - 0.05) * q[:, 0] ** 2
    m = np.sqrt((q[:, 0] / (MOUTH_R[0] - 0.022)) ** 2 + ((q[:, 1] - MOUTH[1]) / 0.232) ** 2 + (zz / MOUTH_R[2]) ** 2) - 1
    puff = np.sqrt(((ax - PAD[0][0]) / (PAD[1][0] + 0.004)) ** 2 + ((q[:, 1] - PAD[0][1]) / (PAD[1][1] + 0.004)) ** 2 + ((q[:, 2] - PAD[0][2]) / (PAD[1][2] + 0.004)) ** 2) - 1
    inside = soft(np.maximum(m - 0.07, -puff + 0.10) * 0.12, 0.010)
    lip = np.clip(1 - np.abs(m) / 0.10, 0, 1) * (puff > 0.01)
    col = col * (1 - inside)[:, None] + lin("#3A0B10") * inside[:, None]
    ln *= (1 - inside) * (1 - 0.9 * lip)
    # Furche von der Nase zur Oberlippe
    groove = soft(ax - 0.004, 0.004) * (q[:, 2] > 1.775) * (q[:, 2] < 1.855) * (q[:, 1] < -0.5)
    col = col * (1 - groove)[:, None] + lin("#5A3320") * groove[:, None]
    # Gesicht kurzhaarig, Hände/Füße auslaufend, unter Hut und Gurten angelegt
    front = np.clip((-q[:, 1] - 0.15) / 0.25, 0, 1) * (q[:, 2] > 1.55)
    ln *= 1 - 0.62 * front
    ln *= np.clip(np.linalg.norm(p - np.array(limbs.TAIL[-1]), axis=1) / 0.22, 0.3, 1)      # Schweifspitze läuft spitz aus
    ln *= np.clip((p[:, 2] - 0.05) / 0.10, 0.1, 1)
    d, _i = cKDTree(gear).query(p, workers=-1)
    ln *= np.clip((d - 0.022) / 0.045, 0.05, 1)
    ln *= np.clip((2.33 - q[:, 2]) / 0.06, 0, 1)
    return np.clip(col, 0, 1), np.clip(ln, 0, 1), st
