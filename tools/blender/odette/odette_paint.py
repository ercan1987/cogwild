"""Farben auf Odettes Körper: pflaumenviolettes Gefieder, cremefarbenes Gesicht und Vorderseite, Brauen, Mundwinkel."""
import numpy as np
from scipy.spatial import cKDTree

from kit import lin
from odette_body import EYE, EYE_R, MOUTH, MOUTH_R, SMILE
from paint import noise, soft


def cream(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    top = np.interp(x, [0, .02, .06, .11, .16, .20], [1.596, 1.622, 1.700, 1.738, 1.718, 1.660])
    side = np.interp(z, [1.30, 1.40, 1.50, 1.60, 1.72], [.150, .176, .196, .198, .170])
    face = np.maximum.reduce([z - top, 1.30 - z, x - side, y + 0.03])
    w = np.interp(z, [.30, .37, .46, .60, .78, .95, 1.10, 1.22, 1.34], [.0, .07, .135, .175, .185, .165, .120, .100, .150])
    front = np.maximum.reduce([x - w, y + 0.01, z - 1.36, 0.30 - z])
    return np.minimum(face, front)


def body_maps(p, n, gear):
    st = noise(p * np.array([150, 150, 34]), 1) * 0.6 + noise(p * np.array([300, 300, 70]), 2) * 0.4
    big = noise(p * 8.0, 3)
    warp = (noise(p * np.array([105, 105, 24]), 4) - 0.5) * 0.034
    x, ax, z = p[:, 0], np.abs(p[:, 0]), p[:, 2]
    fur = lin("#2C1535") * (1 - st)[:, None] + lin("#5B3068") * st[:, None]
    fur *= (0.84 + 0.32 * big)[:, None] * (0.82 + 0.26 * np.clip(n[:, 2] * 0.5 + 0.5, 0, 1))[:, None]
    cr = lin("#E6CBA0") * (1 - st)[:, None] + lin("#FFF1D6") * st[:, None]
    c = soft(cream(p) + warp, 0.014)[:, None]
    col = fur * (1 - c) + cr * c
    ln = np.ones(len(p))
    # Wangenröte und Sommersprossen
    for sx in (-1, 1):
        r = np.linalg.norm((p - np.array((sx * 0.158, -0.150, 1.432))) / np.array((0.055, 0.075, 0.036)), axis=1)
        b = (np.clip(1 - r, 0, 1) * 0.55)[:, None] * c
        col = col * (1 - b) + lin("#F2A08E") * b
    freck = soft(noise(p * 62.0, 9) * -1 + 0.90, 0.05) * np.clip(1 - np.abs(z - 1.455) / 0.055, 0, 1) * np.clip((ax - 0.085) / 0.03, 0, 1) * c[:, 0]
    col = col * (1 - 0.55 * freck)[:, None] + lin("#A2654A") * (0.55 * freck)[:, None]
    # Brauen: schmal, geschwungen, die linke keck hochgezogen
    lift = np.where(x > 0, 0.020, 0.0)
    b = np.abs(z - (1.692 + lift - np.where(ax > 0.120, 8.0, 2.2) * (ax - 0.120) ** 2)) - np.interp(ax, [.050, .065, .095, .150, .195, .21], [.004, .012, .0135, .010, .003, .0])
    b = soft(np.maximum.reduce([b, 0.048 - ax, ax - 0.205, p[:, 1] + 0.04]) + warp * 0.10, 0.006)[:, None]
    col = col * (1 - b) + lin("#25102C") * b
    ln *= 1 + 0.5 * b[:, 0]
    # Augenrand
    e = np.linalg.norm(np.stack([ax, p[:, 1], z], 1) - np.array(EYE), axis=1)
    rim = soft(e - EYE_R - 0.010, 0.006)[:, None]
    col = col * (1 - rim) + lin("#4A2540") * rim
    ln *= np.clip((e - EYE_R - 0.010) / 0.035, 0, 1) * 0.8 + 0.2 * (e > EYE_R + 0.014)
    # Mund
    zz = z - MOUTH[2] - (SMILE - 0.05) * x ** 2
    m = np.sqrt((x / (MOUTH_R[0] - 0.008)) ** 2 + ((p[:, 1] - MOUTH[1]) / (MOUTH_R[1] + 0.006)) ** 2 + (zz / MOUTH_R[2]) ** 2) - 1
    inside = soft((m - 0.10) * 0.05, 0.006)[:, None]
    col = col * (1 - inside) + lin("#3A0B14") * inside
    ln *= (1 - inside[:, 0]) * np.clip((m - 0.1) / 0.5, 0.05, 1)
    # Gesicht samtig, Schnabelansatz und Schenkel auslaufend, unter Tuch und Federn angelegt
    ln *= 1 - 0.45 * np.clip((-p[:, 1] - 0.05) / 0.12, 0, 1) * (z > 1.32)
    ln *= np.clip((np.linalg.norm(p - np.array((0, -0.235, 1.470)), axis=1) - 0.095) / 0.06, 0.1, 1)
    ln *= np.clip((z - 0.215) / 0.05, 0.1, 1)
    d, _i = cKDTree(gear).query(p, workers=-1)
    ln *= np.clip((d - 0.012) / 0.030, 0.05, 1)
    return np.clip(col, 0, 1), np.clip(ln, 0, 1), st
