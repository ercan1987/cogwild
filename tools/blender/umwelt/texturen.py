"""Gemalte Texturen für die Landschaft, alle gerechnet und nahtlos kachelbar: Fels aus gestapelten runden Steinen, Sand, Gras von oben,
Wegstein, Holz, dazu Wasserwellen (Normalen) und Schaumflecken. Aufruf: python3 tools/blender/umwelt/texturen.py [name ...]
Ergebnis: assets/textures/umwelt/<name>_farbe.png und <name>_normal.png. Farben stammen aus der Vorlage A (docs/LEVEL_GRAFIK.md)."""
import os
import sys

import cv2
import numpy as np
from scipy.spatial import cKDTree

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/textures/umwelt"))
N = 1024


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def fbm(n, beta, seed):
    """Kachelbares Rauschen (0..1): weißes Rauschen, dessen feine Anteile mit 1/f^beta gedämpft sind."""
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    k = np.hypot(f[:, None], f[None, :])
    k[0, 0] = 1.0
    spec = np.fft.fft2(rng.standard_normal((n, n))) / k ** beta
    spec[0, 0] = 0
    a = np.real(np.fft.ifft2(spec))
    return ((a - a.min()) / (a.max() - a.min())).astype(np.float32)


def wrap_blur(a, sigma):
    """Weichzeichnen über den Rand hinweg, damit die Kachel nahtlos bleibt."""
    pad = int(sigma * 3) + 2
    wide = np.pad(np.asarray(a, np.float32), ((pad, pad), (pad, pad)) + ((0, 0),) * (np.ndim(a) - 2), mode="wrap")
    return cv2.GaussianBlur(wide, (0, 0), sigma)[pad:-pad, pad:-pad]


def normal_map(height, strength):
    """Normalen aus einem Höhenbild (kachelbar)."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def save(name, kind, img):
    os.makedirs(OUT, exist_ok=True)
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(f"{OUT}/{name}_{kind}.png", a[:, :, ::-1] if a.ndim == 3 else a)
    print(f"{name}_{kind}.png", a.shape)


def painted(img, strokes=7.0, seed=3):
    """Pinselduktus: Farbe entlang verwirbelter Bahnen leicht verziehen und Flächen beruhigen, Kanten bleiben stehen."""
    n = img.shape[0]
    ang = fbm(n, 2.2, seed) * 12.0
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    out = cv2.remap(img.astype(np.float32), (xx + np.cos(ang) * strokes) % n, (yy + np.sin(ang) * strokes) % n, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    wide = np.tile(out, (3, 3, 1))[n - 32:2 * n + 32, n - 32:2 * n + 32]
    calm = cv2.bilateralFilter(wide, 9, 0.12, 6)
    return calm[32:-32, 32:-32]


def stones(n=N, rows=7, cols=5, seed=11):
    """Steinmauer: Zellen um versetzt gestreute Punkte. Gibt (Höhe 0..1, Nummer des Steins, Abstand zur Fuge in Bildpunkten) zurück."""
    rng = np.random.default_rng(seed)
    pts = []
    for r in range(rows):
        for c in range(cols):
            pts.append(((c + 0.5 * (r % 2) + rng.uniform(0.15, 0.85)) / cols % 1.0, (r + rng.uniform(0.2, 0.8)) / rows))
    pts = np.array(pts)
    squash = rows / cols * 0.82                               # Steine liegen: breiter als hoch
    tiles = np.vstack([pts + (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]) * (1.0, 1.0 / squash)
    yy, xx = np.mgrid[0:n, 0:n] / n
    warp = (fbm(n, 2.0, seed + 1) - 0.5) * 0.05
    d, i = cKDTree(tiles).query(np.column_stack([(xx + warp).ravel(), (yy + warp.T).ravel() / squash]), k=2)
    gap = ((d[:, 1] - d[:, 0]) * n).reshape(n, n).astype(np.float32)
    ident = (i[:, 0] % len(pts)).reshape(n, n)
    return gap, ident, len(pts)


def rock():
    gap, ident, count = stones()
    rng = np.random.default_rng(4)
    round_ = 1 - np.exp(-gap / 26.0)                            # runde Kanten: steigt von der Fuge zur Steinmitte
    tilt = rng.uniform(-0.25, 0.25, (count, 2))
    yy, xx = np.mgrid[0:N, 0:N] / N
    lift = rng.uniform(0.75, 1.0, count)[ident] + tilt[ident, 0] * np.sin(xx * 12.6) * 0.3 + tilt[ident, 1] * np.cos(yy * 12.6) * 0.3
    height = round_ * lift + 0.10 * fbm(N, 1.6, 21) + 0.04 * fbm(N, 0.9, 22)
    palette = np.array([rgb(h) for h in ("#d9b27c", "#c99c69", "#e2c08d", "#bd9160", "#cfa878", "#b79a7c", "#dcb684", "#c2a070")])
    tone = palette[rng.integers(0, len(palette), count)][ident] * rng.uniform(0.88, 1.08, count)[ident][:, :, None]
    light = (np.roll(height, 3, 0) - np.roll(height, -3, 0))    # Licht von oben: Oberkanten hell, Unterkanten dunkel
    col = tone * (0.80 + 0.26 * round_[:, :, None]) * (1 + 1.5 * np.clip(light, -0.12, 0.14)[:, :, None])
    col *= (0.90 + 0.20 * fbm(N, 1.3, 23))[:, :, None]
    joint = np.exp(-gap / 5.0)[:, :, None]
    col = col * (1 - joint) + rgb("#5a4634") * joint
    speck = (fbm(N, 0.2, 24) > 0.80)[:, :, None] * 0.05
    save("fels", "farbe", painted(col - speck, 5.0))
    save("fels", "normal", normal_map(wrap_blur(height, 1.2), 5.5))


def sand():
    yy, xx = np.mgrid[0:N, 0:N] / N
    soft = fbm(N, 2.3, 31)
    ripple = 0.5 + 0.5 * np.sin((yy * 26 + 2.2 * np.sin(xx * 6.283 * 2 + 4 * soft)) * 6.283)
    grain = fbm(N, 0.15, 32)
    height = 0.55 * soft + 0.10 * ripple * wrap_blur(fbm(N, 2.0, 33), 6) + 0.05 * grain
    col = rgb("#f4d07d") * (0.90 + 0.16 * soft[:, :, None]) + (rgb("#ffe9a6") - rgb("#f4d07d")) * (0.35 * ripple * soft)[:, :, None]
    col = col - 0.07 * (grain > 0.83)[:, :, None] + 0.06 * (grain < 0.14)[:, :, None]
    save("sand", "farbe", painted(col, 4.0, 5))
    save("sand", "normal", normal_map(wrap_blur(height, 1.5), 2.2))


def grass():
    rng = np.random.default_rng(41)
    patch = fbm(N, 2.2, 42)[:, :, None]
    canvas = rgb("#6fa52c") * (1 - patch) + rgb("#8cbf35") * patch
    big = np.ascontiguousarray(np.tile(canvas, (3, 3, 1)))
    tones = [rgb(h) for h in ("#5d9624", "#79b22f", "#96c83c", "#aed44a", "#4f8a22", "#88bd33", "#c2dc58")]
    for _ in range(9000):                                       # kurze Pinselstriche als Halme, in Büscheln gleicher Richtung
        x, y = rng.uniform(0, N, 2)
        a = fbm_dir[int(y) % N, int(x) % N] + rng.normal(0, 0.5)
        ln, w = rng.uniform(14, 34), int(rng.integers(2, 5))
        c = tones[int(rng.integers(0, len(tones)))] * rng.uniform(0.9, 1.1)
        for ox in (0, N, 2 * N):
            for oy in (0, N, 2 * N):
                p0 = (int(x + ox), int(y + oy))
                p1 = (int(x + ox + np.cos(a) * ln), int(y + oy + np.sin(a) * ln))
                if -40 < p0[0] - N < N + 40 and -40 < p0[1] - N < N + 40:
                    cv2.line(big, p0, p1, tuple(float(v) for v in c), w, cv2.LINE_AA)
    col = big[N:2 * N, N:2 * N]
    save("gras", "farbe", painted(col, 3.0, 6))


def slab():
    soft, fine = fbm(N, 2.1, 51), fbm(N, 0.6, 52)
    cracks = np.zeros((3 * N, 3 * N), np.float32)
    rng = np.random.default_rng(53)
    for _ in range(14):
        p = rng.uniform(N, 2 * N, 2)
        a = rng.uniform(0, 6.283)
        for _s in range(int(rng.integers(20, 60))):
            a += rng.normal(0, 0.35)
            q = p + np.array([np.cos(a), np.sin(a)]) * 9
            for ox in (-N, 0, N):
                for oy in (-N, 0, N):
                    cv2.line(cracks, (int(p[0] + ox), int(p[1] + oy)), (int(q[0] + ox), int(q[1] + oy)), 1.0, 2, cv2.LINE_AA)
            p = q
    cracks = wrap_blur(cracks[N:2 * N, N:2 * N], 0.8)
    height = 0.6 * soft + 0.2 * fine - 0.5 * cracks
    col = (rgb("#e6bd7e") * (0.86 + 0.22 * soft[:, :, None]) + (rgb("#f2d29a") - rgb("#e6bd7e")) * (fine > 0.6)[:, :, None] * 0.5) * (1 - 0.45 * cracks[:, :, None])
    save("stein", "farbe", painted(col, 4.0, 7))
    save("stein", "normal", normal_map(wrap_blur(height, 1.2), 3.0))


def wood():
    yy, xx = np.mgrid[0:N, 0:N] / N
    rng = np.random.default_rng(61)
    f = np.fft.fftfreq(N)
    spec = np.fft.fft2(rng.standard_normal((N, N))) / (1e-3 + np.abs(f[None, :]) * 30 + np.abs(f[:, None]) * 0.6) ** 1.4
    grain = np.real(np.fft.ifft2(spec))
    grain = ((grain - grain.min()) / (grain.max() - grain.min())).astype(np.float32)
    plank = np.floor(yy * 6)
    shade = rng.uniform(0.82, 1.1, 6)[plank.astype(int) % 6]
    edge = np.abs((yy * 6) % 1 - 0.5) * 2                        # 0 Mitte .. 1 Fuge
    gapline = np.clip((edge - 0.93) / 0.07, 0, 1)
    height = 0.5 * grain + 0.3 * (1 - edge ** 6) - 0.6 * gapline
    col = (rgb("#a8672a") * (1 - grain[:, :, None]) + rgb("#d09347") * grain[:, :, None]) * shade[:, :, None] * (1 - 0.55 * gapline[:, :, None])
    save("holz", "farbe", painted(col, 2.0, 8))
    save("holz", "normal", normal_map(wrap_blur(height, 1.0), 3.5))


def water():
    """Wellen als Normalen und ein Fleckenmuster für Schaum und Lichtnetz (ein Kanal)."""
    yy, xx = np.mgrid[0:N, 0:N] / N * 6.283185
    h = np.zeros((N, N), np.float32)
    rng = np.random.default_rng(71)
    for _ in range(14):
        kx, ky = rng.integers(-7, 8, 2)
        if kx == 0 and ky == 0:
            continue
        h += np.sin(xx * kx + yy * ky + rng.uniform(0, 6.283)) / np.hypot(kx, ky) ** 1.2
    h = h / np.abs(h).max() * 0.5 + 0.5 + 0.25 * (fbm(N, 1.7, 72) - 0.5)
    save("wasser", "normal", normal_map(h.astype(np.float32), 9.0))
    pts = np.random.default_rng(73).uniform(0, 1, (90, 2))
    tiles = np.vstack([pts + (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    d, _i = cKDTree(tiles).query(np.column_stack([(xx / 6.283185).ravel(), (yy / 6.283185).ravel()]), k=2)
    web = 1 - np.clip((d[:, 1] - d[:, 0]) * 26, 0, 1).reshape(N, N)          # helle Stege zwischen den Zellen
    save("schaum", "muster", wrap_blur(web.astype(np.float32), 1.5))


fbm_dir = fbm(N, 2.4, 40) * 9.0                              # Halmrichtung der Grasbüschel
def shingles():
    """Dachschindeln als Helligkeitsmuster: versetzte Reihen runder Schindeln, jede etwas anders hell, dunkle Fuge unter der Rundung."""
    rows, cols = 8, 6
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
    r = np.floor(y * rows)
    u = (x * cols + 0.5 * (r % 2)) % cols
    c = np.floor(u)
    fx, fy = u - c - 0.5, y * rows - r                                  # in der Schindel: quer -0.5..0.5, hoch 0 (oben) .. 1 (unten)
    tone = np.random.default_rng(9).uniform(0.74, 1.06, (rows, cols))[r.astype(int) % rows, c.astype(int) % cols]
    lum = tone * (0.78 + 0.27 * fy)                                      # zur unteren Kante hin heller
    lum = np.where(fy > 0.70 + 0.28 * np.sqrt(np.clip(1 - (2 * fx) ** 2, 0, 1)), 0.36, lum)      # Schatten unter der runden Kante
    lum = lum * (1 - 0.35 * np.exp(-((np.abs(fx) - 0.5) / 0.035) ** 2)) * (0.92 + 0.16 * fbm(N, 1.8, 77))
    save("schindel", "farbe", painted(np.repeat((lum * 0.66)[::-1, :, None], 3, 2), 2.0, 12))      # gespiegelt: im Spiel läuft die Höhe nach oben


ALL = {"fels": rock, "sand": sand, "gras": grass, "stein": slab, "holz": wood, "wasser": water, "schindel": shingles}
if __name__ == "__main__":
    for name in ([a for a in sys.argv[1:] if a in ALL] or ALL):
        ALL[name]()
