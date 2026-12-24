"""Misst die 2D-Vorlage am 3D-Kopf aus: legt docs/konzept/odette/gesicht_vorn_gross.png über die Kamera des Prüfbilds
"gesicht" (tools/tests/marlo_shot, Modus konzept) auf die Kopfform und zeigt sie von vorn in Modellkoordinaten (x, z).
So lassen sich Augen, Brauen, Mund und Kappe direkt in den Einheiten von odette_body.py ablesen.
Aufruf: python3 tools/blender/odette/vorlage_messen.py [ordner]  ->  <ordner>/frontal.png (Vorlage | Prüfbild | halb/halb)"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../marlo")]
import odette_body as body

ANGLE, DIST, LOOK, FOV, VIEW = 0.30, 4.4 * 2.62 * 0.36, 1.52, 14.0, 900          # wie marlo_shot.gd im Modus konzept
(ROLL, YAW, PITCH), PIVOT = body.POSE, np.array(body.PIVOT)


def attitude(p):
    rx = np.array([[math.cos(ROLL), 0, math.sin(ROLL)], [0, 1, 0], [-math.sin(ROLL), 0, math.cos(ROLL)]])
    rz = np.array([[math.cos(YAW), -math.sin(YAW), 0], [math.sin(YAW), math.cos(YAW), 0], [0, 0, 1]])
    rp = np.array([[1, 0, 0], [0, math.cos(PITCH), -math.sin(PITCH)], [0, math.sin(PITCH), math.cos(PITCH)]])
    h = np.clip((p[:, 2] - 1.17) / 0.17, 0, 1)
    h = (h * h * (3 - 2 * h))[:, None]
    return p + ((p - PIVOT) @ (rx @ rz @ rp).T + PIVOT - p) * h


def project(p):
    """Modellpunkte -> Bildpunkte im Vergleichsbild (Vorlage auf 707x1000 skaliert)."""
    q = attitude(np.asarray(p, float))
    gx, gy, gz = q[:, 0], q[:, 2], -q[:, 1]
    xr, zr = gx * math.cos(ANGLE) + gz * math.sin(ANGLE), -gx * math.sin(ANGLE) + gz * math.cos(ANGLE)
    f = VIEW / 2 / math.tan(math.radians(FOV / 2))
    px, py = VIEW / 2 + f * xr / (DIST - zr), VIEW / 2 - f * (gy - LOOK) / (DIST - zr)
    return np.stack([px * 1000 / VIEW - 130, py * 1000 / VIEW], 1)


def surface(x, z):
    """Tiefe der Kopfoberfläche (Augenöffnung: Augapfel) von vorn gesehen."""
    p = np.column_stack([x, np.full(len(x), -0.60), z])
    for _ in range(200):
        p[:, 1] += 0.45 * body.head(body.Points(p))
    for s in (-1, 1):
        g = body.Points(p)
        inside = body.almond(g, s) < 0
        r2 = body.EYE_R ** 2 - (x - s * body.EYE[0]) ** 2 - (z - body.EYE[2]) ** 2
        p[:, 1] = np.where(inside & (r2 > 0), body.EYE[1] - np.sqrt(np.maximum(r2, 0)), p[:, 1])
    return p


def sample(img, uv):
    a = np.asarray(img, float)
    x, y = np.clip(uv[:, 0], 0, a.shape[1] - 1.001), np.clip(uv[:, 1], 0, a.shape[0] - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy) + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy


def frontal(img, lo=(-0.30, 1.28), hi=(0.30, 1.80), k=1500):
    nx, nz = int((hi[0] - lo[0]) * k), int((hi[1] - lo[1]) * k)
    x, z = np.meshgrid(lo[0] + (np.arange(nx) + 0.5) / k, hi[1] - (np.arange(nz) + 0.5) / k)
    p = surface(x.ravel(), z.ravel())
    out = Image.fromarray(sample(img, project(p)).reshape(nz, nx, 3).astype(np.uint8))
    d = ImageDraw.Draw(out)
    for i in range(int(lo[0] * 20), int(hi[0] * 20) + 1):
        X = (i / 20 - lo[0]) * k
        d.line([(X, 0), (X, nz)], fill=(255, 60, 60) if i % 2 == 0 else (0, 160, 255), width=1)
        d.text((X + 2, 2), f"{i / 20:.2f}", fill=(0, 0, 0))
    for j in range(int(lo[1] * 20) + 1, int(hi[1] * 20) + 1):
        Z = (hi[1] - j / 20) * k
        d.line([(0, Z), (nx, Z)], fill=(255, 60, 60) if j % 2 == 0 else (0, 160, 255), width=1)
        d.text((2, Z + 2), f"{j / 20:.2f}", fill=(0, 0, 0))
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/od"
    ref = Image.open(os.path.join(HERE, "../../../docs/konzept/odette/gesicht_vorn_gross.png")).convert("RGB").resize((707, 1000), Image.LANCZOS)
    a = frontal(ref)
    shot = os.path.join(out, "pc/gesicht.png")
    parts = [a]
    if os.path.exists(shot):
        b = frontal(Image.open(shot).convert("RGB").resize((1000, 1000), Image.LANCZOS).crop((130, 0, 837, 1000)))
        parts += [b]
    w, h = a.size
    s = Image.new("RGB", (w * len(parts) + 10 * (len(parts) - 1), h), "white")
    for i, im in enumerate(parts):
        s.paste(im, (i * (w + 10), 0))
    s.save(os.path.join(out, "frontal.png"))


if __name__ == "__main__":
    main()
