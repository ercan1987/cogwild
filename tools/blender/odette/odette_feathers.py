"""Echte Federn: jede Feder ist ein gewölbtes Blatt mit Kiel. uv = (quer 0..1, längs in Metern), Farbe je Punkt, Alpha = Zufall je Feder."""
import math

import bpy
import numpy as np
from mathutils import Vector
from scipy.spatial import cKDTree

import odette_body as body
from kit import lin

PLUM, PLUM_D, PLUM_L = lin("#3D2540"), lin("#241729"), lin("#573450")
TEAL, TEAL_D, TEAL_L = lin("#23474F"), lin("#172A33"), lin("#3A666C")
CORAL, CORAL_L, ROSE = lin("#B9544C"), lin("#D9877A"), lin("#7A3F54")


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def ramp(stops):
    """Farbverlauf entlang der Feder: [(t, Farbe), ...]"""
    ts, cs = [s[0] for s in stops], np.array([s[1] for s in stops])
    return lambda t: np.stack([np.interp(t, ts, cs[:, i]) for i in range(3)], -1)


FLIGHT = ramp([(0, TEAL_D), (0.30, TEAL), (0.66, TEAL_L), (0.76, ROSE), (0.84, CORAL), (1, CORAL_L)])
PRIMARY = ramp([(0, PLUM_D), (0.35, lin("#33242F")), (0.60, TEAL_D), (0.74, ROSE), (0.84, CORAL), (1, CORAL_L)])
COVERT = ramp([(0, TEAL_D), (0.55, TEAL), (1, TEAL_L)])
SMALL = ramp([(0, PLUM_D), (0.55, PLUM), (1, PLUM_L)])
MIXED = ramp([(0, PLUM_D), (0.40, PLUM), (0.75, TEAL), (1, TEAL_L)])
SLEEVE = ramp([(0, TEAL_D), (0.45, TEAL), (0.74, TEAL_L), (0.82, ROSE), (0.90, CORAL), (1, CORAL_L)])
CREST = ramp([(0, PLUM_D), (0.22, PLUM_D), (0.38, PLUM), (0.50, ROSE), (0.64, CORAL), (1, CORAL_L)])
TUFT = ramp([(0, PLUM_D), (0.6, PLUM), (1, PLUM_L)])
TAIL = ramp([(0, PLUM_D), (0.22, PLUM), (0.38, ROSE), (0.52, CORAL), (1, CORAL_L)])
TAIL_TEAL = ramp([(0, TEAL_D), (0.5, TEAL_D), (0.9, TEAL), (1, PLUM)])
DOWN, BACK = np.array((0, 0, -1.0)), np.array((0, 1.0, 0))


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

    def plume(self, base, d, toward, length, width, turn, col, power=1.0, blade="plane", thick=0.30, seg=22, sides=10, peak=0.55):
        """Weiche Schmuckfeder: startet in Richtung d und biegt sich um turn Grad nach toward. blade "plane": Blatt liegt in der
        Biegeebene (Haube), "across": quer dazu (Schwanz)."""
        d = unit(d)
        b = unit(np.asarray(toward, float) - d * (np.asarray(toward, float) @ d))
        ax = np.cross(d, b)
        t = np.linspace(0, 1, seg + 1)
        th = math.radians(turn) * t ** power
        tan = d * np.cos(th)[:, None] + b * np.sin(th)[:, None]
        inp = -d * np.sin(th)[:, None] + b * np.cos(th)[:, None]
        mid = np.asarray(base, float) + np.vstack([[0, 0, 0], np.cumsum((tan[1:] + tan[:-1]) / 2, 0)]) * length / seg
        up = np.clip(t / peak, 0, 1)
        w = np.where(t < peak, 0.40 + 0.60 * np.sin(up * math.pi / 2), np.clip(1 - (t - peak) / (1 - peak), 0, 1) ** 0.62) * width
        w[-1] = width * 0.03
        phi = {"plane": 0.0, "across": 90.0}.get(blade, blade)
        co, si, axs = math.cos(math.radians(phi)), math.sin(math.radians(phi)), np.tile(ax, (seg + 1, 1))
        wide, flat = inp * co + axs * si, axs * co - inp * si
        mid[:, 2] = np.where(mid[:, 2] < 0.07, 0.07 - 0.045 * np.tanh((0.07 - mid[:, 2]) / 0.045), mid[:, 2]) if blade != "plane" else mid[:, 2]      # Schleppe liegt auf
        o, shade, rnd = sum(len(q) for q in self.v), 1 + (self.r.random() - 0.5) * 0.18, self.r.random()
        a = np.arange(sides) / sides * math.tau
        p = mid[:, None] + wide[:, None] * (w[:, None] * np.cos(a))[..., None] + flat[:, None] * (w[:, None] * thick * np.sin(a))[..., None]
        streak = 1 + 0.16 * np.sin(np.arange(sides) * 2.4 + rnd * 9)[None, :, None] * np.sin(t * 5 + 1)[:, None, None]
        c = np.clip(np.repeat(col(np.clip(t[:, None] + 0.05 * np.cos(a * 3 + rnd * 6), 0, 1).ravel()).reshape(seg + 1, sides, 3), 1, 0) * shade * streak, 0, 1)
        self.v.append(p.reshape(-1, 3))
        self.uv.append(np.stack([np.tile(np.cos(a) * 0.46 + 0.5, seg + 1), np.repeat(t * length, sides)], 1))
        self.c.append(np.hstack([c.reshape(-1, 3), np.full(((seg + 1) * sides, 1), rnd)]))
        i, j = np.meshgrid(np.arange(seg), np.arange(sides), indexing="ij")
        q = np.stack([o + i * sides + j, o + i * sides + (j + 1) % sides, o + (i + 1) * sides + (j + 1) % sides, o + (i + 1) * sides + j], -1).reshape(-1, 4)
        self.f.append(q if (np.cross(wide[0], flat[0]) @ tan[0]) > 0 else q[:, ::-1])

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


def wing(pl, s, joints, out, up, ang, size=1.0, fan=1.0, bright=1.45):
    """Flügel aus Schulter, Ellbogen, Handgelenk, Spitze. out/up spannen die Flügelfläche auf, ang = Richtung der innersten und
    äußersten Schwungfeder (Grad, 0 = nach außen, 90 = nach oben). s = -1 rechte, +1 linke Seite. Gibt den Arm als Linie zurück."""
    lit = lambda f: (lambda t: np.clip(f(t) * bright, 0, 1))      # Unterseite liegt oft im Schatten
    flight, primary, covert = lit(FLIGHT), lit(PRIMARY), lit(COVERT)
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
        pl.add(at(q) - n * 0.004 * (i % 2), d - n * 0.02, n + side * s * 0.16, length, size * (0.043 if prim else 0.047) * fan, primary if q > 0.86 else flight,
               curl=-0.05, side=-0.05 * s, seg=12, thick=0.0045, cup=0.16, point=0.5 if prim else 0.4)
    for face in (1, -1):
        nn = n * face
        for row, (cnt, frac, w, lift, col) in enumerate(((19, 0.60, 0.050, 0.014, covert), (18, 0.42, 0.046, 0.026, covert), (17, 0.28, 0.040, 0.038, MIXED))):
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
    """Haube: neun lange, geschwungene Schmuckfedern, die nach hinten rechts überfallen, dazu dunkle Büschel am Ansatz."""
    back, up = unit((-0.72, 0.69, 0)), np.array((0, 0, 1.0))
    flat = np.cross(back, up)
    line = np.array([(-0.012 - 0.050 * q, -0.115 + 0.300 * q, 2.0) for q in np.linspace(0, 1, 15)])
    for _ in range(80):                                           # der Ansatz folgt dem Scheitel: von oben auf die Kopfform fallen lassen
        line[:, 2] -= 0.7 * body.head(body.Points(line))
    crown = lambda q: np.array((-0.012 - 0.050 * q, -0.115 + 0.300 * q, np.interp(q, np.linspace(0, 1, 15), line[:, 2]) - 0.012 - 0.022 * q))
    for k, (a, ln, turn) in enumerate(((66, 0.30, 80), (82, 0.37, 84), (97, 0.43, 80), (112, 0.47, 74), (127, 0.47, 70), (143, 0.45, 64), (160, 0.42, 58), (178, 0.36, 52), (197, 0.30, 44))):
        q, a = k / 8, math.radians(a)
        d = -back * math.cos(a) + up * math.sin(a)
        tow = back * math.sin(a) + up * math.cos(a)
        off = flat * 0.030 * (-1) ** k
        pl.plume(crown(q) + off - d * 0.035, d + flat * 0.10 * (-1) ** k, tow, ln + 0.035, 0.040, turn + 8, CREST, power=1.25)
    for k in range(15):
        q = k / 14
        a = math.radians(74 + 120 * q)
        d = -back * math.cos(a) + up * math.sin(a)
        off = flat * (0.050 * math.sin(k * 2.1))
        pl.plume(crown(q) + off - d * 0.03, d + flat * 0.25 * math.sin(k * 2.1), back * math.sin(a) + up * math.cos(a), 0.17 + 0.05 * math.sin(k * 1.7), 0.026, 42, TUFT, seg=10, sides=8)


def tail(pl):
    """Schleppe: lange korallenrote Schmuckfedern mit aufgerollten Spitzen über kürzeren, dunkelpetrolfarbenen Federn."""
    for tier, (cnt, pitch, ln, spread, w, turn) in enumerate(((8, -0.38, 0.88, 0.66, 0.058, 60), (9, -0.62, 1.00, 0.86, 0.064, 56), (8, -0.86, 0.86, 1.00, 0.060, 46))):
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) / ((cnt - 1) / 2)
            a = x * spread - 0.42
            d = unit((math.sin(a), math.cos(a), pitch + 0.05 * math.sin(i * 2.3)))
            pl.plume((x * 0.055 - 0.01, 0.24, 0.475 - 0.035 * tier), d, (0.25 * math.sin(i * 1.9), 0, 1), ln * 1.10 * (1 - 0.20 * abs(x) ** 1.5) * (0.92 + 0.12 * math.sin(i * 3.1 + tier)), w, turn + 22 * math.sin(i * 1.7 + tier),
                     TAIL, power=3.0, blade=42.0 if i % 2 else -48.0, thick=0.26, seg=26, peak=0.55)
    for i in range(11):
        x = (i - 5) / 5
        a = x * 0.95 - 0.36
        d = unit((math.sin(a), math.cos(a), -0.95 + 0.14 * (i % 2)))
        pl.plume((x * 0.075 - 0.01, 0.22, 0.425), d, (0, 0, 1), 0.64 - 0.10 * abs(x), 0.064, 34, TAIL_TEAL, power=1.8, blade=40.0 if i % 2 else -40.0, thick=0.22, seg=14, peak=0.60)
    for row, (cnt, ln, w, y, z, col) in enumerate(((9, 0.30, 0.050, 0.27, 0.470, COVERT), (8, 0.23, 0.046, 0.22, 0.515, MIXED), (7, 0.17, 0.042, 0.17, 0.560, SMALL))):
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) / ((cnt - 1) / 2)
            d = unit((math.sin(x * 0.7 - 0.12) * 0.9, 0.9, -0.55 - 0.12 * abs(x)))
            pl.add((x * 0.100, y - 0.05 * x * x, z - 0.045 * x * x), d, (x * 0.6, 0.45, 0.85), ln, w, col, curl=-0.06, seg=8)


def arm_line(joints, s, n=60):
    from sdf import spline
    sp = spline(np.array(joints, float) * np.array((s, 1, 1)), n).astype(float)
    return sp, (lambda q: np.array([np.interp(q, np.linspace(0, 1, n), sp[:, i]) for i in range(3)]))


def sleeve(pl, s, joints):
    """Flügel als Arm in die Hüfte gestemmt: buschiger Ärmel aus Schuppenfedern, vom Unterarm hängen lange, schmale Federn."""
    sp, at = arm_line(joints, s)
    rad = lambda q: float(np.interp(q, [0, 0.25, 0.50, 0.75, 0.92, 1], [0.072, 0.080, 0.080, 0.072, 0.060, 0.040]))
    out = np.array((s, 0, 0.0))
    for layer, (cnt, ln, w, drop) in enumerate(((14, 0.255, 0.019, 0.2), (15, 0.205, 0.022, 0.5), (15, 0.16, 0.024, 0.8))):        # hängende Federn, längste zuunterst
        for i in range(cnt):
            q = 0.36 + 0.60 * (i + 0.5 * (layer % 2)) / (cnt - 0.5)
            k = (q - 0.36) / 0.60
            d = unit(DOWN + out * (0.34 - 0.42 * k) + BACK * (0.22 - 0.22 * k) + (pl.r.random(3) - 0.5) * 0.20)
            side = unit(out * (1 - k) + BACK * (0.5 - layer * 0.5) + np.array((0, -0.4 * k, 0)))
            pl.add(at(q) + DOWN * rad(q) * 0.45 + side * rad(q) * (0.25 + 0.25 * layer), d, side + BACK * (0.2 - 0.4 * layer), ln * (0.80 + 0.35 * math.sin(math.pi * min(1, k + 0.15))), w,
                   SLEEVE if (i + layer) % 3 != 1 else COVERT, curl=-0.16, seg=10, thick=0.003, cup=0.20, point=0.62)
    rows, around = 19, 13
    for i in range(rows):
        q = 0.99 * i / (rows - 1)
        t = unit(at(min(1, q + 0.02)) - at(max(0, q - 0.02)))
        e1 = unit(np.cross(t, (0, 1, 0.2)))
        e2 = np.cross(t, e1)
        k = np.clip((q - 0.35) / 0.25, 0, 1)
        flow = unit(t * (1 - 0.70 * k) + DOWN * (0.25 + 0.85 * k) + out * 0.45 * k * (1 - q))
        for j in range(around):
            a = (j + 0.5 * (i % 2)) / around * math.tau
            nb = e1 * math.cos(a) + e2 * math.sin(a)
            go = flow - nb * (flow @ nb)
            if np.linalg.norm(go) < 0.35:
                go = unit(go + t * 0.4)
            mix = q + (pl.r.random() - 0.5) * 0.18
            pl.add(at(q) + nb * rad(q) * 0.96, unit(go) + nb * 0.16 + (pl.r.random(3) - 0.5) * 0.14, nb, (0.135 + 0.03 * k) * (1 - 0.45 * max(0, q - 0.8) / 0.2), 0.031, SMALL if mix < 0.13 else (MIXED if mix < 0.26 else COVERT), curl=-0.20, seg=6)
    return sp, [rad(q) * 0.96 for q in np.linspace(0, 1, 60)]


def below(cloth):
    """Prüfung für Federansätze an der Schulter: frei ist, wo kein Tuch liegt oder das Tuch darüber – sonst stäche die Feder durch den Stoff."""
    tree = cKDTree(cloth[:, :2])

    def free(p):
        near = tree.query_ball_point(p[:2], 0.03)
        return not len(near) or cloth[near, 2].min() > p[2] + 0.012
    return free


def cape(pl, s, skin, cloth):
    """Angelegter Flügel: liegt wie ein Umhang am Körper und läuft nach hinten in die Schleppe aus."""
    free = below(cloth)
    def shell(a, z):
        c = np.array((0, np.interp(z, [0.45, 0.6, 0.9, 1.1], [0.10, 0.05, 0.02, 0.03]), z))
        r = np.interp(z, [0.35, 0.60, 0.85, 1.00, 1.12], [0.250, 0.285, 0.300, 0.270, 0.185])
        return c + np.array((s * math.sin(a) * r, -math.cos(a) * r * 0.92, 0)), unit((s * math.sin(a), -math.cos(a), 0.15))
    flow = lambda k: unit(np.array((s * 0.02, 0.55 + 0.75 * k, -1.0 + 0.25 * k)))
    for layer, (cnt, z0, z1, ln, w, col) in enumerate(((17, 0.62, 0.84, 0.66, 0.034, FLIGHT), (16, 0.69, 0.92, 0.46, 0.037, COVERT), (15, 0.78, 0.98, 0.33, 0.040, COVERT))):
        for i in range(cnt):
            k = i / (cnt - 1)
            p, n = shell(math.radians(62 + 82 * k), z0 + (z1 - z0) * k)
            pl.add(p + n * (0.010 + 0.012 * layer), flow(k) - n * 0.10, n, ln * (0.50 + 0.95 * k) * (1 + 0.10 * math.sin(i * 2.7)), w, col, curl=-0.05, seg=12, thick=0.004, cup=0.2, point=0.55)
    z, row = 0.74, 0
    while z < 1.13:
        for i in range(12):
            a = math.radians(52 + 112 * (i + 0.5 * (row % 2)) / 11.5)
            p, n = shell(a, z + 0.10 * (i / 11.5))
            if p[2] > 1.14 or not free(p + n * 0.045):
                continue
            m = p[2] + (pl.r.random() - 0.5) * 0.07
            pl.add(p + n * 0.045, flow(i / 11.5) + n * 0.10 + (pl.r.random(3) - 0.5) * 0.10, n, 0.150, 0.036, COVERT if m < 0.98 else (MIXED if m < 1.04 else SMALL), curl=-0.12, seg=6)
        z += 0.042
        row += 1
    return arm_line([(0.16, 0.03, 1.06), (0.21, 0.05, 0.95), (0.23, 0.08, 0.80), (0.20, 0.13, 0.66)], s)[0], [0.075] * 60


def coat(pl, skin):
    """Schuppige Rückenfedern auf dem Rumpf, von unten nach oben überlappend."""
    axis = lambda z: np.array((0, np.interp(z, [0.42, 0.52, 0.65, 0.9, 1.1], [0.14, 0.10, 0.0, 0.0, 0.03]), z))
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
