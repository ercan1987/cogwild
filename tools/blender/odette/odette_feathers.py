"""Echte Federn: jede Feder ist ein gewölbtes Blatt mit Kiel. uv = (quer 0..1, längs in Metern), Farbe je Punkt, Alpha = Zufall je Feder."""
import math

import bpy
import numpy as np
from mathutils import Vector

from kit import lin

PLUM, PLUM_D, PLUM_L = lin("#40234E"), lin("#28142F"), lin("#5D3670")
TEAL, TEAL_D, TEAL_L = lin("#1A6478"), lin("#123C4E"), lin("#2C8C98")
CORAL, CORAL_L = lin("#E4574F"), lin("#FF8D78")


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def ramp(stops):
    """Farbverlauf entlang der Feder: [(t, Farbe), ...]"""
    ts, cs = [s[0] for s in stops], np.array([s[1] for s in stops])
    return lambda t: np.stack([np.interp(t, ts, cs[:, i]) for i in range(3)], -1)


FLIGHT = ramp([(0, TEAL_D), (0.35, TEAL), (0.62, TEAL_L), (0.74, PLUM_L), (0.82, CORAL), (1, CORAL_L)])
PRIMARY = ramp([(0, PLUM_D), (0.30, PLUM), (0.48, TEAL), (0.62, PLUM_L), (0.72, CORAL), (1, CORAL_L)])
COVERT = ramp([(0, TEAL_D), (0.5, TEAL), (1, TEAL_L)])
SMALL = ramp([(0, PLUM_D), (0.5, PLUM), (1, PLUM_L)])
MIXED = ramp([(0, PLUM_D), (0.45, PLUM), (0.8, TEAL), (1, TEAL_L)])
CREST = ramp([(0, PLUM_D), (0.25, PLUM), (0.42, PLUM_L), (0.58, CORAL), (1, CORAL_L)])
TAIL = ramp([(0, PLUM_D), (0.18, PLUM), (0.34, TEAL), (0.48, PLUM_L), (0.60, CORAL), (1, CORAL_L)])


class Plumage:
    def __init__(self, seed=3):
        self.v, self.f, self.uv, self.c, self.r = [], [], [], [], np.random.default_rng(seed)

    def add(self, base, d, n, length, width, col, curl=0.0, side=0.0, cup=0.22, seg=8, across=4, thick=0.0, point=0.45, bend=(0, 0, 0)):
        """Feder ab base in Richtung d; n = Außenseite; curl biegt nach außen, side seitlich, thick > 0 = Körper statt Blatt."""
        d, n = unit(d), np.asarray(n, float)
        n = unit(n - d * (n @ d))
        s = np.cross(d, n)
        t = np.sin(np.linspace(0, 1, seg + 1) * math.pi / 2)
        t[-1] = 0.997
        w = np.where(t < 1 - point, 0.42 + 0.58 * np.sin(np.minimum(t / (1 - point), 1) * math.pi / 2), np.sqrt(np.clip(1 - ((t - 1 + point) / point) ** 2, 0, 1))) * width
        u = np.linspace(-1, 1, across + 1)
        shade, rnd = 1 + (self.r.random() - 0.5) * 0.22, self.r.random()
        mid = np.asarray(base, float) + d * (length * t)[:, None] + n * (curl * length * t * t)[:, None] + s * (side * length * t * t)[:, None] + np.outer(length * t * t, bend)
        for face in ((1, -1) if thick else (1,)):
            o = len(self.v) and sum(len(a) for a in self.v)
            lift = (-cup * w[:, None] * u[None] ** 2 + face * thick * (1 - u[None] ** 2) * np.sqrt(np.clip(w / width, 0, 1))[:, None])
            p = mid[:, None] + s * (w[:, None] * u[None])[..., None] + n * lift[..., None]
            self.v.append(p.reshape(-1, 3))
            self.uv.append(np.stack([np.tile(u * 0.5 + 0.5, seg + 1), np.repeat(t * length, across + 1)], 1))
            c = np.repeat(col(t) * shade, across + 1, 0)
            self.c.append(np.hstack([np.clip(c, 0, 1), np.full((len(c), 1), rnd)]))
            i, j = np.meshgrid(np.arange(seg), np.arange(across), indexing="ij")
            a = (o + i * (across + 1) + j).ravel()
            q = np.stack([a, a + across + 1, a + across + 2, a + 1], 1)
            self.f.append(q if face > 0 else q[:, ::-1])

    def build(self, name, mat):
        v, f, uv, c = np.vstack(self.v), np.vstack(self.f), np.vstack(self.uv), np.vstack(self.c)
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(), [], f.tolist())
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        me.polygons.foreach_set("use_smooth", [True] * len(f))
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[f.ravel()].ravel())
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", c.ravel())
        me.color_attributes.active_color = at
        me.materials.append(mat)
        return o


def wing(pl, s, joints, out, up, ang, size=1.0, fan=1.0):
    """Flügel aus Schulter, Ellbogen, Handgelenk, Spitze. out/up spannen die Flügelfläche auf, ang = Richtung der innersten und
    äußersten Schwungfeder (Grad, 0 = nach außen, 90 = nach oben). s = -1 rechte, +1 linke Seite. Gibt den Arm als Linie zurück."""
    m = np.array((s, 1, 1), float)
    j = np.array(joints, float) * m
    e1 = unit(np.array(out, float) * m)
    e2 = np.array(up, float) * m
    e2 = unit(e2 - e1 * (e2 @ e1))
    n = np.cross(e1, e2) * s          # zeigt nach hinten: Oberseite des Flügels
    n = n if n[1] > 0 else -n
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(j, axis=0), axis=1))])
    from sdf import spline
    sp = spline(j, 60).astype(float)
    at = lambda q: np.array([np.interp(q, np.linspace(0, 1, 60), sp[:, i]) for i in range(3)])
    rad = lambda q: np.interp(q, [0, 0.35, 0.7, 1], [0.082, 0.062, 0.044, 0.020]) * (0.75 + 0.25 * size)

    def direction(q, jitter=0.0):
        a = math.radians(ang[0] + (ang[1] - ang[0]) * (q ** 1.7) + jitter)
        return e1 * math.cos(a) + e2 * math.sin(a)
    # Schwungfedern: Armschwingen und Handschwingen, dachziegelartig gekippt
    for i in range(20):
        q = 0.16 + 0.84 * i / 19
        d = direction(q)
        prim = q > 0.62
        length = size * (np.interp(q, [0.16, 0.4, 0.62, 0.85, 1.0], [0.27, 0.36, 0.44, 0.54, 0.50]))
        side = unit(np.cross(d, n))
        pl.add(at(q) - n * 0.004 * (i % 2), d - n * 0.02, n + side * s * 0.16, length, size * (0.052 if prim else 0.056) * fan, PRIMARY if prim else FLIGHT,
               curl=-0.05, side=-0.05 * s, seg=12, thick=0.0045, cup=0.16, point=0.5 if prim else 0.4)
    for face in (1, -1):
        nn = n * face
        for row, (cnt, frac, w, lift, col) in enumerate(((19, 0.60, 0.050, 0.014, COVERT), (18, 0.42, 0.046, 0.026, COVERT), (17, 0.28, 0.040, 0.038, MIXED))):
            for i in range(cnt):
                q = 0.05 + 0.93 * (i + 0.5 * (row % 2)) / (cnt - 0.5)
                d = direction(q, pl.r.normal() * 3)
                length = size * frac * np.interp(q, [0, 0.5, 1], [0.30, 0.42, 0.46])
                pl.add(at(q) + nn * lift * size, d + nn * 0.05, nn + np.cross(d, nn) * s * face * 0.20, length, size * w, col, curl=-0.10, seg=7)
        for ring, phi in enumerate((-32, 2, 36, 68, 98)):  # kleine Deckfedern rund um den Arm bis zur Vorderkante
            cnt = 24
            for i in range(cnt):
                q = 0.95 * (i + 0.5 * (ring % 2)) / (cnt - 0.5)
                t = unit(at(min(1, q + 0.03)) - at(max(0, q - 0.03)))
                d = direction(q)
                trail = np.cross(t, n)
                trail = unit(trail if trail @ d > 0 else -trail)
                a = math.radians(phi)
                nb = unit(nn * math.cos(a) - trail * math.sin(a))
                go = unit(trail * math.cos(a) + nn * math.sin(a) + t * 0.75 + (pl.r.random(3) - 0.5) * 0.18)
                pl.add(at(q) + nb * rad(q) * 0.97, go + nb * 0.14, nb, size * np.interp(q, [0, 0.5, 1], [0.150, 0.120, 0.070]), size * np.interp(q, [0, 1], [0.048, 0.022]),
                       SMALL if q < 0.55 or ring > 2 else MIXED, curl=-0.20, seg=5)
    return sp, [rad(q) for q in np.linspace(0, 1, 60)]


def crest(pl):
    """Haube: breite, weiche Federn vom Scheitel, in einer Ebene nach hinten und zu ihrer rechten Seite gefächert."""
    back, up = unit((-0.62, 0.78, 0)), np.array((0, 0, 1.0))
    flat = np.cross(back, up)                       # Blickseite des Fächers (nach vorn rechts gedreht)
    flat = flat if flat[1] < 0 else -flat
    spec = [(74, 0.28), (84, 0.36), (93, 0.43), (102, 0.49), (111, 0.53), (120, 0.56), (129, 0.57), (138, 0.56), (147, 0.54), (157, 0.51), (167, 0.47), (178, 0.42), (190, 0.36), (203, 0.30)]
    for k, (a, ln) in enumerate(spec):
        q, tilt = k / (len(spec) - 1), 0.13 * (-1) ** k
        a = math.radians(a)
        d = -back * math.cos(a) + up * math.sin(a)
        n = back * math.sin(a) + up * math.cos(a)                       # in der Fächerebene, zeigt nach hinten/unten
        base = np.array((-0.010 - 0.045 * q, -0.105 + 0.275 * q, 1.772 - 0.135 * q ** 2.2)) - d * 0.065
        pl.add(base + flat * tilt * 0.12, d + flat * tilt, flat * 0.80 - n * 0.60, ln + 0.05, 0.066 - 0.012 * abs(q - 0.5), CREST, bend=n * 0.30, seg=16, across=6, thick=0.010, cup=0.30, point=0.58)
    for k in range(34):                                                  # kurze Federn am Ansatz
        q = (k // 2) / 16
        sx = (-1) ** k
        d = unit(back * (0.55 + 0.5 * q) + up * (0.75 - 1.1 * q) + np.array((sx * 0.35, 0, 0)))
        pl.add((sx * 0.032 - 0.03 * q, -0.115 + 0.29 * q, 1.768 - 0.150 * q ** 2.2), d, (sx * 0.6, -0.3, 0.8 - 0.4 * q), 0.15, 0.036, SMALL, curl=-0.15, seg=6)


def tail(pl):
    for i in range(9):
        x = (i - 4) / 4
        a = x * 0.52
        d = unit((math.sin(a), math.cos(a), -0.46 + 0.05 * abs(x)))
        n = unit((x * -0.20, 0.42, 0.9))
        pl.add((x * 0.045, 0.33, 0.445 - 0.010 * abs(x)), d, n, 1.02 - 0.26 * abs(x) ** 1.3, 0.066, TAIL, curl=0.11, side=0.10 * x, seg=16, thick=0.006, cup=0.14, point=0.6)
    for row, (cnt, ln, w, y, z, col) in enumerate(((9, 0.42, 0.055, 0.31, 0.470, MIXED), (8, 0.29, 0.050, 0.27, 0.505, MIXED), (7, 0.20, 0.046, 0.22, 0.548, SMALL))):
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) / ((cnt - 1) / 2)
            d = unit((math.sin(x * 0.7) * 0.9, 0.9, -0.50 - 0.12 * abs(x)))
            pl.add((x * 0.095, y - 0.05 * x * x, z - 0.045 * x * x), d, (x * 0.6, 0.45, 0.85), ln, w, col, curl=-0.06, seg=8)


def coat(pl, skin):
    """Schuppige Rückenfedern auf dem Rumpf, von unten nach oben überlappend."""
    axis = lambda z: np.array((0, np.interp(z, [0.42, 0.52, 0.65, 0.9, 1.1], [0.16, 0.12, 0.0, 0.0, 0.03]), z))
    z, row, centers = 0.40, 0, []
    while z < 1.12:
        half = np.interp(z, [0.40, 0.60, 0.80, 1.0, 1.1], [1.30, 1.62, 1.74, 1.80, 1.8])
        cnt = int(half * 2 * 0.24 / 0.046)
        for i in range(cnt + 1):
            a = (i + 0.5 * (row % 2)) / cnt * 2 * half - half
            if abs(a) > half:
                continue
            d = Vector((math.sin(a), math.cos(a), 0))
            hit = skin.t.ray_cast(Vector(axis(z)) + d * 0.7, -d)
            if hit[0] is None:
                continue
            n = np.array(hit[1])
            dn = unit(np.array((0, 0.22, -1.0)) + (pl.r.random(3) - 0.5) * 0.16)
            dn = unit(dn - n * (dn @ n))
            col = COVERT if abs(a) > 1.25 and z < 0.75 else (MIXED if z < 0.60 else SMALL)
            pl.add(np.array(hit[0]) + n * 0.004, dn + n * 0.13, n, 0.125, 0.042, col, curl=-0.10, seg=6)
            centers += [np.array(hit[0]) + dn * t for t in (0.0, 0.03, 0.06, 0.09)]
        z += 0.040
        row += 1
    return np.array(centers)
