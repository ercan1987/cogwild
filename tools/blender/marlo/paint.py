"""Fellzeichnung direkt auf die Textur: Für jeden Texel sind Position und Normale gebacken, daraus entstehen
Farbe (sRGB) und die Fellkarte (Rot = Haarlänge, Grün = Umgebungsverdeckung, Blau = Glanz)."""
import numpy as np
from scipy.spatial import cKDTree

from body import EYE, EYE_R, MOUTH, MOUTH_R, SMILE
from kit import lin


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


def cream(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    line = np.interp(x, [0, .06, .11, .17, .25, .33, .41, .50], [1.870, 1.880, 1.868, 1.852, 1.862, 1.905, 1.925, 1.900])
    face = np.maximum.reduce([z - line, 1.50 - z, y + np.interp(z, [1.45, 1.6, 1.75, 1.95], [0.16, 0.10, 0.075, 0.13])])
    w = np.interp(z, [.20, .27, .38, .58, .85, 1.10, 1.30, 1.45, 1.60], [.0, .13, .21, .285, .300, .270, .255, .285, .36])
    chest = np.maximum.reduce([x - w, y + 0.02, z - 1.62, 0.20 - z])
    return np.minimum(face, chest)


def body_maps(p, n, gear):
    """p, n: (N, 3); gear: Punkte von Gurten/Seil/Hut, dort liegt das Fell an."""
    st = noise(p * np.array([95, 95, 20]), 1) * 0.6 + noise(p * np.array([190, 190, 42]), 2) * 0.4      # Strähnen nach unten
    big = noise(p * 5.0, 3)
    warp = (noise(p * np.array([70, 70, 16]), 4) - 0.5) * 0.050
    fur = lin("#8E4420") * (1 - st)[:, None] + lin("#C06C34") * st[:, None]
    fur *= (0.86 + 0.28 * big)[:, None]
    up = np.clip(n[:, 2] * 0.5 + 0.5, 0, 1)
    fur *= (0.80 + 0.28 * up)[:, None]
    cr = lin("#DCC49A") * (1 - st)[:, None] + lin("#FBEDD2") * st[:, None]
    c = soft(cream(p) + warp, 0.022)[:, None]
    col = fur * (1 - c) + cr * c
    ln = np.ones(len(p))
    ax = np.abs(p[:, 0])
    # Brauen: dunkler Bogen über dem Auge
    b = np.abs(p[:, 2] - (2.168 - 3.2 * (ax - 0.165) ** 2)) - np.interp(ax, [.08, .10, .14, .20, .29, .32], [.008, .021, .026, .023, .008, .0])
    b = soft(np.maximum.reduce([b, 0.085 - ax, ax - 0.315, p[:, 1] + 0.15]) + warp * 0.15, 0.010)[:, None]
    col = col * (1 - b) + lin("#2C140B") * (0.8 + 0.5 * st)[:, None] * b
    # Augenrand
    e = np.sqrt((ax - EYE[0]) ** 2 + (p[:, 1] - EYE[1]) ** 2 + (p[:, 2] - EYE[2]) ** 2)
    rim = soft(e - EYE_R - 0.016, 0.008)[:, None]
    col = col * (1 - rim) + lin("#2A140C") * rim
    ln *= np.clip((e - EYE_R - 0.016) / 0.05, 0, 1) * 0.7 + 0.3 * (e > EYE_R + 0.022)
    # Mundhöhle
    zz = p[:, 2] - MOUTH[2] - (SMILE - 0.05) * p[:, 0] ** 2
    m = np.sqrt((p[:, 0] / (MOUTH_R[0] - 0.022)) ** 2 + ((p[:, 1] - MOUTH[1]) / 0.232) ** 2 + (zz / MOUTH_R[2]) ** 2) - 1
    puff = np.sqrt(((ax - 0.122) / 0.176) ** 2 + ((p[:, 1] + 0.462) / 0.146) ** 2 + ((p[:, 2] - 1.780) / 0.110) ** 2) - 1
    inside = soft(np.maximum(m - 0.07, -puff + 0.02) * 0.12, 0.010)
    lip = np.clip(1 - np.abs(m) / 0.10, 0, 1) * (puff > 0.01)
    col = col * (1 - inside)[:, None] + lin("#3A0B10") * inside[:, None]
    ln *= (1 - inside) * (1 - 0.9 * lip)
    # Gesicht kurzhaarig, Hände/Füße auslaufend, unter Hut und Gurten angelegt
    front = np.clip((-p[:, 1] - 0.15) / 0.25, 0, 1) * (p[:, 2] > 1.55)
    ln *= 1 - 0.55 * front
    ln *= np.clip((np.linalg.norm(np.stack([ax, p[:, 1], p[:, 2]], 1) - np.array((0.72, -0.105, 0.82)), axis=1) - 0.06) / 0.10, 0.15, 1)
    ln *= np.clip((p[:, 2] - 0.05) / 0.10, 0.1, 1)
    d, _i = cKDTree(gear).query(p, workers=-1)
    ln *= np.clip((d - 0.022) / 0.045, 0.05, 1)
    ln *= np.clip((2.33 - p[:, 2]) / 0.06, 0, 1)
    return np.clip(col, 0, 1), np.clip(ln, 0, 1), st
