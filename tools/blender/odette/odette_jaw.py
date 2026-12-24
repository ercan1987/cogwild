"""Odettes Kiefer, damit der Schnabel arbeiten kann (sprechen, picken, fressen): Die Lächellinie wird als Spalt ins Netz geschnitten,
dahinter liegt die Mundhöhle mit Zunge (odette_mouth.py). Geschlossen ändert das am Aussehen nichts. Geöffnet wird über den
Formschlüssel „Schnabel_auf“: Der Unterkiefer dreht um ein Gelenk hinter den Mundwinkeln, die Mundwinkel selbst halten, die Haut darunter geht weich mit.
Das spätere Skelett kann dieselben Gewichte (follow) für einen Kieferknochen übernehmen."""
import math
from collections import namedtuple

import bmesh
import numpy as np

import kit
import odette_beak as beak

KEY, GAPE = "Schnabel_auf", math.radians(34)                             # Name des Formschlüssels, Öffnungswinkel bei Wert 1
HINGE = np.array((0.0, 0.090, 0.010))                                   # Kiefergelenk: so weit hinter und über der Mitte zwischen den Enden des Spalts
Lips = namedtuple("Lips", "p up low n_up n_low")                        # Spalt von ihrem rechten zum linken Ende: Punkte, Netzpunkte oben/unten, Normalen


def slit(o):
    """Schneidet die Fuge (beak.seam) in das Netz und trennt es dort auf. Dazu wird das Netz so verschoben, dass die Fuge eben liegt."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    def shift(sign):
        for v, h in zip(bm.verts, beak.seam(np.array([v.co.x for v in bm.verts]))):
            v.co.z += sign * float(h)
    shift(-1)
    inside = lambda v: v.co.y < -0.08 and beak.CORNERS[0] <= v.co.x <= beak.CORNERS[1] and abs(v.co.z) < 0.06
    faces = [f for f in bm.faces if all(inside(v) for v in f.verts)]
    geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
    cut = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=(0, 0, 0), plane_no=(0, 0, 1))["geom_cut"]
    edges = [e for e in cut if isinstance(e, bmesh.types.BMEdge)]
    link = {}
    for e in edges:
        a, b = e.verts
        link.setdefault(a, []).append(b)
        link.setdefault(b, []).append(a)
    chain = [min((v for v, l in link.items() if len(l) == 1), key=lambda v: v.co.x)]
    while True:
        nxt = [v for v in link[chain[-1]] if len(chain) < 2 or v is not chain[-2]]
        if not nxt:
            break
        chain.append(nxt[0])
    assert len(chain) == len(edges) + 1, "Die Mundlinie ist kein einzelner Zug"
    bmesh.ops.split_edges(bm, edges=edges)
    key = lambda c: (round(c.x, 6), round(c.y, 6), round(c.z, 6))
    twins = {}
    for v in bm.verts:
        if v.is_boundary:
            twins.setdefault(key(v.co), []).append(v)
    above = lambda v: sum(f.calc_center_median().z for f in v.link_faces) > 0
    up, low = [], []
    for c in chain:
        pair = twins[key(c.co)]
        up.append(next((v for v in pair if above(v)), pair[0]))
        low.append(next((v for v in pair if not above(v)), pair[0]))
    assert all(a is not b for a, b in zip(up[1:-1], low[1:-1])), "Der Spalt ist nicht durchgehend offen"
    shift(1)
    bm.verts.index_update()
    bm.normal_update()
    lips = Lips(np.array([v.co[:] for v in up]), np.array([v.index for v in up]), np.array([v.index for v in low]),
                np.array([v.normal[:] for v in up]), np.array([v.normal[:] for v in low]))
    bm.to_mesh(o.data)
    bm.free()
    print(f"Mundspalt: {len(chain)} Punkte von x={lips.p[0, 0]:+.3f} bis {lips.p[-1, 0]:+.3f}")
    return lips


def step(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def reach(p, lips):
    """Wie stark eine Stelle dem Unterkiefer folgen kann: 0 an den Enden des Spalts (die Mundwinkel halten) und hinter dem Gelenk."""
    a, b = lips.p[0], lips.p[-1]
    side = step((p[:, 0] - a[0]) / 0.06) * step((b[0] - p[:, 0]) / 0.06)
    return side * step(((a[1] + b[1]) / 2 + HINGE[1] - 0.02 - p[:, 1]) / 0.05)


def follow(p, lips):
    """Gewicht des Unterkiefers für die Haut: voll an der Unterlippe, läuft bis unter das Kinn aus, über dem Spalt 0."""
    below = beak.seam(p[:, 0]) - p[:, 2]
    return reach(p, lips) * (1 - step((below - 0.030) / 0.11)) * (below > -1e-6)


def swing(p, w, lips):
    """Dreht die Punkte mit ihrem Gewicht um das Kiefergelenk (Achse quer durch den Kopf): Unterkiefer klappt nach unten und hinten."""
    a, d = (lips.p[0] + lips.p[-1]) / 2 + HINGE, lips.p[-1] - lips.p[0]
    d, r, ang = d / np.linalg.norm(d), p - a, (GAPE * w)[:, None]
    return a + r * np.cos(ang) + np.cross(d, r) * np.sin(ang) + d * (r @ d)[:, None] * (1 - np.cos(ang))


def opened(fell, mund, lips, share):
    """Lage aller Punkte bei offenem Schnabel, je Objekt – build_odette stellt sie mit auf und legt daraus die Formschlüssel an."""
    q, m = kit.coords(fell)[0], kit.coords(mund)[0]
    w = follow(q, lips)
    w[lips.up] = 0
    w[lips.low[1:-1]] = reach(lips.p[1:-1], lips)
    return {fell: swing(q, w, lips), mund: swing(m, share, lips)}


def keys(shapes):
    for o, q in shapes.items():
        o.shape_key_add(name="Basis")
        o.shape_key_add(name=KEY).data.foreach_set("co", q.ravel())
