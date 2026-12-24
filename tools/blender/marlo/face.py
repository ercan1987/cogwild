"""Marlos Gesichtsteile: Zähne, Schnurrhaare, Stirnlocke, Pünktchen, Krallen, Augenränder und die Iris-Textur. Alles außer dots()
steht in Kopfmaßen (pose.py): build_marlo dreht es mit dem Kopf in die Haltung."""
import math

import numpy as np
from mathutils import Vector

import body
import kit
import limbs
import pose
from body import EYE, EYE_R
from sdf import Points


def mouth():
    parts = []
    spec = [(0.027, -0.540, 1.738, 0.023, 0.013, 0.037), (0.074, -0.528, 1.746, 0.014, 0.010, 0.021), (0.088, -0.480, 1.624, 0.010, 0.008, 0.015)]
    for x, y, z, a, b, c in spec:
        for s in (-1, 1):
            parts.append(kit.color(kit.ball("Zahn", (s * x, y, z), 1.0, 14, (a, b, c)), lambda p, n: kit.flat(p, "#F3EAD6"), 0.7))
    return parts


def whiskers():
    """Schnurrhaare in Kopfmaßen (build_marlo dreht sie mit dem Kopf)."""
    parts = []
    for s in (-1, 1):
        for dz, up, ln in ((0.035, 0.05, 0.40), (0.0, -0.01, 0.42), (-0.035, -0.10, 0.38)):
            a = np.array((s * 0.235, -0.535, 1.80 + dz))
            q = [a + np.array((s * ln * t, 0.10 * t, up * t + 0.035 * math.sin(t * 2.6) - 0.05 * t * t)) for t in np.linspace(0, 1, 12)]
            parts.append(kit.color(kit.tube("Schnurrhaar", q, [0.0036 * (1 - t * 0.85) for t in np.linspace(0, 1, 12)], sides=5), lambda p, n: kit.flat(p, "#4A2A1C")))
    return parts


def forelock():
    """Kleine Stirnlocke unter der Hutkrempe (Kopfmaße), wie gezeichnet."""
    parts = []
    for x, lean, ln in ((-0.050, -0.030, 0.070), (-0.018, -0.008, 0.088), (0.018, 0.012, 0.082), (0.050, 0.034, 0.064)):
        q = [np.array((x + lean * t, -0.292 - 0.045 * math.sin(t * 2.2), 2.300 - ln * t)) for t in np.linspace(0, 1, 9)]
        parts.append(kit.color(kit.tube("Stirnlocke", q, [0.013 * (1 - t * 0.8) for t in np.linspace(0, 1, 9)], sides=6), lambda p, n: kit.speckle(p, "#5E3118", 0.10)))
    return parts


def dots(skin):
    """Pünktchen am Ansatz der Schnurrhaare (auf dem gedrehten Kopf) und die Krallen an den Zehen."""
    parts = []
    for s in (-1, 1):
        for x, z in ((0.17, 1.80), (0.20, 1.772), (0.155, 1.765)):
            start, aim = pose.turn(np.array([(s * x, -1.5, z), (s * x, -0.5, z)]))
            h = skin.t.ray_cast(Vector(start), Vector(aim - start))
            parts.append(kit.color(kit.ball("Punkt", tuple(h[0] + h[1] * 0.012), 0.0058, 8), lambda p, n: kit.flat(p, "#7A5238")))
        for x, y in limbs.TOES:
            parts.append(kit.color(kit.ball("Kralle", (s * x, y - 0.060, 0.048), 1, 10, (0.014, 0.024, 0.013)), lambda p, n: kit.flat(p, "#8E6E54"), 0.5))
    return parts


def socket(q):
    """Flächen der Augenhöhlen (Punkte in Kopfmaßen): Sie bekommen in der Textur einen eigenen Platz. Sonst fallen sie beim Abwickeln
    mit der Schläfe auf dieselbe Stelle, und neben dem Auge erscheint ein dunkler Fleck."""
    d = np.linalg.norm(np.column_stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]]) - np.array(EYE), axis=1)
    return d < EYE_R * 1.12


def rim(s, n=56):
    """Dunkler Rand rund um das Auge wie gezeichnet: Er folgt der Kante, an der der Augapfel aus dem Kopf tritt; oben etwas kräftiger."""
    c = np.array((s * EYE[0], EYE[1], EYE[2]))
    at = lambda a, b, lift=0.004: c + np.array((math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b))) * (EYE_R + lift)
    pts = []
    for b in np.linspace(0, math.tau, n, endpoint=False):
        lo, hi = 0.05, 2.4                             # Winkel von "geradeaus": sichtbar .. im Kopf
        for _ in range(24):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if float(body.skull(Points(at(mid, b)[None]))[0]) > 0 else (lo, mid)
        pts.append(Vector(at(lo, b, 0.009)))
    wide = [0.0098 + 0.0042 * max(0.0, math.sin(b)) for b in np.linspace(0, math.tau, n, endpoint=False)]
    flat = kit.tube("Augenrand", pts, wide, True, 8, 0.42, [(p - Vector(c)).normalized() for p in pts])       # flaches Band, liegt an
    return kit.color(flat, lambda p, nr: kit.flat(p, "#24100A"), 0.04)


def eye_image(size=512, dark="#4A250E", light="#8E5422", grow=1.05):
    """Iris-Textur (sRGB, 0..1): Augenweiß mit Schatten oben, dunkelbraune Iris mit Rand und Strahlen, große Pupille, ein Glanzpunkt."""
    g = (np.arange(size * 2) + 0.5) / (size * 2) * 2 - 1
    x, z = np.meshgrid(g * 0.130 / grow, g * 0.130 / grow)      # Zeile 0 = unten (wie Blender-Bilder); Maße für einen Augapfel von 0,13, Iris um grow größer
    r, a = np.hypot(x, z), np.arctan2(z, x)
    s = lambda d, w=0.0012: np.clip(0.5 - d / w, 0, 1)[..., None]
    hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    col = hexc("#FCF8F1") * (1 - 0.18 * np.clip((z - 0.050) / 0.06, 0, 1))[..., None]
    ray = 0.5 + 0.5 * np.sin(a * 23 + 2 * np.sin(a * 7))
    iris = hexc(dark) + (hexc(light) - hexc(dark)) * np.clip((r - 0.046) / 0.032 * 0.7 + 0.25 * ray - 0.35 * z / 0.08, 0, 1)[..., None]
    col = col + (hexc("#2C140A") - col) * s(r - 0.0855)
    col = col + (iris - col) * s(r - 0.0795, 0.004)
    col = col + (hexc("#0C0706") - col) * s(r - 0.0545, 0.003)
    col = col + (1 - col) * s(np.hypot(x - 0.036, z - 0.036) - 0.0165, 0.002)
    return col.reshape(size, 2, size, 2, 3).mean((1, 3))
