"""Seerose aus Blütenblatt-Kränzen (für Marlos Hut und Odettes Schmuck)."""
import math

import numpy as np

import kit


def lotus(m, inner="#D93A78", outer="#F79ABB", slim=1.0, more=1.0, spread=(1.05, 0.66, 0.32), stamens=(16, 0.0055, 0.085, 1.7)):
    """Seerose: drei Kränze gewölbter, spitzer Blütenblätter (spread = Öffnung je Kranz), gelbe Staubfäden (Zahl, Dicke, Länge,
    Spreizung); m = Lage (auch skaliert)."""
    from mathutils import Vector
    v, f, t = [], [], []
    for count, lean, length, wid, off in [(round(a * more), b, c, d * slim, e) for a, b, c, d, e in ((9, spread[0], 0.165, 0.046, 0.0), (8, spread[1], 0.152, 0.043, 0.4), (6, spread[2], 0.120, 0.034, 0.1))]:
        for k in range(count):
            a = off + k / count * math.tau
            s = len(v)
            for i in range(8):
                q = i / 7
                w = wid * max(0.30 * (1 - q), (4 * q * (1 - q)) ** 0.62) * (0.85 + 0.3 * q)
                for j in range(5):
                    b = (j - 2) / 2
                    out = 0.012 + length * q * math.sin(lean) - 0.022 * q * q
                    hh = length * q * math.cos(lean) + 0.030 * q * q + 0.011 * b * b
                    v.append(m @ Vector((out * math.cos(a) - b * w * math.sin(a), out * math.sin(a) + b * w * math.cos(a), hh)))
                    t.append(q)
            f += [(s + i * 5 + j, s + i * 5 + j + 1, s + i * 5 + j + 6, s + i * 5 + j + 5) for i in range(7) for j in range(4)]
    o = kit.mesh("Bluete", v, f)
    t = np.array(t)
    kit.color(o, lambda p, nr: kit.mix(inner, outer, np.clip(t * 1.2, 0, 1)))
    kit.apply(o, "SOLIDIFY", thickness=0.0035 * m.median_scale, offset=0)
    parts = [o]
    for k in range(stamens[0]):
        a, r = k * 2.4, 0.006 + 0.0015 * k
        p0, p1 = m @ Vector((r * math.cos(a), r * math.sin(a), 0.0)), m @ Vector((r * stamens[3] * math.cos(a), r * stamens[3] * math.sin(a), stamens[2]))
        s = kit.tube("Staub", [p0, p1], stamens[1] * m.median_scale, sides=5)
        kit.color(s, lambda p, nr: kit.flat(p, "#F2B632"))
        parts.append(s)
    return parts
