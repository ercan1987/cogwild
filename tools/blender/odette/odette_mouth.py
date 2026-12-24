"""Odettes Mundhöhle mit Zunge (Netz Odette_Mund), die man sieht, wenn der Schnabel aufgeht (odette_jaw.py). Sie hängt am Spalt der
Lächellinie, liegt geschlossen ganz unter der Haut und geht beim Öffnen mit dem Unterkiefer mit."""
import math

import numpy as np
from mathutils import Vector

import kit
import odette_jaw as jaw

ROWS, COVER = 7, 0.003                                # Reihen je Schale, Mindesttiefe unter der Haut


def smooth(n):
    for _ in range(16):
        n[1:-1] = n[1:-1] * 0.5 + (n[:-2] + n[2:]) * 0.25
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def cavity(lips, skin):
    """Mundhöhle und Zunge als Netz Odette_Mund. Zwei Schalen (Gaumen, Mundboden) laufen von den Lippen nach innen und treffen sich
    kurz vor dem Kiefergelenk; skin (details.Skin des Körpers) hält sie unter der Haut. Liefert das Objekt und je Punkt das Gewicht des Unterkiefers."""
    p, n, a, b = lips.p, len(lips.p), lips.p[0], lips.p[-1]
    s = np.clip((p[:, 0] - a[0]) / (b[0] - a[0]), 0, 1)
    back = a + (b - a) * s[:, None] + np.outer(np.sin(math.pi * s) ** 0.5, jaw.HINGE * 0.92)       # hintere Naht: in der Mitte fast am Gelenk, dort bewegt sich nichts
    lipw = jaw.reach(p, lips)
    def shell(side, t):                               # side 0 = Gaumen, 1 = Mundboden
        inward = -smooth((lips.n_up, lips.n_low)[side].copy()) * np.minimum(0.5 * np.linalg.norm(back - p, axis=1), 0.02)[:, None]
        q = (1 - t) ** 2 * p + 2 * t * (1 - t) * (p + inward) + t * t * back
        return q + np.outer(np.sin(math.pi * s) * math.sin(math.pi * t) * (0.015, -0.020)[side], (0, 0, 1))
    def at(side, i, k):
        return 0 if i == 0 else 1 if i == n - 1 else 2 + (n - 2) * (0 if k == ROWS else 1 + side * ROWS + k) + i - 1
    v, w = np.zeros((2 + (n - 2) * (1 + 2 * ROWS), 3)), np.zeros(2 + (n - 2) * (1 + 2 * ROWS))
    col = np.tile(kit.lin("#3A1D10"), (len(v), 1))    # an den Lippen dunkel wie der gemalte Strich, nach innen Rot bis fast Schwarz
    deep = [(kit.lin("#8E3E44"), kit.lin("#3A1418")), (kit.lin("#74303A"), kit.lin("#2C0E12"))]
    faces = []
    for side in (0, 1):
        for k in range(ROWS + 1):
            t, q = k / ROWS, shell(side, k / ROWS)
            for i in range(n):
                j = at(side, i, k)
                v[j], w[j] = q[i], side * lipw[i] * (1 - t ** 3) * (k < ROWS) * (0 < i < n - 1)      # der Mundboden geht fast starr mit dem Kiefer
                if k:
                    col[j] = deep[side][0] * (1 - t) + deep[side][1] * t
        quads = [[at(side, i, k), at(side, i + 1, k), at(side, i + 1, k + 1), at(side, i, k + 1)] for i in range(n - 1) for k in range(ROWS)]
        quads = [list(dict.fromkeys(q)) for q in quads]
        faces += [q if side else q[::-1] for q in quads if len(q) > 2]
    m = int(np.argmin(np.abs(p[:, 0])))               # Zunge: dickes Ei auf dem Mundboden hinter der Hakenspitze (Papageienzunge); füllt die Rinne, damit man von der Seite nicht durch den Schnabel sieht
    long = np.linalg.norm(back[m] - p[m])
    e, d = (back[m] - p[m]) / long, (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, e)
    lat, lon = np.meshgrid(np.linspace(0, math.pi, 9)[1:-1], np.linspace(0, 2 * math.pi, 12, endpoint=False), indexing="ij")
    ball = np.concatenate([[[0, -1.0, 0]], np.stack([np.sin(lat) * np.cos(lon), -np.cos(lat), np.sin(lat) * np.sin(lon)], -1).reshape(-1, 3), [[0, 1.0, 0]]])
    wide = 0.031 * (1 - 0.35 * np.clip(-ball[:, 1:2], 0, 1) ** 2)                    # vorn schmaler
    tongue = shell(1, 0.54)[m] + d * 0.010 + u * 0.016 + ball[:, :1] * d * wide + ball[:, 1:2] * e * long * 0.31 + ball[:, 2:] * u * 0.022
    o0, top = len(v), len(v) + len(ball) - 1
    ring = lambda r: [o0 + 1 + r * 12 + k for k in range(12)]
    faces += [[o0, ring(0)[(k + 1) % 12], ring(0)[k]] for k in range(12)] + [[top, ring(6)[k], ring(6)[(k + 1) % 12]] for k in range(12)]
    faces += [[ring(r)[k], ring(r)[(k + 1) % 12], ring(r + 1)[(k + 1) % 12], ring(r + 1)[k]] for r in range(6) for k in range(12)]
    f = np.clip((tongue - p[m]) @ e / long, 0, 1)
    v, w = np.vstack([v, tongue]), np.concatenate([w, lipw[m] * (1 - f ** 3)])
    col = np.vstack([col, kit.lin("#A85560") * (0.5 - ball[:, 2:] * 0.5) + kit.lin("#D0707A") * (0.5 + ball[:, 2:] * 0.5)])
    lip = np.zeros(len(v), bool)                      # Lippenreihen und Enden bleiben auf dem Spalt; alles andere muss unter der Haut liegen
    lip[[0, 1]] = True
    for side in (0, 1):
        lip[[at(side, i, 0) for i in range(n)]] = True
    worst = -1.0
    for j in np.flatnonzero(~lip):
        loc, nor, _f, _d = skin.t.find_nearest(Vector(v[j]))
        deep = (Vector(v[j]) - loc) @ nor
        if deep > -COVER:
            v[j] = loc - nor * COVER
        worst = max(worst, min(deep, -COVER))
    print(f"Mundhöhle: {len(v)} Punkte, Tiefe an der Spitze {long * 1000:.0f} mm, überall mindestens {-worst * 1000:.0f} mm unter der Haut")
    o = kit.color(kit.mesh("Odette_Mund", v, faces), lambda _p, _n: col, 0.35)
    return o, w
