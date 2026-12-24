"""Gurte, Seil mit Knoten, Kordel mit Schilfpfeife, Zähne, Schnurrhaare, Krallen, Lider, Augen."""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import kit
from body import EYE, EYE_R
from sdf import spline


class Skin:
    """Linien auf Marlos Körperoberfläche legen."""

    def __init__(self, body):
        self.t = BVHTree.FromPolygons([v.co for v in body.data.vertices], [list(p.vertices) for p in body.data.polygons])

    def lay(self, ctrl, n, off, closed=False):
        q = spline(list(ctrl) + ([ctrl[0]] if closed else []), n + (1 if closed else 0))[:n]
        hits = [self.t.find_nearest(Vector(map(float, p))) for p in q]
        nr = np.array([tuple(h[1]) for h in hits])
        for _ in range(3):   # Normalen beruhigen
            nr = nr * 0.5 + (np.roll(nr, 1, 0) + np.roll(nr, -1, 0)) * 0.25 if closed else np.vstack([nr[:1], (nr[:-2] + 2 * nr[1:-1] + nr[2:]) / 4, nr[-1:]])
            nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        p = np.array([tuple(h[0]) for h in hits]) + nr * off
        for _ in range(4):
            if closed:
                p = p * 0.5 + (np.roll(p, 1, 0) + np.roll(p, -1, 0)) * 0.25
            else:
                p[1:-1] = p[1:-1] * 0.5 + (p[:-2] + p[2:]) * 0.25
        return p, nr


def rope(name, pts, r=0.024, closed=False, pitch=0.085):
    """Gedrehtes Seil aus drei Litzen."""
    p, t, fr = kit.frames(pts, closed)
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    turns = ln[-1] / pitch
    if closed:
        turns = round(turns)
    out = []
    for k in range(3):
        a = ln / ln[-1] * turns * math.tau + k * math.tau / 3
        q = [p[i] + (fr[i][0] * math.cos(a[i]) + fr[i][1] * math.sin(a[i])) * r * 0.52 for i in range(len(p))]
        o = kit.tube(name, q, r * 0.60, closed, 7)
        out.append(kit.color(o, lambda c, n, k=k: kit.speckle(c, ("#C49A50", "#B88B42", "#CFA65C")[k], 0.14)))
    return out


def harness(skin):
    parts = []
    for s in (-1, 1):
        ctrl = [(s * 0.21, 0.36, 1.33), (s * 0.24, 0.20, 1.47), (s * 0.255, 0.02, 1.50), (s * 0.27, -0.20, 1.38), (s * 0.29, -0.30, 1.18),
                (s * 0.33, -0.26, 0.98), (s * 0.40, -0.06, 0.86), (s * 0.35, 0.25, 0.80)]
        p, n = skin.lay(ctrl, 44, 0.020)
        o = kit.tube("Gurt", p, 0.043, False, 8, 0.26, n)
        parts.append(kit.color(o, lambda c, m: kit.speckle(c, "#59582F", 0.10)))
        for e in (-0.034, 0.034):   # Ziernähte
            side = np.cross(np.gradient(p, axis=0), n)
            side /= np.linalg.norm(side, axis=1, keepdims=True)
            parts.append(kit.color(kit.tube("Gurtnaht", p + side * e + n * 0.011, 0.0032, sides=5), lambda c, m: kit.flat(c, "#8A8450")))
    loop = [(0.17, -0.05, 1.52), (0.13, -0.30, 1.30), (-0.02, -0.36, 1.11), (-0.20, -0.34, 0.94), (-0.38, -0.17, 0.83), (-0.42, 0.08, 0.80),
            (-0.28, 0.34, 0.86), (0.0, 0.36, 1.06), (0.16, 0.30, 1.32)]
    p, n = skin.lay(loop, 150, 0.030, True)
    parts += rope("Seil", p, 0.025, True)
    k, kn = skin.lay([(-0.235, -0.36, 0.905), (-0.236, -0.36, 0.904)], 2, 0.055)
    k, kn = Vector(k[0]), Vector(kn[0]).normalized()
    x = kn.cross(Vector((0, 0, 1))).normalized() * -1
    z = x.cross(kn) * -1
    z = z if z.z > 0 else -z
    at = lambda a, b, c: tuple(k + x * a + z * b + kn * c)
    knot = [at((math.sin(a) + 2 * math.sin(2 * a)) * 0.019, (math.cos(a) - 2 * math.cos(2 * a)) * 0.019, -math.sin(3 * a) * 0.020) for a in np.linspace(0, math.tau, 48, endpoint=False)]
    parts += rope("Knoten", knot, 0.021, True, 0.07)
    hang = [at(math.sin(a) * 0.045 * math.sin(a / 2) ** 0.6, -0.085 + math.cos(a) * 0.062, 0.004) for a in np.linspace(0.02, math.tau - 0.02, 36)]
    parts += rope("Schlaufe", hang, 0.018, False, 0.065)
    return parts + whistle(skin)


def whistle(skin):
    parts = []
    tip = (0.025, -0.36, 1.135)
    for s in (-1, 1):
        p, n = skin.lay([(s * 0.33, 0.0, 1.50), (s * 0.20, -0.27, 1.38), tip], 30, 0.014)
        parts.append(kit.color(kit.tube("Kordel", p, 0.0075, sides=6), lambda c, m: kit.speckle(c, "#8F6C36", 0.2)))
    top, n = skin.lay([tip, (tip[0], tip[1], tip[2] - 0.001)], 2, 0.046)
    a = top[0]
    b = a + np.array((0.022, 0.0, -0.215))
    prof = [0.030, 0.036, 0.036, 0.031, 0.031, 0.034, 0.034, 0.031, 0.031, 0.034, 0.034, 0.031]
    ts = [0.0, 0.03, 0.16, 0.19, 0.50, 0.52, 0.55, 0.57, 0.93, 0.95, 0.99, 1.0]
    w = kit.tube("Pfeife", [a + (b - a) * t for t in ts], [r for r in prof], sides=20)
    parts.append(kit.color(w, lambda c, m: kit.speckle(c, "#D2A562", 0.10), 0.35))
    for t, r in ((0.30, 0.016), (0.62, 0.0085), (0.74, 0.0085), (0.86, 0.0085)):
        parts.append(kit.color(kit.ball("Loch", tuple(a + (b - a) * t + np.array((0, -0.0275, 0))), r, 12, (1, 0.45, 0.8 if r > 0.01 else 1)), lambda c, m: kit.flat(c, "#2B1A0C")))
    return parts


def mouth():
    parts = []
    spec = [(0.036, -0.532, 1.706, 0.034, 0.015, 0.058), (0.096, -0.515, 1.694, 0.015, 0.010, 0.026), (0.110, -0.470, 1.592, 0.014, 0.010, 0.030)]
    for x, y, z, a, b, c in spec:
        for s in (-1, 1):
            parts.append(kit.color(kit.ball("Zahn", (s * x, y, z), 1.0, 14, (a, b, c)), lambda p, n: kit.flat(p, "#FFF8E8"), 0.8))
    return parts


def hairs(skin):
    parts = []
    for s in (-1, 1):
        for dz, up, ln in ((0.035, 0.05, 0.40), (0.0, -0.01, 0.42), (-0.035, -0.10, 0.38)):
            a = np.array((s * 0.235, -0.535, 1.80 + dz))
            q = [a + np.array((s * ln * t, 0.10 * t, up * t + 0.035 * math.sin(t * 2.6) - 0.05 * t * t)) for t in np.linspace(0, 1, 12)]
            parts.append(kit.color(kit.tube("Schnurrhaar", q, [0.0036 * (1 - t * 0.85) for t in np.linspace(0, 1, 12)], sides=5), lambda p, n: kit.flat(p, "#4A2A1C")))
        for i, (x, z) in enumerate(((0.17, 1.80), (0.20, 1.772), (0.155, 1.765))):   # Pünktchen am Schnurrhaaransatz
            h = skin.t.ray_cast(Vector((s * x, -1.5, z)), Vector((0, 1, 0)))
            parts.append(kit.color(kit.ball("Punkt", tuple(h[0] + h[1] * 0.012), 0.0058, 8), lambda p, n: kit.flat(p, "#7A5238")))
    for s in (-1, 1):   # Krallen
        for x, y in ((0.185, -0.312), (0.255, -0.352), (0.330, -0.352), (0.402, -0.312)):
            parts.append(kit.color(kit.ball("Kralle", (s * x, y, 0.045), 1, 10, (0.013, 0.022, 0.012)), lambda p, n: kit.flat(p, "#2A1712"), 0.6))
    return parts


def eyeball(s, eye=EYE, er=EYE_R, look=(-0.02, 0.0), toe=0.02):
    """Augapfel, dessen Pol in Blickrichtung zeigt; uv = Winkelabstand vom Blick (Iris zeichnet der Shader)."""
    g = Vector((s * toe + look[0], -1, look[1])).normalized()
    x = Vector((1, 0, 0)) - g * g.x
    x.normalize()
    z = g.cross(x)
    rings, seg = 28, 48
    v, uv = [], []
    for i in range(rings + 1):
        a = (i / rings) ** 1.2 * math.pi * 0.62
        for j in range(seg):
            b = j / seg * math.tau
            d = g * math.cos(a) + (x * math.cos(b) + z * math.sin(b)) * math.sin(a)
            v.append(tuple(Vector((s * eye[0], eye[1], eye[2])) + d * er))
            uv.append((0.5 + math.sin(a) * math.cos(b) * 0.5, 0.5 + math.sin(a) * math.sin(b) * 0.5))
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings) for j in range(seg)]
    o = kit.mesh("Auge", v, f)
    if o.data.polygons[seg * 3].normal.dot(o.data.polygons[seg * 3].center - Vector((s * eye[0], eye[1], eye[2]))) < 0:
        o.data.flip_normals()
    lay = o.data.uv_layers.new(name="UVMap")
    for lp in o.data.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    return kit.color(o, lambda p, n: kit.flat(p, "#FFFFFF"), 0.92)


def lid(s):
    """Oberlid: dünne Kugelschale über dem Augapfel mit dunkler Wimpernkante – gibt einen wachen, pfiffigen Blick."""
    c = Vector((s * EYE[0], EYE[1], EYE[2]))
    seg, rows = 40, 7
    v = []
    for i in range(rows + 1):
        for j in range(seg + 1):
            a = (j / seg - 0.5) * math.pi * 1.16
            e0 = 0.90 - 0.06 * s * math.sin(a) - 0.34 * (1 - math.cos(a))   # Kante: außen etwas tiefer
            e = e0 + (1.45 - e0) * (i / rows)
            v.append(tuple(c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * (EYE_R + 0.0075)))
    f = [(i * (seg + 1) + j, i * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j + 1, (i + 1) * (seg + 1) + j) for i in range(rows) for j in range(seg)]
    o = kit.color(kit.mesh("Lid", v, f), lambda p, n: kit.speckle(p, "#7A3B1B", 0.08), 0.15)
    edge = kit.tube("Wimpernkante", [Vector(p) for p in v[:seg + 1]], [0.0085 * math.sin(math.pi * (0.06 + 0.88 * j / seg)) ** 0.5 for j in range(seg + 1)], sides=8)
    return [o, kit.color(edge, lambda p, n: kit.flat(p, "#1E0D07"), 0.3)]


def eye_image(size=512, dark="#8A4716", light="#E19A3E", iris_size=1.0):
    """Iris-Textur (sRGB, 0..1): Augenweiß mit Schatten oben, bernsteinfarbene Iris mit Rand und Strahlen, Pupille, Glanz."""
    g = (np.arange(size * 2) + 0.5) / (size * 2) * 2 - 1
    x, z = np.meshgrid(g * EYE_R, g * EYE_R)      # Zeile 0 = unten (wie Blender-Bilder)
    shade = z
    x, z = x / iris_size, z / iris_size
    r, a = np.hypot(x, z), np.arctan2(z, x)
    s = lambda d, w=0.0012: np.clip(0.5 - d / w, 0, 1)[..., None]
    hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    col = hexc("#FCF8F1") * (1 - 0.22 * np.clip((shade - 0.045) / 0.06, 0, 1))[..., None]
    ray = 0.5 + 0.5 * np.sin(a * 23 + 2 * np.sin(a * 7))
    iris = hexc(dark) + (hexc(light) - hexc(dark)) * np.clip((r - 0.046) / 0.032 * 0.7 + 0.25 * ray - 0.35 * z / 0.08, 0, 1)[..., None]
    col = col + (hexc("#2C140A") - col) * s(r - 0.0855)
    col = col + (iris - col) * s(r - 0.0795, 0.004)
    col = col + (hexc("#0C0706") - col) * s(r - 0.0535, 0.003)
    col = col + (1 - col) * s(np.hypot(x - 0.030, z - 0.030) - 0.0175, 0.002)
    col = col + (1 - col) * s(np.hypot(x + 0.030, z + 0.034) - 0.0070, 0.002) * 0.8
    return col.reshape(size, 2, size, 2, 3).mean((1, 3))
