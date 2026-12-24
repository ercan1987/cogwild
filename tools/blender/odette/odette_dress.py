"""Schaltuch mit V-Ausschnitt, Knoten und Zipfeln, Seerosen-Broschen, feines Augenglas mit Kettchen, Lidstrich und Wimpern."""
import math

import numpy as np
from mathutils import Matrix, Vector

import kit
import odette_body as body
from cloth import lotus
from odette_body import AIM, EYE, EYE_R, LID, lid_top

TOE, LOOK = -0.126, -0.144                            # Blick: Augen leicht zur Mitte und beide ein Stück nach rechts – der Seitenblick der Vorlage
from sdf import Grid, ell, spline, tube, union

SAGE_D, SAGE_L = "#262F1B", "#626F49"
KNOT = (0.080, -0.212, 1.040)


def silk(p, n):
    t = np.clip(n[:, 2] * 0.50 + 0.42, 0, 1) * (0.92 + 0.08 * np.sin(p[:, 0] * 37 + p[:, 2] * 53))
    return kit.mix(SAGE_D, SAGE_L, t)


def scarf_wrap(h=0.0048):
    """Weiche Stoffbahnen, die locker um den Hals und breit über die Schultern liegen; nur vorn laufen sie im Knoten zusammen
    (V-Ausschnitt). Oberkante wie in der Vorlage: seitlich bei 1.21, darüber bleibt unter dem Kiefer ein Stück Hals frei."""
    g = Grid((-0.36, -0.36, 0.90), (0.36, 0.34, 1.30), h)
    d, m, ak = None, 9, math.atan2(KNOT[0] - 0.011, 0.038 - KNOT[1])
    for i in range(m):
        q = i / (m - 1)
        r, zb = 0.136 + 0.136 * q ** 0.9 + 0.010 * (-1) ** i, 1.186 - 0.099 * q ** 1.25
        pts = []
        for a in np.linspace(0, math.tau, 30):
            pull = max(0.0, (math.cos(a - ak) - 0.3) / 0.7) ** (1.2 + 1.2 * q)   # hinten und seitlich liegt das Tuch am Hals, vorn zieht der Knoten
            x, y = 0.011 + r * math.sin(a), 0.038 - r * (1 - 0.19 * q) * math.cos(a)
            z = zb - 0.035 * x * (1 - q) - 0.020 * q * (1 - abs(math.cos(a))) + 0.006 * math.sin(3 * a + i * 1.7) * (1 - pull)
            k = np.array(KNOT) + np.array((0, 0.012, 0.020 - 0.040 * q))
            pts.append(tuple(np.array((x, y, z)) * (1 - pull) + k * pull))
        e = tube(g, pts, [0.021 + 0.004 * math.sin(2 * a + i * 2.3) for a in np.linspace(0, math.tau, 30)], 70)
        d = e if d is None else union(d, e, 0.008)
    return g.mesh(union(d, ell(g, KNOT, (0.036, 0.030, 0.034)), 0.012))


def cloth_tail(points, normals, widths, wave, seed):
    """Hängender Tuchzipfel, spitz zulaufend, mit Längsfalten."""
    m, k = 9, 15
    c, nr = spline(points, k).astype(float), spline(normals, k).astype(float)
    w = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(widths)), widths)
    v = []
    for i in range(k):
        t = c[min(i + 1, k - 1)] - c[max(i - 1, 0)]
        n = nr[i] - t * (nr[i] @ t) / (t @ t)
        n /= np.linalg.norm(n)
        s = np.cross(t, n)
        s /= np.linalg.norm(s)
        for j in range(m):
            u = j / (m - 1) * 2 - 1
            v.append(c[i] + s * u * w[i] + n * wave * math.sin(u * 4.5 + seed + i * 0.12) * min(1, i / 3) * (w[i] / max(widths)))
    f = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(k - 1) for j in range(m - 1)]
    o = kit.mesh("Zipfel", v, f)
    kit.apply(o, "SOLIDIFY", thickness=0.009, offset=0)
    kit.apply(o, "SUBSURF", levels=1)
    return kit.color(o, silk, 0.25)


def tails():
    k = np.array(KNOT)
    return [cloth_tail([k + (-0.004, -0.010, 0.0), k + (-0.014, -0.012, -0.09), k + (-0.012, -0.012, -0.17), k + (0.002, -0.010, -0.265)], [(0.05, -1, 0.05)] * 4, [0.016, 0.040, 0.034, 0.002], 0.010, 0.4),
            cloth_tail([k + (0.012, -0.004, 0.0), k + (0.036, 0.000, -0.07), k + (0.048, 0.006, -0.13), k + (0.052, 0.012, -0.195)], [(0.35, -1, 0.05)] * 4, [0.014, 0.034, 0.028, 0.002], 0.009, 1.9),
            cloth_tail([(0.0, 0.232, 1.10), (0.0, 0.250, 1.02), (0.0, 0.252, 0.94), (0.0, 0.232, 0.83)], [(0, 1, 0.1)] * 4, [0.170, 0.120, 0.066, 0.003], 0.010, 0.9)]


def brooch(pos, facing, size):
    """Seerosen-Brosche: cremeweiße Blüte auf kleinen Blättern."""
    up = Vector(facing).normalized()
    m = Matrix.Translation(Vector(pos)) @ up.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(size, 4)
    parts = lotus(m @ Matrix.Translation((0, 0, 0.010)), "#D9A57C", "#F0DDB6", slim=0.60, more=1.5)
    for a0, r in ((0.6, 0.105), (2.6, 0.100), (4.4, 0.095)):
        c = Vector((0.095 * math.cos(a0), 0.095 * math.sin(a0), 0.0))
        v = [m @ c] + [m @ (c + Vector((r * i / 3 * math.cos(a0 + 0.25 + j / 20 * (math.tau - 0.5)), r * i / 3 * math.sin(a0 + 0.25 + j / 20 * (math.tau - 0.5)), 0))) for i in range(1, 4) for j in range(21)]
        f = [(0, 1 + j, 2 + j) for j in range(20)] + [(1 + i * 21 + j, 1 + (i + 1) * 21 + j, 2 + (i + 1) * 21 + j, 2 + i * 21 + j) for i in range(2) for j in range(20)]
        o = kit.mesh("Broschenblatt", v, f)
        kit.apply(o, "SOLIDIFY", thickness=0.012 * size, offset=0)
        parts.append(kit.color(o, lambda p, n: kit.speckle(p, "#4E6B3A", 0.06), 0.4))
    return parts


def brass(p, n):
    return kit.mix("#4A2E10", "#A07434", np.clip(n[:, 2] * 0.5 + 0.55, 0, 1))


def eyeglass(s, skin):
    """Hauchfeiner Messingring unter dem Auge, Kettchen am Kiefer entlang bis zum Tuch."""
    def at(a):                                        # flache Ellipse in der Ansicht von vorn, die auf Lid und Wange aufliegt
        x, z = s * (AIM[0] - 0.005) + s * 0.088 * math.cos(a), AIM[1] + 0.004 + 0.077 * math.sin(a)
        h = skin.t.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
        y = min(h[0].y if h[0] else -0.12, EYE[1] - math.sqrt(max(1e-6, EYE_R ** 2 - (x - s * EYE[0]) ** 2 - (z - EYE[2]) ** 2)))
        return Vector((x, y - 0.006, z))
    ring = np.array([tuple(at(a)) for a in np.linspace(math.radians(8), math.radians(-176), 52)])      # untere Fassung, oben verdeckt das Lid
    for _ in range(5):
        ring[1:-1, 1] = ring[1:-1, 1] * 0.5 + (ring[:-2, 1] + ring[2:, 1]) * 0.25
    parts = [kit.color(kit.tube("Augenglas", ring, 0.0019, False, 8), brass, 0.9)]
    a = Vector(ring[3])
    b = Vector((s * 0.150, -0.150, 1.150)) if s > 0 else Vector((s * 0.165, -0.130, 1.150))
    line = [a.lerp(b, t) + Vector((s * 0.022, -0.010, -0.030)) * math.sin(math.pi * t) for t in np.linspace(0, 1, 44)]
    p, _t, fr = kit.frames(line)
    for k in range(2):
        q = [p[i] + (fr[i][0] * math.cos(i * 1.25 + k * math.pi) + fr[i][1] * math.sin(i * 1.25 + k * math.pi)) * 0.0014 for i in range(len(p))]
        parts.append(kit.color(kit.tube("Kette", q, 0.0016, sides=5), brass, 0.9))
    return parts


def lashes(s):
    """Breiter, plastischer Lidstrich über der Augenöffnung, der außen als Schwung weiterläuft, und drei kurze Wimpern."""
    w, _t, _b, tilt = LID

    def edge(u, lift=0.0):
        v = float(lid_top(u)) + lift
        x, z = u * math.cos(tilt) - v * math.sin(tilt), u * math.sin(tilt) + v * math.cos(tilt)
        r = EYE_R + 0.0110
        wx, wz = AIM[0] + x, AIM[1] + z
        return Vector((s * wx, EYE[1] - math.sqrt(max(4e-4, r * r - (wx - EYE[0]) ** 2 - (wz - EYE[2]) ** 2)), wz))
    dark = lambda p, n: kit.flat(p, "#160B12")
    us = np.linspace(-w * 0.97, w * 0.86, 36)
    parts = [kit.color(kit.tube("Lidstrich", [edge(u, 0.0110) for u in us], np.interp(us, [-w, -w * 0.6, 0.1 * w, w], [0.0030, 0.0082, 0.0115, 0.0120]), sides=10), dark, 0.35)]
    p0 = edge(w * 0.86, 0.0110)
    swing = [p0 + Vector((s * 0.075 * q, 0.055 * q * q, 0.004 * q + 0.010 * q * q)) for q in np.linspace(0, 1, 14)]
    parts.append(kit.color(kit.tube("Schwung", swing, [0.0120 * (1 - q * q) ** 0.6 + 0.0006 for q in np.linspace(0, 1, 14)], sides=10), dark, 0.35))
    for p0, ln, dx, dz in ((edge(w * 0.50, 0.017), 0.022, 0.70, 0.95), (edge(w * 0.74, 0.017), 0.028, 0.90, 0.85), (swing[5] + Vector((0, 0, 0.006)), 0.030, 1.00, 0.60)):
        d = Vector((s * dx, -0.45, 0.10)).normalized()
        q = [p0 + d * (ln * k) + Vector((0, 0.010 * k, dz * ln * k ** 1.8)) for k in np.linspace(0, 1, 9)]
        parts.append(kit.color(kit.tube("Wimper", q, [0.0040 * (1 - k) ** 0.8 + 0.0005 for k in np.linspace(0, 1, 9)], sides=7), dark, 0.35))
    return parts


def eye_image(size=512):
    """Odettes Auge: warmes, oben beschattetes Augenweiß; große honigfarbene Iris, oben dunkel, unten hell; große Pupille, kleiner Glanzpunkt."""
    g = (np.arange(size * 2) + 0.5) / (size * 2) * 2 - 1
    x, z = np.meshgrid(g, g)                          # Zeile 0 = unten; 1 = Rand des Augapfels
    r, a = np.hypot(x, z), np.arctan2(z, x)
    hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0

    def ss(lo, hi, v):
        t = np.clip((v - lo) / (hi - lo), 0, 1)
        return (t * t * (3 - 2 * t))[..., None]
    mix = lambda c, h, m: c + ((hexc(h) if isinstance(h, str) else h) - c) * m
    full = lambda h: np.broadcast_to(hexc(h), x.shape + (3,)).copy()
    col = mix(full("#B9AC9C"), "#6E5A50", ss(0.02, 0.40, z) * 0.80)
    col = mix(col, "#96806E", ss(0.50, 0.85, np.abs(x)) * 0.6)
    iris = mix(mix(full("#8A6838"), "#B48E4E", ss(0.10, -0.36, z)), "#38220F", ss(-0.06, 0.26, z) * 0.95)
    iris = iris * (0.96 + 0.05 * np.sin(a * 31 + 3 * np.sin(a * 5)))[..., None]
    iris = mix(iris, "#3A1E0C", ss(0.450, 0.515, r) * 0.85)
    col = mix(col, iris, 1 - ss(0.498, 0.528, r))
    col = mix(col, "#0B0605", 1 - ss(0.215, 0.250, np.hypot(x, z - 0.01)))
    col = mix(col, "#FFF6EC", 1 - ss(0.046, 0.068, np.hypot(x - 0.145, z - 0.135)))
    return np.clip(col, 0, 1).reshape(size, 2, size, 2, 3).mean((1, 3))
