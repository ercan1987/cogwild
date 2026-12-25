"""Die großen Orte der Grafikprobe als Netze (numpy): Windmühle auf dem Hügel, Riesenbaum mit Baumhaus, Hafensteg mit Kran,
Leuchtturm auf seinem Felssockel und schwebende Inseln an Seilen. Lage aus probe_plan.py, Bauweise wie dinge.py (gemalte
Punktfarbe, vierter Kanal = Metall; beim Laub = Windstärke). build() liefert alle Netze, collision() die Stoß- und Laufflächen."""
import numpy as np

import dinge
import probe_plan as plan
import streuung
from dinge import BRASS0, BRASS1, CLOTH_A, CLOTH_B, ROPE, WOOD0, WOOD1, WOOD2, Build, boat, lantern
from pflanzen import lin

STONE0, STONE1, RED0, RED1 = lin("#cfc3a8"), lin("#f6eedc"), lin("#9c4630"), lin("#dc6a4a")
ROCK0, ROCK1, GRASS0, GRASS1 = lin("#9c8160"), lin("#dcbb82"), lin("#5f9a2c"), lin("#a6cc48")
BARK0, BARK1, LEAF0, LEAF1, GLOW = lin("#5d4024"), lin("#a98252"), lin("#2f6f24"), lin("#a4d24a"), lin("#ffe08a") * 1.7
FLAGS = [lin("#e8674a"), lin("#ffd23a"), lin("#3fb6c9"), lin("#f7ead0"), lin("#8cc84a")]      # Farben der Wimpel
MILL_LEAN, LIGHT_LEAN, HUT_LEAN = (8.0, -0.45, 0.15), (11.5, -0.5, -0.3), (4.4, 0.35, -0.2)     # Schieflage: Höhe, dx, dy an der Spitze
TREE_HOUSE = 5.6                                          # Höhe der Plattform des Baumhauses über dem Fuß des Stamms
HOUSE_AT = np.array([-0.7, -2.2, 0.0])                    # Mitte der Plattform, vom Stamm aus
STAIR = (2.55, 3.85, 182.0, -58.0, 26)                    # Wendeltreppe am Baum: Radius innen, außen, Winkel unten und oben (Grad), Stufen


def ball(b, centre, radius, col0, col1, rings=7, seg=12, wob=0.18, seed=0.0, alpha=0.0, squash=0.8):
    """Bucklige Kugel (Baumkrone): unten dunkel, oben hell."""
    if dinge.LIGHT:
        rings, seg = max(4, rings - 3), max(7, seg - 6)
    pts, cols, w = [], [], seg + 1
    for i in range(rings + 1):
        lat = np.pi * i / rings
        for j in range(w):
            a = 2 * np.pi * (j % seg) / seg
            k = 1 + wob * np.sin(a * 3 + seed + lat * 2.0) * np.cos(a * 2 - seed * 1.3 + lat * 3.0)
            pts.append(np.array(centre) + np.array([np.sin(lat) * np.cos(a), np.sin(lat) * np.sin(a), np.cos(lat) * squash]) * radius * k)
            cols.append(np.append((col0 + (col1 - col0) * (0.5 + 0.5 * np.cos(lat)) ** 0.8) * (0.9 + 0.1 * np.cos(a - 0.8)), alpha))
    b.add(pts, [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(rings) for j in range(seg)], cols)


def rope(b, p, q, sag=0.08, radius=0.03):
    p, q = np.array(p, float), np.array(q, float)
    b.tube([p + (q - p) * t - [0, 0, sag * np.linalg.norm(q - p) * np.sin(np.pi * t)] for t in np.linspace(0, 1, 9)], [radius] * 9, 4, ROPE * 0.8, ROPE)


def crate(b, at, size, yaw=0.0):
    b.box(at, (size, size, size), WOOD2 * 0.92, yaw=yaw)
    for dz in (-0.42, 0.42):
        b.box((at[0], at[1], at[2] + dz * size), (size + 0.05, size + 0.05, size * 0.14), WOOD1 * 0.8, yaw=yaw)


def barrel(b, at):
    b.lathe([(0.0, 0.0), (0.26, 0.0), (0.34, 0.30), (0.34, 0.52), (0.26, 0.82), (0.0, 0.82)], 10, WOOD0 * 1.2, WOOD1, 0.0, at)
    for z in (0.16, 0.66):
        b.lathe([(0.305 + 0.03 * (z < 0.4) + 0.03 * (z > 0.4), z - 0.03), (0.315 + 0.03, z + 0.03)], 10, BRASS0, BRASS1, 1.0, at)


def mill(b):
    """Windmühle: gekalkter Rumpf auf Feldsteinsockel, Umgang, rote Schindelhaube mit Wetterfahne, Tür, Fenster, Achse der Flügel."""
    a = np.radians(plan.MILL_FACE)
    b.push((plan.MILL[0], plan.MILL[1], plan.height(*plan.MILL) - 0.3))
    b.lean = (plan.height(*plan.MILL) - 0.3,) + MILL_LEAN                                                        # schief wie im Bilderbuch
    b.lathe([(2.4, 0.0), (2.34, 0.55), (2.1, 0.62)], 14, lin("#8f7f68"), lin("#b8a88c"), dinge.STONE, wob=0.03)
    b.lathe([(2.1, 0.55), (2.06, 1.8), (1.72, 3.6), (1.52, 5.0), (1.62, 5.9)], 14, STONE0, STONE1, dinge.STONE, wob=0.02)                       # bauchiger Rumpf
    b.lathe([(2.32, 5.52), (2.0, 6.12), (2.08, 6.14), (1.5, 6.9), (1.58, 6.92), (0.95, 7.55), (1.0, 7.57), (0.0, 8.15)], 14, RED0, RED1, dinge.ROOF, wob=0.03)      # weit überstehende Schindelhaube in Stufen
    b.solid = True
    b.lathe([(1.84, 2.78), (2.75, 2.82), (2.75, 2.94), (1.84, 2.94)], 14, WOOD0, WOOD1)                                                                  # Umgang (fest)
    b.solid = False
    for q in np.linspace(0, 2 * np.pi, 13)[:-1]:
        b.tube([(2.66 * np.cos(q), 2.66 * np.sin(q), 2.9), (2.66 * np.cos(q), 2.66 * np.sin(q), 3.7)], [0.05, 0.04], 4, WOOD0, WOOD1)
        if not dinge.LIGHT:
            b.tube([(1.95 * np.cos(q), 1.95 * np.sin(q), 2.05), (2.6 * np.cos(q), 2.6 * np.sin(q), 2.8)], [0.05, 0.05], 4, WOOD0, WOOD1)
    b.tube([(2.66 * np.cos(q), 2.66 * np.sin(q), 3.68) for q in np.linspace(0, 2 * np.pi, 25)], [0.035] * 25, 4, WOOD1, WOOD1)
    b.tube([(0, 0, 8.1), (0, 0, 9.1)], [0.04, 0.025], 4, BRASS0, BRASS1)
    b.add([(0, 0, 9.05), (0, 0, 8.65), (0.8, 0.05, 8.85)], [(0, 1, 2)], [np.append(CLOTH_A, dinge.CLOTH)] * 3)
    b.push(yaw=a + 1.0)
    b.box((2.04, 0, 1.45), (0.22, 0.95, 1.9), lin("#5a3518"))
    b.box((2.02, 0, 2.48), (0.26, 1.15, 0.16), WOOD1)
    b.pop()
    for turn, h in ((a + 1.0, 4.3), (a - 1.1, 3.2), (a + 2.6, 3.6)):
        b.push(yaw=turn)
        b.box((1.78 - 0.1 * (h - 3), 0, h), (0.2, 0.5, 0.7), lin("#39465e"))
        b.box((1.80 - 0.1 * (h - 3), 0, h - 0.4), (0.24, 0.66, 0.08), WOOD1)
        b.pop()
    b.tube([(1.0 * np.cos(a), 1.0 * np.sin(a), 5.3), (2.5 * np.cos(a), 2.5 * np.sin(a), 5.3)], [0.17, 0.13], 7, WOOD0, WOOD1)
    b.pop()
    b.lean = None


def mill_sails():
    """Flügelkreuz der Mühle als eigenes Netz (dreht sich): (Name, Netz, Ort, Drehung)."""
    b, a = Build(), np.radians(plan.MILL_FACE)
    b.lathe([(0, -0.14), (0.32, -0.14), (0.32, 0.12), (0.18, 0.30), (0, 0.30)], 10, WOOD0, WOOD1)
    for s in range(4):
        b.push(yaw=np.pi / 2 * s + 0.3)
        b.box((2.3, 0, 0.05), (4.4, 0.13, 0.11), WOOD1)
        b.box((2.75, 0.60, 0.03), (3.3, 0.06, 0.05), WOOD0)
        for k in range(6):
            b.box((1.25 + 0.6 * k, 0.31, 0.03), (0.06, 0.60, 0.04), WOOD0)
        b.add([(1.1, 0.06, 0.0), (4.35, 0.06, 0.0), (4.35, 0.60, -0.07), (1.1, 0.60, -0.07)], [(0, 1, 2, 3)], [np.append(CLOTH_B * 0.97, dinge.CLOTH)] * 2 + [np.append(CLOTH_B * 0.80, dinge.CLOTH)] * 2)
        b.pop()
    z = plan.height(*plan.MILL)
    at = np.array([plan.MILL[0] + 2.55 * np.cos(a), plan.MILL[1] + 2.55 * np.sin(a), z + 5.0]) + dinge.lean_at((z - 0.3,) + MILL_LEAN, z + 5.0)
    return ("Muehle1", b.data(), tuple(at), (np.pi / 2, 0, a + np.pi / 2))


def tree(b, leaf):
    """Riesenbaum: dicker Stamm mit Wurzelanlauf, vier Äste, Krone aus Laubballen; dazu das Baumhaus mit Strickleiter."""
    z = plan.height(*plan.TREE) - 0.4
    b.push((plan.TREE[0], plan.TREE[1], z))
    b.lathe([(3.0, 0.0), (2.05, 0.6), (1.6, 1.8), (1.38, 4.0), (1.28, 7.0), (1.36, 8.7)], 12, BARK0, BARK1, wob=0.10, seed=2.0)
    for start, end in (((0.6, 0.2, 8.3), (3.6, 1.2, 11.6)), ((-0.4, 0.5, 8.3), (-3.2, 2.4, 11.9)), ((0.0, -0.5, 8.3), (0.6, -3.5, 11.3)), ((0.1, 0.1, 8.5), (-0.3, 0.6, 13.2))):
        s, e = np.array(start), np.array(end)
        b.tube([s, (s + e) / 2 + [0, 0, 0.5], e], [0.78, 0.56, 0.34], 7, BARK0, BARK1)
    h, c = TREE_HOUSE, HOUSE_AT                                           # Baumhaus auf der Seite zum Strand
    b.lathe([(0.0, h), (2.35, h), (2.35, h + 0.16), (0.0, h + 0.16)], 12, WOOD0, WOOD1, 0.0, c)
    for q in (-2.2, -1.2, -0.2):
        b.tube([(1.2 * np.cos(q), 1.2 * np.sin(q), h - 2.4), c + [1.7 * np.cos(q), 1.7 * np.sin(q), h]], [0.12, 0.10], 5, WOOD0, WOOD1)
    b.push(c + [-0.2, -0.3, h + 0.16], yaw=0.25)
    b.box((0, 0, 0.85), (2.1, 1.9, 1.7), WOOD1 * 0.95)
    b.box((1.07, 0.1, 0.72), (0.08, 0.7, 1.4), lin("#5a3518"))
    b.box((0.2, -0.97, 1.0), (0.6, 0.08, 0.5), lin("#ffd98a") * 1.4, dinge.CLOTH)      # Fenster: warmes Licht
    b.push(yaw=np.pi / 4)
    b.solid = True
    b.lathe([(2.1, 1.52), (0.0, 3.15)], 4, RED0, RED1, dinge.ROOF)
    b.solid = False
    b.pop()
    b.pop()
    b.solid = True                                                        # Geländer und Dach sind fest
    for q in np.linspace(-3.4, -0.8, 7):                                  # Geländer am offenen Rand; wo die Treppe ankommt, bleibt es offen
        p = c + [2.25 * np.cos(q), 2.25 * np.sin(q), h + 0.1]
        b.tube([p, p + [0, 0, 0.85]], [0.055, 0.045], 4, WOOD0, WOOD1)
    b.tube([c + [2.25 * np.cos(q), 2.25 * np.sin(q), h + 0.9] for q in np.linspace(-3.4, -0.8, 13)], [0.03] * 13, 4, ROPE * 0.8, ROPE)
    b.pop()
    b.solid = False
    stairs(b)
    crown = [((3.9, 1.3, 12.7), 3.6), ((-3.5, 2.6, 13.0), 3.4), ((0.7, -3.9, 12.3), 3.3), ((-0.3, 0.6, 14.8), 4.0), ((1.6, 3.6, 13.3), 2.9), ((-2.7, -2.2, 12.5), 2.8), ((3.0, -2.5, 13.5), 2.6)]
    if not dinge.LIGHT:                                                   # mehr und kleinere Ballen: die Krone wird buckliger
        crown += [((5.6, -0.6, 11.6), 2.0), ((-5.2, 0.6, 11.9), 2.1), ((-1.8, 4.6, 12.2), 2.2), ((2.2, -5.4, 11.4), 1.9), ((1.2, 1.2, 16.6), 2.6), ((-3.6, -0.6, 15.0), 2.3)]
    rng = np.random.default_rng(21)
    for i, (p, r) in enumerate(crown):
        centre = np.array([plan.TREE[0] + p[0], plan.TREE[1] + p[1], z + p[2]])
        leaf.solid = True                                                 # auf der Krone kann man stehen
        ball(leaf, centre, r, LEAF0, LEAF1, 8, 14, 0.16, i * 1.7, 0.25, 0.78)
        leaf.solid = False
        for _ in range(4 if dinge.LIGHT else 14):                         # Blattbüschel auf der Oberfläche: gezackter Umriss statt glatter Kugel
            d = rng.normal(size=3)
            d[2] = abs(d[2]) * 0.8 - 0.15
            d /= np.linalg.norm(d)
            at, yaw = centre + d * r * np.array([0.93, 0.93, 0.72]), np.arctan2(d[1], d[0])
            for turn in ((0.0,) if dinge.LIGHT else (-0.5, 0.0, 0.5)):
                leaf.blade(at, yaw + turn + rng.uniform(-0.2, 0.2), rng.uniform(0.7, 1.1), 0.24, 90 - 70 * d[2], 105 - 40 * d[2], 3, LEAF0 * 1.1, LEAF1 * rng.uniform(0.95, 1.2),
                           round_tip=0.6, fold=0.18, wind=0.7)


def stair_points(radius=None):
    """Wendeltreppe um den Riesenbaum: Punkte (x, y, z) der Stufenkanten vom Boden bis auf die Plattform des Baumhauses."""
    inner, outer, a0, a1, steps = STAIR
    radius = (inner + outer) / 2 if radius is None else radius
    ang = np.radians(np.linspace(a0, a1, steps + 1))
    x, y = plan.TREE[0] + radius * np.cos(ang), plan.TREE[1] + radius * np.sin(ang)
    low, high = plan.height(plan.TREE[0] + 3.2 * np.cos(ang[0]), plan.TREE[1] + 3.2 * np.sin(ang[0])) + 0.04, plan.height(*plan.TREE) - 0.4 + TREE_HOUSE + 0.16
    return np.column_stack([x, y, np.linspace(low, high, steps + 1)])


def stairs(b):
    """Stufen der Wendeltreppe mit Wangen, Stützen und Seilgeländer an der Außenseite."""
    rng = np.random.default_rng(31)
    inner, outer, a0, a1, steps = STAIR
    mid, rim, core = stair_points(), stair_points(outer), stair_points(inner)
    ang = np.radians(np.linspace(a0, a1, steps + 1))
    for i in range(steps):
        c = (mid[i] + mid[i + 1]) / 2
        b.box((c[0], c[1], mid[i + 1][2] - 0.045), (outer - inner, 0.58, 0.09), WOOD1 + (WOOD2 - WOOD1) * rng.uniform(0.1, 0.9), yaw=(ang[i] + ang[i + 1]) / 2)
    b.tube(rim - [0, 0, 0.14], [0.07] * len(rim), 5, WOOD0, WOOD0 * 1.3)
    b.tube(core - [0, 0, 0.14], [0.07] * len(core), 5, WOOD0, WOOD0 * 1.3)
    tops = []
    for i in range(0, steps + 1, 3):
        p = rim[i]
        b.solid = True
        b.tube([(p[0], p[1], plan.height(p[0], p[1]) - 0.3), p + [0, 0, 0.95]], [0.09, 0.07], 5, WOOD0, WOOD1)
        b.solid = False
        tops.append(p + [0, 0, 0.9])
    b.solid = True
    for p, q in zip(tops[:-1], tops[1:]):
        rope(b, p, q, 0.06, 0.025)
    b.solid = False


def bridge_lines():
    """Hängebrücken: vom Hügel auf die oberste schwebende Insel, dann von Insel zu Insel abwärts. Je (Anfang, Ende) als (x, y, z)."""
    f = [np.array(q, float) for q in plan.FLOATERS]
    start = np.array([plan.HILL[0] - 0.1, plan.HILL[1] - 3.9])       # mit Abstand zur Mühle: Platz zum Anlaufen
    end = f[2][:2] + np.array([0.0, 1.0]) * (f[2][3] - 0.3)
    lines = [(np.array([start[0], start[1], plan.height(*start)]), np.array([end[0], end[1], f[2][2] + 0.2]))]
    for a, c in ((f[2], f[1]), (f[1], f[0])):
        d = (c[:2] - a[:2]) / np.linalg.norm(c[:2] - a[:2])
        p, q = a[:2] + d * (a[3] - 0.3), c[:2] - d * (c[3] - 0.3)
        lines.append((np.array([p[0], p[1], a[2] + 0.2]), np.array([q[0], q[1], c[2] + 0.2])))
    return lines


def bridge_point(p, q, t):
    return p + (q - p) * t - np.array([0, 0, 0.04 * np.linalg.norm(q - p) * np.sin(np.pi * t)])


def bridge(b, p, q, width=1.7):
    """Hängebrücke: Bohlen auf zwei Tragseilen, Pfosten an den Enden, Handseile."""
    rng = np.random.default_rng(int(abs(p[0]) * 10))
    d = q - p
    yaw, n = np.arctan2(d[1], d[0]), max(4, int(np.linalg.norm(d[:2]) / 0.42))
    for i in range(n):
        b.box(bridge_point(p, q, (i + 0.5) / n), (0.34, width + rng.uniform(-0.08, 0.08), 0.06), WOOD1 + (WOOD2 - WOOD1) * rng.uniform(0.1, 0.9), yaw=yaw + rng.uniform(-0.05, 0.05))
    for s in (-1, 1):
        edge = np.array([-np.sin(yaw), np.cos(yaw), 0]) * s * (width / 2 - 0.05)
        b.tube([bridge_point(p, q, t) + edge - [0, 0, 0.05] for t in np.linspace(0, 1, 7)], [0.03] * 7, 4, ROPE * 0.8, ROPE)
        for end in (p, q):
            b.solid = True
            b.tube([end + edge - [0, 0, 0.35], end + edge + [0, 0, 1.0]], [0.085, 0.07], 5, WOOD0, WOOD1)
            b.solid = False
        hand = [bridge_point(p, q, t) + edge + [0, 0, 0.95 - 0.22 * np.sin(np.pi * t)] for t in np.linspace(0, 1, 7)]
        b.solid = True                                                    # Handseile halten: man fällt nicht seitlich von der Brücke
        b.tube(hand, [0.022] * 7, 4, ROPE * 0.8, ROPE)
        b.solid = False
        for k in (2, 3, 4):
            b.tube([hand[k], bridge_point(p, q, k / 6) + edge], [0.012, 0.012], 3, ROPE * 0.8, ROPE)


def chest(b, at, yaw=0.0):
    """Schatzkiste mit gewölbtem Deckel und Messingbändern."""
    b.push(at, yaw=yaw)
    b.solid = True
    b.box((0, 0, 0.26), (0.9, 0.58, 0.52), WOOD1)
    b.box((0, 0, 0.60), (0.94, 0.62, 0.20), WOOD2 * 0.9)
    b.box((0, 0, 0.72), (0.86, 0.46, 0.10), WOOD2)
    for x in (-0.3, 0.3):
        b.box((x, 0, 0.37), (0.09, 0.64, 0.76), BRASS0, 1.0)
    b.box((0, -0.31, 0.50), (0.14, 0.05, 0.16), BRASS1, 1.0)
    b.pop()
    b.solid = False


def extra_cogs():
    """Gold-Zahnräder abseits des Wegs: über der Treppe, im Baumhaus, auf den Brücken und Inseln, dazu auf den Kuppen (jede
    zweite Stufe und jede zweite einzelne Kuppe) – wer hinaufspringt, wird belohnt."""
    spots = [tuple(stair_points()[k] + [0, 0, 1.3]) for k in (6, 13, 20)]
    spots.append((plan.TREE[0] + HOUSE_AT[0] + 1.5, plan.TREE[1] + HOUSE_AT[1] - 0.9, plan.height(*plan.TREE) - 0.4 + TREE_HOUSE + 1.5))
    spots += [tuple(bridge_point(p, q, 0.5) + [0, 0, 1.4]) for p, q in bridge_lines()]
    spots += [(x, y, z + 1.6) for x, y, z, _r in plan.FLOATERS[1:]]
    spots += [(m[0], m[1], plan.height(m[0], m[1]) + 1.3) for k, m in enumerate(plan.MESAS) if m[5] >= 100 or k % 2 == 0]
    return [(f"Zahnrad{60 + i}", dinge.gold_cog(), at, (0, 0, 0)) for i, at in enumerate(spots)]



def jetty_frame():
    a, c = np.array(plan.JETTY_A), np.array(plan.JETTY_B)
    return a, float(np.linalg.norm(c - a)), float(np.arctan2(c[1] - a[1], c[0] - a[0]))


def harbour(b):
    """Hafensteg auf Pfählen mit Kopf, Kran, Kisten, Fässern, Laterne und einem festgemachten Boot."""
    rng = np.random.default_rng(8)
    a, length, yaw = jetty_frame()
    deck, head = plan.DECK, 3.7
    b.push((a[0], a[1], 0.0), yaw=yaw)
    b.solid = True                                                        # Steg mit allem darauf ist fest
    for i in range(int((length + head) / 0.46)):
        x = 0.23 + i * 0.46
        wide, off = (3.7, 0.65) if x > length else (2.2, 0.0)
        b.box((x, off + rng.uniform(-0.05, 0.05), deck), (0.40, wide + rng.uniform(-0.1, 0.1), 0.09), WOOD1 + (WOOD2 - WOOD1) * rng.uniform(0.1, 0.9), yaw=rng.uniform(-0.03, 0.03))
    for side in (-0.8, 0.8):
        b.box(((length + head) / 2, side, deck - 0.13), (length + head, 0.15, 0.17), WOOD0)
    for side in (-1.2, 1.2):
        last = None
        for x in np.arange(1.3, length + head, 2.35):
            y = side if x < length or side < 0 else 2.6
            top = np.array([x, y, deck + 0.78])
            b.tube([(x, y, -2.5), top], [0.15, 0.12], 6, WOOD0 * 0.8, WOOD1)
            b.lathe([(0.14, 0.0), (0.15, 0.07), (0.0, 0.14)], 6, WOOD1, WOOD2, 0.0, top - [0, 0, 0.02])
            if last is not None and abs(top[1] - last[1]) < 0.1:
                rope(b, last - [0, 0, 0.12], top - [0, 0, 0.12], 0.10, 0.025)
            last = top
    post = np.array([length + 2.5, 1.9, deck])                            # Kran auf dem Kopf des Stegs
    b.tube([post, post + [0, 0, 3.5]], [0.19, 0.15], 7, WOOD0, WOOD1)
    b.tube([post + [-0.5, 0, 2.7], post + [3.0, 0.1, 4.3]], [0.13, 0.10], 6, WOOD0, WOOD1)
    b.tube([post + [0, 0, 1.3], post + [1.4, 0.05, 3.5]], [0.09, 0.08], 5, WOOD0, WOOD1)
    b.tube([post + [2.9, 0.1, 4.25], post + [2.9, 0.1, 2.25]], [0.022, 0.022], 4, ROPE * 0.8, ROPE)
    b.lathe([(0.0, 0.0), (0.09, 0.05), (0.05, 0.2)], 6, BRASS0, BRASS1, 1.0, post + [2.9, 0.1, 2.05])
    crate(b, post + [2.9, 0.1, 1.68], 0.72, 0.5)
    b.push(post + [0, -0.24, 1.25], roll=np.pi / 2)
    b.cog(0.40, 9, 0.07, BRASS0, BRASS1)
    b.pop()
    crate(b, (length + 0.9, -0.1, deck + 0.42), 0.76, 0.2)
    crate(b, (length + 1.6, 0.55, deck + 0.36), 0.62, -0.3)
    crate(b, (length + 1.05, 0.05, deck + 1.10), 0.56, 0.6)
    for at in ((length + 0.7, 1.75, deck + 0.04), (length + 3.1, -0.5, deck + 0.04), (3.1, -0.7, deck + 0.04)):
        barrel(b, at)
    b.push((0.5, 1.5, deck - 0.5))
    lantern(b)
    b.pop()
    b.push((length * 0.62, -2.45, 0.34), yaw=0.06, roll=-0.04)            # Boot am Steg, schwimmt
    boat(b)
    b.pop()
    rope(b, (length * 0.62 + 1.9, -2.2, 0.75), (length * 0.62 + 2.6, -1.2, deck + 0.6), 0.12, 0.02)
    b.solid = False
    bunting(b, post + [0, 0, 3.5], (0.5 + 0.74, 1.5, deck + 1.9), 0.06)   # Wimpelkette vom Kran zur Laterne
    b.pop()


def lighthouse(b, rock):
    """Leuchtturm: Felssockel mit Grasdecke, rot-weiß gebänderter Turm, Umgang, Laterne mit warmem Licht, rotes Dach."""
    rock.lathe([(plan.LIGHT_R + 0.5, -1.6), (plan.LIGHT_R, 0.5), (3.4, 1.9), (3.0, 2.5)], 14, ROCK0, ROCK1, 0.0, (plan.LIGHT[0], plan.LIGHT[1], 0.0), 0.13, 4.0)
    b.push((plan.LIGHT[0], plan.LIGHT[1], 0.0))
    b.lathe([(3.05, 2.3), (3.25, 2.46), (2.95, 2.72), (0.0, 2.86)], 14, GRASS0, GRASS1, dinge.CLOTH, wob=0.13, seed=4.0)
    b.lean = (2.75,) + LIGHT_LEAN
    base, tall, bands = 2.75, 8.4, 5
    for k in range(bands):
        r0, r1 = 1.8 - 0.6 * k / bands, 1.8 - 0.6 * (k + 1) / bands
        col = lin("#f3ede0") if k % 2 == 0 else lin("#d9503a")
        b.lathe([(r0, base + tall * k / bands), (r1, base + tall * (k + 1) / bands)], 14, col * 0.92, col, dinge.STONE)
    top = base + tall
    b.lathe([(2.08, base - 0.05), (2.02, base + 0.5), (1.82, base + 0.56)], 14, lin("#8f7f68"), lin("#b8a88c"), dinge.STONE)           # Sockelring aus Feldstein
    b.lathe([(1.2, top - 0.1), (1.85, top), (1.85, top + 0.16), (1.0, top + 0.16)], 14, lin("#5b4b40"), lin("#8a7260"))
    for q in np.linspace(0, 2 * np.pi, 9)[:-1] if not dinge.LIGHT else []:                                                # Konsolen unter dem Umgang
        b.push(yaw=q)
        b.box((1.5, 0, top - 0.3), (0.6, 0.12, 0.3), lin("#5b4b40"))
        b.pop()
    for turn, h in ((-60.0, 6.6), (160.0, 3.0), (70.0, 5.4)):
        b.push(yaw=np.radians(turn))
        b.box((1.8 - 0.6 * (h - base) / tall - 0.08, 0, h), (0.2, 0.42, 0.62), lin("#39465e"))
        b.pop()
    for q in np.linspace(0, 2 * np.pi, 11)[:-1]:
        b.tube([(1.75 * np.cos(q), 1.75 * np.sin(q), top + 0.1), (1.75 * np.cos(q), 1.75 * np.sin(q), top + 0.75)], [0.04, 0.035], 4, BRASS0, BRASS1, wind=0.0)
    b.tube([(1.75 * np.cos(q), 1.75 * np.sin(q), top + 0.75) for q in np.linspace(0, 2 * np.pi, 21)], [0.03] * 21, 4, BRASS0, BRASS1)
    b.lathe([(0.98, top + 0.16), (0.98, top + 1.45)], 10, GLOW * 0.9, GLOW, dinge.CLOTH)
    b.lathe([(1.6, top + 1.28), (0.85, top + 2.15), (0.0, top + 2.9)], 12, RED0, RED1, dinge.ROOF)
    b.tube([(0, 0, top + 2.85), (0, 0, top + 3.55)], [0.04, 0.02], 4, BRASS0, BRASS1)
    b.push(yaw=np.radians(-128.0))
    b.box((1.74, 0, base + 0.95), (0.22, 0.8, 1.7), lin("#5a3518"))
    b.box((1.55, 0, base + 4.2), (0.2, 0.42, 0.62), lin("#39465e"))
    b.pop()
    b.pop()
    b.lean = None


def floaters(b, leaf, rock, turf):
    """Schwebende Inseln: Grasdecke (eigenes Netz turf mit dem Gras-Material des Geländes: R = Helligkeit, G = Erde, B = Farbwechsel),
    darunter ein nach unten spitzer Fels; mit Seilen aneinander und am Strand festgemacht."""
    hang = []
    for i, (x, y, z, r) in enumerate(plan.FLOATERS):
        rock.lathe([(0.05, -2.1 * r), (0.22 * r, -1.7 * r), (0.30 * r, -1.62 * r), (0.46 * r, -1.22 * r), (0.56 * r, -1.12 * r), (0.78 * r, -0.62 * r), (0.90 * r, -0.50 * r),
                    (0.98 * r, -0.08 * r)], 12, ROCK0 * 0.7, ROCK1, 0.0, (x, y, z), 0.18, i * 3.1)                     # Fels in Stufen, nach unten spitz
        rng = np.random.default_rng(40 + i)
        for _ in range(0 if dinge.LIGHT else 6):                           # Wurzeln hängen heraus
            q, k = rng.uniform(0, 2 * np.pi), rng.uniform(0.45, 0.85)
            top = np.array([x + k * r * np.cos(q), y + k * r * np.sin(q), z - (1.1 - k) * r * 1.2])
            b.tube([top, top + [0.1, 0.05, -0.5], top + [0.02, 0.12, -rng.uniform(0.9, 1.7)]], [0.04, 0.03, 0.012], 3, BARK0, BARK1)
        turf.lathe([(0.90 * r, -0.30 * r), (1.02 * r, -0.16 * r), (1.09 * r, -0.02), (0.97 * r, 0.14), (0.5 * r, 0.26), (0.0, 0.30)], 14, np.array([0.30, 0.0, 0.35]),
                   np.array([1.15, 0.0, 0.75]), 1.0, (x, y, z), 0.16, i * 3.1)
        hang.append(np.array([x, y, z - 0.75 * r]))
    x, y, z, r = plan.FLOATERS[1]                                         # Bäumchen auf der mittleren Insel
    b.tube([(x + 0.3, y, z + 0.2), (x + 0.45, y + 0.1, z + 1.6), (x + 0.3, y + 0.2, z + 2.6)], [0.22, 0.16, 0.10], 6, BARK0, BARK1)
    b.solid = leaf.solid = True
    b.tube([(x + 0.3, y, z + 0.2), (x + 0.45, y + 0.1, z + 1.6)], [0.22, 0.16], 6, BARK0, BARK1)
    ball(leaf, (x + 0.3, y + 0.2, z + 3.3), 1.5, LEAF0, LEAF1, 6, 10, 0.16, 5.0, 0.3, 0.8)
    b.solid = leaf.solid = False
    x, y, z, r = plan.FLOATERS[0]
    chest(b, (x + 0.25, y - 0.35, z + 0.22), 0.6)                          # Schatzkiste auf der letzten Insel
    for p, q in bridge_lines():
        bridge(b, p, q)
    ground = np.array([plan.ANCHOR[0], plan.ANCHOR[1], plan.height(*plan.ANCHOR)])
    b.tube([ground - [0, 0, 0.4], ground + [0, 0, 1.1]], [0.14, 0.11], 6, WOOD0, WOOD1)
    rope(b, ground + [0, 0, 1.0], hang[0], 0.05)


def bunting(b, p, q, sag=0.10):
    """Wimpelkette zwischen zwei Punkten: durchhängendes Seil mit bunten Dreiecken."""
    p, q = np.array(p, float), np.array(q, float)
    span = float(np.linalg.norm(q - p))
    at = lambda t: p + (q - p) * t - np.array([0, 0, sag * span * np.sin(np.pi * t)])
    b.tube([at(t) for t in np.linspace(0, 1, 9)], [0.014] * 9, 3, ROPE * 0.8, ROPE)
    n = max(4, int(span / (0.7 if dinge.LIGHT else 0.42)))
    for i in range(n):
        b.add([at(i / n + 0.012), at((i + 1) / n - 0.012), at((i + 0.5) / n) - [0, 0, 0.36]], [(0, 1, 2)], [np.append(FLAGS[i % len(FLAGS)] * k, dinge.CLOTH) for k in (1.0, 1.0, 0.78)])


def signpost(b, at, yaw):
    """Wegweiser: schiefer Pfahl mit drei Pfeilbrettern."""
    b.push((at[0], at[1], plan.height(*at)), yaw=yaw)
    b.solid = True
    b.tube([(0, 0, -0.3), (0.05, 0.02, 1.3), (0, 0, 2.6)], [0.11, 0.09, 0.07], 6, WOOD0, WOOD1)
    for z, turn, length, col in ((2.2, 0.25, 1.2, WOOD2), (1.7, 2.6, 1.0, WOOD1 * 1.15), (1.25, -1.2, 0.9, WOOD2 * 0.9)):
        b.push((0, 0, z), yaw=turn)
        b.box((length / 2 - 0.1, 0, 0), (length, 0.07, 0.32), col)
        b.add([(length - 0.1, 0, 0.26), (length - 0.1, 0, -0.26), (length + 0.26, 0, 0.0)], [(0, 1, 2)], [np.append(col, 0)] * 3)
        b.pop()
    b.pop()
    b.solid = False


def decor(b):
    """Schmuck: Willkommensbogen mit Wimpeln am Wegbeginn, Wegweiser, Wimpel an der Turmhütte und am Baumhaus."""
    tops = []
    for x, y in ((-2.5, -11.4), (1.4, -11.9)):                            # zwei hohe Pfähle am Wegbeginn
        z = plan.height(x, y)
        b.solid = True
        b.tube([(x, y, z - 0.4), (x + 0.05, y, z + 1.8), (x, y, z + 3.5)], [0.13, 0.11, 0.08], 6, WOOD0, WOOD1)
        b.solid = False
        b.lathe([(0.0, 0.0), (0.16, 0.05), (0.1, 0.22), (0.0, 0.3)], 8, BRASS0, BRASS1, dinge.METAL, (x, y, z + 3.45))
        tops.append(np.array([x, y, z + 3.4]))
    bunting(b, tops[0], tops[1], 0.10)
    bunting(b, tops[0] - [0, 0, 0.8], tops[1] - [0, 0, 0.8], 0.16)
    signpost(b, (2.9, -12.9), 0.5)
    signpost(b, (10.6, 15.6), 2.2)
    peak = np.array([plan.TOWER[0], plan.TOWER[1], plan.TOWER_TOP + 5.6]) + dinge.lean_at((plan.TOWER_TOP,) + HUT_LEAN, plan.TOWER_TOP + 5.6)
    for q in (0.4, 2.5, 4.6):                                             # von der Fahnenstange der Turmhütte zum Geländer
        bunting(b, peak, (plan.TOWER[0] + 2.45 * np.cos(q), plan.TOWER[1] + 2.45 * np.sin(q), plan.TOWER_TOP + 1.1), 0.05)
    z = plan.height(*plan.TREE) - 0.4 + TREE_HOUSE
    bunting(b, (plan.TREE[0] + HOUSE_AT[0] + 0.8, plan.TREE[1] + HOUSE_AT[1] - 1.9, z + 1.2), (plan.TREE[0] + 3.6, plan.TREE[1] - 4.4, z + 0.9), 0.08)


def palm_trunks():
    """Stämme der Palmen als Stoßflächen: gleiche Lage, Drehung und Größe wie im Bewuchs (streuung.palm_rows)."""
    if dinge.HARD is None:
        return
    grey = np.array([0.5, 0.5, 0.5])
    rows, kinds = streuung.palm_rows()
    for (x, y, z, yaw, size, hue), kind in zip(rows, kinds):
        seed, height, lean = ((12, 6.4, 0.16), (13, 5.2, 0.30))[int(kind)]
        side = np.random.default_rng(seed).uniform(0, 2 * np.pi) + yaw
        line = [(x + lean * height * t ** 1.8 * size * np.cos(side), y + lean * height * t ** 1.8 * size * np.sin(side), z + (-0.3 + (height + 0.3) * t) * size * (0.9 + 0.2 * hue))
                for t in np.linspace(0, 1, 6)]
        dinge.HARD.tube(line, [0.42 * size] * 2 + [0.30 * size] * 4, 6, grey, grey)


def drum(b, r0, r1, z0, z1, col, sides=10):
    """Säulentrommel mit Rillen (Kanneluren): jede zweite Kante springt zurück und ist dunkler; oben ein Deckel."""
    n = 2 * (6 if dinge.LIGHT else sides)
    pts, cols = [], []
    for z, r in ((z0, r0), (z1, r1)):
        for k in range(n):
            q, back = 2 * np.pi * k / n, k % 2
            pts.append((r * (1 - 0.09 * back) * np.cos(q), r * (1 - 0.09 * back) * np.sin(q), z))
            cols.append(np.append(col * (0.66 if back else 1.0) * (0.84 + 0.16 * np.cos(q - 0.8)) * (0.86 if z == z0 else 1.0), dinge.STONE))
    b.add(pts, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], cols)
    b.add([(0, 0, z1)] + pts[n:], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], [np.append(col * 1.06, dinge.STONE)] * (n + 1))


def column(b, at, yaw, tilt, drums, whole, rng):
    """Säule einer alten Anlage: Sockel, Trommeln mit Rillen (leicht gegeneinander verrutscht, unten bemoost), bei ganzen Säulen
    ein Kapitell; bei zerbrochenen liegt eine Trommel daneben im Gras."""
    stone, moss = lin("#dccba6") * rng.uniform(0.86, 1.0), lin("#8fa458")
    b.push((at[0], at[1], plan.height(*at) - 0.25), yaw=yaw, pitch=tilt)
    b.box((0, 0, 0.16), (1.15, 1.15, 0.34), stone * 0.82, dinge.STONE)
    z, r = 0.33, 0.44
    for k in range(drums):
        h = rng.uniform(0.55, 0.75)
        b.push((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0), yaw=rng.uniform(0, 0.5))
        drum(b, r, r - 0.012, z, z + h, stone * rng.uniform(0.9, 1.04) * (1 - 0.45 * (k == 0)) + moss * 0.45 * (k == 0))
        b.pop()
        z, r = z + h + 0.015, r - 0.012
    if whole:
        b.lathe([(r, z), (r + 0.16, z + 0.14), (r + 0.16, z + 0.2)], 12, stone * 0.85, stone, dinge.STONE)
        b.box((0, 0, z + 0.29), (1.12, 1.12, 0.18), stone * 0.95, dinge.STONE)
    b.pop()
    if not whole:                                                         # abgebrochene Trommel liegt daneben
        q = rng.uniform(0, 2 * np.pi)
        lie = (at[0] + 1.25 * np.cos(q), at[1] + 1.25 * np.sin(q))
        b.push((lie[0], lie[1], plan.height(*lie) + 0.36), yaw=q + 0.7, pitch=np.pi / 2 + rng.uniform(-0.15, 0.15))
        drum(b, 0.42, 0.40, -0.35, 0.35, stone * 0.92)
        b.pop()


def clutter(b):
    """Durcheinander, wie es in so einer Welt herumliegt: Treibholz und schiefe Kisten am Strand, stehende und umgestürzte Steinsäulen
    einer alten Anlage im Gras."""
    rng = np.random.default_rng(55)
    b.solid = True
    for x, y, yaw, length in ((-7.5, -15.9, 0.4, 2.6), (6.5, -14.6, 2.1, 3.2), (14.5, -11.8, 1.2, 2.2), (-2.5, -15.6, 2.8, 1.8), (-15.5, -7.5, 0.9, 2.4)):
        at, d = np.array([x, y, plan.height(x, y) + 0.14]), np.array([np.cos(yaw), np.sin(yaw), 0.0]) * length / 2
        b.tube([at - d, at + [0, 0, 0.06], at + d + [0, 0, rng.uniform(0.0, 0.25)]], [0.17, 0.15, 0.11], 6, lin("#8a7458"), lin("#cdb897"))
    for x, y, yaw, tilt, drums, whole in ((-6.5, 3.2, 0.3, 0.07, 4, True), (-8.4, 4.6, 1.1, -0.10, 2, False), (7.9, 4.6, 0.6, 0.12, 3, False), (2.5, 14.6, 0.2, 0.06, 5, True),
                                          (3.9, 16.4, 2.0, -0.09, 2, False), (-10.5, 17.5, 0.9, 0.10, 3, False), (13.6, 13.8, 0.5, 0.14, 3, True)):
        column(b, (x, y), yaw, tilt, drums, whole, rng)
    for x, y, yaw, tilt in ((-9.5, -11.6, 0.7, 0.3), (12.2, -13.6, 2.2, -0.25), (-13.6, -9.4, 1.6, 0.5)):
        b.push((x, y, plan.height(x, y) + 0.2), yaw=yaw, roll=tilt)
        crate(b, (0, 0, 0.15), 0.7)
        b.pop()
    placed = []
    for _ in range(400):                                                  # alte Zahnräder der Klapperklippen: halb im Boden versunken, schief
        x, y, radius = rng.uniform(-20, 20), rng.uniform(-16, 25), rng.uniform(0.9, 1.9)
        px, py = np.array([x]), np.array([y])
        free = min(float(plan.path_distance(px, py)[0]) - 2.6, float(plan.places(px, py)[0]) - 1.5, float(plan.tower(px, py)[1][0]) - 1.0,
                   np.hypot(x - plan.POND[0], y - plan.POND[1]) - plan.POND_R - 2.0)
        rocks = any(np.hypot(x - c[0], y - c[1]) < radius + max(r[0], r[1]) + 0.3 for c, r in plan.BOULDERS)
        if len(placed) >= 7 or free < radius or rocks or plan.height(x, y) < 0.4 or any(np.hypot(x - p[0], y - p[1]) < 7.0 for p in placed):
            continue
        placed.append((x, y))
        b.push((x, y, plan.height(x, y) + radius * rng.uniform(-0.15, 0.3)), yaw=rng.uniform(0, 6.28), pitch=rng.uniform(0.75, 1.35))
        b.cog(radius, 9, radius * 0.2, lin("#7a4f36") * rng.uniform(0.8, 1.0), lin("#c8894a"), spokes=4)
        b.pop()
    b.solid = False


def build():
    """Alle Netze der Orte: {"Orte": festes Netz, "Laub": Kronen, "Felsen": Felssockel}, dazu das Flügelkreuz der Mühle."""
    import szenen                                                         # erst hier: szenen nutzt die Bausteine aus diesem Modul
    b, leaf, rock, turf = Build(), Build(), Build(), Build()
    mill(b)
    tree(b, leaf)
    harbour(b)
    lighthouse(b, rock)
    floaters(b, leaf, rock, turf)
    decor(b)
    clutter(b)
    szenen.build(b)
    palm_trunks()
    return {"Orte": b.data(), "Laub": leaf.data(), "Felsen": rock.data(), "Inselgras": turf.data()}, mill_sails()


def collision():
    """Stoß- und Laufflächen der Orte als einfache Körper (ein Netz, wird im Spiel zur festen Kollision)."""
    c, grey = Build(), np.array([0.5, 0.5, 0.5])
    a, length, yaw = jetty_frame()
    c.push((a[0], a[1], 0.0), yaw=yaw)
    c.box((length / 2, 0, plan.DECK - 0.11), (length, 2.2, 0.31), grey)
    c.box((length + 1.85, 0.65, plan.DECK - 0.11), (3.7, 3.7, 0.31), grey)
    c.pop()
    c.lathe([(0.0, -1.6), (plan.LIGHT_R - 0.1, -1.6), (3.1, 2.8), (0.0, 2.84)], 12, grey, grey, 0.0, (plan.LIGHT[0], plan.LIGHT[1], 0))
    c.lean = (2.75,) + LIGHT_LEAN                                         # Turm mit Umgang, Laterne und Dach, schief wie das Bild
    c.lathe([(1.8, 2.7), (1.25, 11.0), (1.85, 11.15), (1.85, 11.35), (1.0, 11.35), (1.0, 12.55), (1.6, 12.45), (0.0, 14.05)], 10, grey, grey, 0.0, (plan.LIGHT[0], plan.LIGHT[1], 0))
    z = plan.height(*plan.MILL)
    c.lean = (z - 0.3,) + MILL_LEAN                                       # Rumpf und überstehende Haube der Mühle
    c.lathe([(2.4, -0.3), (1.62, 5.2), (2.32, 5.25), (0.0, 7.85)], 10, grey, grey, 0.0, (plan.MILL[0], plan.MILL[1], z))
    c.lean = None
    for deg, h, radius, _teeth, gap in dinge.TOWER_COGS:                  # die großen Räder am Felsturm
        a = np.radians(deg)
        c.push((plan.TOWER[0] + (plan.TOWER_R + gap) * np.cos(a), plan.TOWER[1] + (plan.TOWER_R + gap) * np.sin(a), h), yaw=a + np.pi / 2, roll=np.pi / 2)
        c.lathe([(0.0, -0.2), (radius, -0.2), (radius, 0.2), (0.0, 0.2)], 10, grey, grey)
        c.pop()
    z = plan.height(*plan.TREE)
    c.lathe([(2.1, -0.4), (1.4, 2.0), (1.35, 8.6), (0.0, 8.6)], 10, grey, grey, 0.0, (plan.TREE[0], plan.TREE[1], z))
    c.lathe([(0.0, TREE_HOUSE - 0.4), (2.35, TREE_HOUSE - 0.4), (2.35, TREE_HOUSE - 0.24), (0.0, TREE_HOUSE - 0.24)], 10, grey, grey, 0.0, (plan.TREE[0] - 0.7, plan.TREE[1] - 2.2, z))
    for x, y, h, r in plan.FLOATERS:
        c.lathe([(0.05, -2.1 * r), (r, -0.1 * r), (r, 0.0), (r - 0.4, 0.2), (0.0, 0.3)], 10, grey, grey, 0.0, (x, y, h))      # Rand abgeschrägt: die Brücken laufen ohne Kante auf
    c.push((plan.TREE[0] + HOUSE_AT[0] - 0.2, plan.TREE[1] + HOUSE_AT[1] - 0.3, z - 0.4 + TREE_HOUSE + 0.16), yaw=0.25)
    c.box((0, 0, 0.85), (2.1, 1.9, 1.7), grey)                             # Hütte des Baumhauses
    c.pop()
    strips = [(stair_points(STAIR[0]), stair_points(STAIR[1]))]            # Treppe und Brücken als glatte Rampen
    for p, q in bridge_lines():
        side = np.array([-(q - p)[1], (q - p)[0], 0.0]) / np.linalg.norm((q - p)[:2]) * 0.84
        mid = [bridge_point(p, q, t) for t in np.linspace(0, 1, 9)]
        strips.append((np.array([m - side for m in mid]), np.array([m + side for m in mid])))
    for left, right in strips:
        n = len(left)
        quads = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        c.add(np.vstack([left, right]), quads + [q[::-1] for q in quads], [np.append(grey, 0)] * (2 * n))      # beide Seiten: von oben wie von unten fest
    return c.data()
