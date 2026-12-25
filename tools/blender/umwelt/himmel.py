"""Wolkenband für den gemalten Himmel: Haufenwolken als Rundbild (einmal um den Horizont), nahtlos in der Breite.
Aufruf: python3 tools/blender/umwelt/himmel.py -> assets/textures/umwelt/wolken_band.png (RGBA). Jede Wolke ist ein Haufen runder Ballen
mit flacher Unterseite; oben weiß im Sonnenlicht, unten bläulich-violett im Schatten, wie in der Vorlage A."""
import os

import cv2
import numpy as np

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/textures/umwelt"))
W, H = 4096, 512
LIGHT, MID, SHADE = np.array([1.0, 0.995, 0.97]), np.array([0.86, 0.90, 0.98]), np.array([0.62, 0.69, 0.88])


def cloud(rng, size):
    """Ballen einer Wolke: (x, y, Radius) in Bildpunkten um ihren Fußpunkt; y zeigt nach oben. Unten eine breite Reihe, darüber türmen
    sich zur Mitte hin weitere Ballen."""
    puffs, width = [], size * rng.uniform(2.2, 3.4)
    for row, count in enumerate((int(rng.integers(6, 10)), int(rng.integers(3, 6)), int(rng.integers(1, 3)))):
        span = width * (1.0, 0.55, 0.25)[row]
        for i in range(count):
            t = (i + rng.uniform(0.2, 0.8)) / count * 2 - 1
            r = size * (0.42, 0.40, 0.34)[row] * (0.75 + 0.5 * (1 - t * t)) * rng.uniform(0.8, 1.15)
            puffs.append((t * span * 0.5 + rng.uniform(-0.1, 0.1) * size, r * 0.75 + size * 0.48 * row * rng.uniform(0.8, 1.1), r))
    return puffs


def paint(rng, size):
    """Eine Wolke in ihrem eigenen Feld: (Dichte, Licht, Höhe über der Unterkante), jeweils mit flacher Unterseite."""
    puffs = cloud(rng, size)
    half_w, top = int(max(abs(p[0]) + p[2] for p in puffs)) + 6, int(max(p[1] + p[2] for p in puffs)) + 6
    yy, xx = np.mgrid[-top:int(size * 0.4) + 1, -half_w:half_w + 1].astype(np.float32)
    dens, lit = np.zeros_like(xx), np.zeros_like(xx)
    for px, py, r in puffs:
        d = np.clip(1 - np.hypot(xx - px, yy + py) / r, 0, 1)
        up = np.clip(0.50 + 0.80 * ((-py - yy) / r * 0.85 - (xx - px) / r * 0.30), 0, 1)       # Kugel von oben links beleuchtet
        lit = np.where(d > dens, up, lit)
        dens = np.maximum(dens, d)
    dens *= np.clip(1 - (yy - size * 0.06) / (size * 0.10), 0, 1)                             # flache Unterseite
    return dens, lit, np.clip(-yy / (size * 1.1), 0, 1), half_w, top


def main():
    rng = np.random.default_rng(7)
    wide = np.zeros((3, H, 3 * W), np.float32)              # Dichte, Licht, Höhe über der Unterkante – dreimal nebeneinander für die Naht
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
    places = [(rng.uniform(0, W), H * rng.uniform(0.46, 0.84), rng.uniform(46, 96)) for _ in range(20)]
    places += [(rng.uniform(0, W), H * rng.uniform(0.82, 0.93), rng.uniform(16, 30)) for _ in range(26)]      # kleine ferne Wolken am Horizont
    for cx, cy, size in sorted(places, key=lambda p: p[2]):
        dens, lit, base, half_w, top = paint(rng, size)
        y0, y1 = int(cy) - top, int(cy) - top + dens.shape[0]
        cut = slice(max(0, -y0), dens.shape[0] - max(0, y1 - H))
        for shift in (0, W, 2 * W):
            x0 = int(cx) + shift - half_w
            if x0 < 0 or x0 + dens.shape[1] > 3 * W:
                continue
            view = wide[:, max(y0, 0):min(y1, H), x0:x0 + dens.shape[1]]
            better = dens[cut] > view[0]
            view[1][better], view[2][better] = lit[cut][better], base[cut][better]
            view[0] = np.maximum(view[0], dens[cut])
    dens, lit, base = wide[:, :, W:2 * W]
    soft = cv2.GaussianBlur(np.pad(dens, ((0, 0), (16, 16)), mode="wrap"), (0, 0), 2.2)[:, 16:-16]
    alpha = np.clip((soft - 0.06) / 0.20, 0, 1) ** 0.8
    tone = np.clip(0.25 + 0.75 * lit * (0.55 + 0.45 * base), 0, 1)
    tone = cv2.GaussianBlur(np.pad(tone, ((0, 0), (16, 16)), mode="wrap"), (0, 0), 3.0)[:, 16:-16]
    col = np.where(tone[:, :, None] > 0.55, MID + (LIGHT - MID) * ((tone[:, :, None] - 0.55) / 0.45), SHADE + (MID - SHADE) * (tone[:, :, None] / 0.55))
    haze = np.clip((yy / H - 0.78) / 0.22, 0, 1)[:, :, None]      # zum Horizont im Dunst verblassen
    col = col * (1 - 0.35 * haze) + np.array([0.80, 0.92, 0.99]) * 0.35 * haze
    alpha = alpha * (1 - 0.45 * haze[:, :, 0])
    img = (np.clip(np.dstack([col[:, :, ::-1], alpha]), 0, 1) * 255 + 0.5).astype(np.uint8)
    os.makedirs(OUT, exist_ok=True)
    cv2.imwrite(f"{OUT}/wolken_band.png", img)
    print("wolken_band.png", img.shape)


main()
