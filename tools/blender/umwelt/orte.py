"""Die großen Orte der Grafikprobe als Netze (numpy): Windmühle auf dem Hügel, Riesenbaum mit Baumhaus, Hafensteg mit Kran,
Leuchtturm auf seinem Felssockel und schwebende Inseln an Seilen. Lage aus probe_plan.py, Bauweise wie dinge.py (gemalte
Punktfarbe, vierter Kanal = Metall; beim Laub = Windstärke). build() liefert alle Netze, collision() die Stoß- und Laufflächen."""
import numpy as np

import probe_plan as plan
from dinge import BRASS0, BRASS1, CLOTH_B, ROPE, WOOD0, WOOD1, WOOD2, Build, boat, lantern
from pflanzen import lin

STONE0, STONE1, RED0, RED1 = lin("#cfc3a8"), lin("#f6eedc"), lin("#9c4630"), lin("#dc6a4a")
ROCK0, ROCK1, GRASS0, GRASS1 = lin("#9c8160"), lin("#dcbb82"), lin("#5f9a2c"), lin("#a6cc48")
BARK0, BARK1, LEAF0, LEAF1, GLOW = lin("#5d4024"), lin("#a98252"), lin("#2f6f24"), lin("#a4d24a"), lin("#ffe08a") * 1.7
TREE_HOUSE = 5.6                                          # Höhe der Plattform des Baumhauses über dem Boden


def ball(b, centre, radius, col0, col1, rings=7, seg=12, wob=0.18, seed=0.0, alpha=0.0, squash=0.8):
    """Bucklige Kugel (Baumkrone): unten dunkel, oben hell."""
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
    """Windmühle: gekalkter Rumpf auf Feldsteinsockel, rote Haube, Tür, Fenster und die Achse der Flügel."""
    a = np.radians(plan.MILL_FACE)
    b.push((plan.MILL[0], plan.MILL[1], plan.height(*plan.MILL) - 0.3))
    b.lathe([(2.4, 0.0), (2.34, 0.55), (2.1, 0.62)], 14, lin("#8f7f68"), lin("#b8a88c"), wob=0.03)
    b.lathe([(2.1, 0.55), (1.88, 2.6), (1.64, 5.0), (1.55, 5.9)], 14, STONE0, STONE1, wob=0.02)
    b.lathe([(1.98, 5.7), (1.78, 6.3), (0.95, 7.4), (0.0, 7.9)], 14, RED0, RED1, wob=0.03)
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
        b.add([(1.1, 0.06, 0.0), (4.35, 0.06, 0.0), (4.35, 0.60, -0.07), (1.1, 0.60, -0.07)], [(0, 1, 2, 3)], [np.append(CLOTH_B * 0.97, 0)] * 2 + [np.append(CLOTH_B * 0.80, 0)] * 2)
        b.pop()
    at = (plan.MILL[0] + 2.55 * np.cos(a), plan.MILL[1] + 2.55 * np.sin(a), plan.height(*plan.MILL) + 5.0)
    return ("Muehle1", b.data(), at, (np.pi / 2, 0, a + np.pi / 2))


def tree(b, leaf):
    """Riesenbaum: dicker Stamm mit Wurzelanlauf, vier Äste, Krone aus Laubballen; dazu das Baumhaus mit Strickleiter."""
    z = plan.height(*plan.TREE) - 0.4
    b.push((plan.TREE[0], plan.TREE[1], z))
    b.lathe([(3.0, 0.0), (2.05, 0.6), (1.6, 1.8), (1.38, 4.0), (1.28, 7.0), (1.36, 8.7)], 12, BARK0, BARK1, wob=0.10, seed=2.0)
    for start, end in (((0.6, 0.2, 8.3), (3.6, 1.2, 11.6)), ((-0.4, 0.5, 8.3), (-3.2, 2.4, 11.9)), ((0.0, -0.5, 8.3), (0.6, -3.5, 11.3)), ((0.1, 0.1, 8.5), (-0.3, 0.6, 13.2))):
        s, e = np.array(start), np.array(end)
        b.tube([s, (s + e) / 2 + [0, 0, 0.5], e], [0.78, 0.56, 0.34], 7, BARK0, BARK1)
    h, c = TREE_HOUSE, np.array([-0.7, -2.2, 0.0])                        # Baumhaus auf der Seite zum Strand
    b.lathe([(0.0, h), (2.35, h), (2.35, h + 0.16), (0.0, h + 0.16)], 12, WOOD0, WOOD1, 0.0, c)
    for q in (-2.2, -1.2, -0.2):
        b.tube([(1.2 * np.cos(q), 1.2 * np.sin(q), h - 2.4), c + [1.7 * np.cos(q), 1.7 * np.sin(q), h]], [0.12, 0.10], 5, WOOD0, WOOD1)
    b.push(c + [-0.2, -0.3, h + 0.16], yaw=0.25)
    b.box((0, 0, 0.85), (2.1, 1.9, 1.7), WOOD1 * 0.95)
    b.box((1.07, 0.1, 0.72), (0.08, 0.7, 1.4), lin("#5a3518"))
    b.box((0.2, -0.97, 1.0), (0.6, 0.08, 0.5), lin("#ffd98a") * 1.4)       # Fenster: warmes Licht
    b.push(yaw=np.pi / 4)
    b.lathe([(1.85, 1.62), (0.0, 2.9)], 4, RED0, RED1)
    b.pop()
    b.pop()
    for q in np.linspace(-3.4, -0.3, 7):                                  # Geländer am offenen Rand
        p = c + [2.25 * np.cos(q), 2.25 * np.sin(q), h + 0.1]
        b.tube([p, p + [0, 0, 0.85]], [0.055, 0.045], 4, WOOD0, WOOD1)
    b.tube([c + [2.25 * np.cos(q), 2.25 * np.sin(q), h + 0.9] for q in np.linspace(-3.4, -0.3, 13)], [0.03] * 13, 4, ROPE * 0.8, ROPE)
    foot = c + [1.3, -2.1, 0.5]                                           # Strickleiter
    for side in (-0.28, 0.28):
        b.tube([c + [1.3 + side, -2.2, h + 0.1], foot + [side, -0.25, 0]], [0.025, 0.025], 3, ROPE * 0.8, ROPE)
    for k in range(11):
        t = (k + 0.5) / 11
        b.box(c + [1.3, -2.2 - 0.15 * t, h + 0.1 - (h - 0.4) * t], (0.66, 0.07, 0.05), WOOD2)
    b.pop()
    crown = [((3.9, 1.3, 12.7), 3.6), ((-3.5, 2.6, 13.0), 3.4), ((0.7, -3.9, 12.3), 3.3), ((-0.3, 0.6, 14.8), 4.0), ((1.6, 3.6, 13.3), 2.9), ((-2.7, -2.2, 12.5), 2.8), ((3.0, -2.5, 13.5), 2.6)]
    for i, (p, r) in enumerate(crown):
        ball(leaf, (plan.TREE[0] + p[0], plan.TREE[1] + p[1], z + p[2]), r, LEAF0, LEAF1, 8, 14, 0.16, i * 1.7, 0.25, 0.78)


def jetty_frame():
    a, c = np.array(plan.JETTY_A), np.array(plan.JETTY_B)
    return a, float(np.linalg.norm(c - a)), float(np.arctan2(c[1] - a[1], c[0] - a[0]))


def harbour(b):
    """Hafensteg auf Pfählen mit Kopf, Kran, Kisten, Fässern, Laterne und einem festgemachten Boot."""
    rng = np.random.default_rng(8)
    a, length, yaw = jetty_frame()
    deck, head = plan.DECK, 3.7
    b.push((a[0], a[1], 0.0), yaw=yaw)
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
    b.pop()


def lighthouse(b, rock):
    """Leuchtturm: Felssockel mit Grasdecke, rot-weiß gebänderter Turm, Umgang, Laterne mit warmem Licht, rotes Dach."""
    rock.lathe([(plan.LIGHT_R + 0.5, -1.6), (plan.LIGHT_R, 0.5), (3.4, 1.9), (3.0, 2.5)], 14, ROCK0, ROCK1, 0.0, (plan.LIGHT[0], plan.LIGHT[1], 0.0), 0.13, 4.0)
    b.push((plan.LIGHT[0], plan.LIGHT[1], 0.0))
    b.lathe([(3.05, 2.3), (3.25, 2.46), (2.95, 2.72), (0.0, 2.86)], 14, GRASS0, GRASS1, wob=0.13, seed=4.0)
    base, tall, bands = 2.75, 8.4, 5
    for k in range(bands):
        r0, r1 = 1.8 - 0.6 * k / bands, 1.8 - 0.6 * (k + 1) / bands
        col = lin("#f3ede0") if k % 2 == 0 else lin("#d9503a")
        b.lathe([(r0, base + tall * k / bands), (r1, base + tall * (k + 1) / bands)], 14, col * 0.92, col)
    top = base + tall
    b.lathe([(1.2, top - 0.1), (1.85, top), (1.85, top + 0.16), (1.0, top + 0.16)], 14, lin("#5b4b40"), lin("#8a7260"))
    for q in np.linspace(0, 2 * np.pi, 11)[:-1]:
        b.tube([(1.75 * np.cos(q), 1.75 * np.sin(q), top + 0.1), (1.75 * np.cos(q), 1.75 * np.sin(q), top + 0.75)], [0.04, 0.035], 4, BRASS0, BRASS1, wind=0.0)
    b.tube([(1.75 * np.cos(q), 1.75 * np.sin(q), top + 0.75) for q in np.linspace(0, 2 * np.pi, 21)], [0.03] * 21, 4, BRASS0, BRASS1)
    b.lathe([(0.98, top + 0.16), (0.98, top + 1.45)], 10, GLOW * 0.9, GLOW)
    b.lathe([(1.3, top + 1.38), (0.75, top + 2.05), (0.0, top + 2.65)], 12, RED0, RED1)
    b.tube([(0, 0, top + 2.6), (0, 0, top + 3.3)], [0.04, 0.02], 4, BRASS0, BRASS1)
    b.push(yaw=np.radians(-128.0))
    b.box((1.74, 0, base + 0.95), (0.22, 0.8, 1.7), lin("#5a3518"))
    b.box((1.55, 0, base + 4.2), (0.2, 0.42, 0.62), lin("#39465e"))
    b.pop()
    b.pop()


def floaters(b, leaf, rock):
    """Schwebende Inseln: Grasdecke, darunter ein nach unten spitzer Fels; mit Seilen aneinander und am Strand festgemacht."""
    hang = []
    for i, (x, y, z, r) in enumerate(plan.FLOATERS):
        rock.lathe([(0.05, -2.1 * r), (0.42 * r, -1.25 * r), (0.84 * r, -0.5 * r), (0.98 * r, -0.08 * r)], 12, ROCK0 * 0.75, ROCK1, 0.0, (x, y, z), 0.16, i * 3.1)
        b.push((x, y, z))
        b.lathe([(0.97 * r, -0.16 * r), (1.08 * r, -0.02), (0.96 * r, 0.14), (0.5 * r, 0.26), (0.0, 0.30)], 12, GRASS0, GRASS1, wob=0.16, seed=i * 3.1)
        b.pop()
        hang.append(np.array([x, y, z - 0.75 * r]))
    x, y, z, r = plan.FLOATERS[1]                                         # Bäumchen auf der mittleren Insel
    b.tube([(x + 0.3, y, z + 0.2), (x + 0.45, y + 0.1, z + 1.6), (x + 0.3, y + 0.2, z + 2.6)], [0.22, 0.16, 0.10], 6, BARK0, BARK1)
    ball(leaf, (x + 0.3, y + 0.2, z + 3.3), 1.5, LEAF0, LEAF1, 6, 10, 0.16, 5.0, 0.3, 0.8)
    x, y, z, r = plan.FLOATERS[2]
    b.box((x, y, z + 0.6), (0.5, 0.5, 0.5), WOOD2 * 0.92, yaw=0.4)         # Kiste auf der obersten Insel
    for p, q in zip(hang[:-1], hang[1:]):
        rope(b, p, q, 0.10)
    ground = np.array([plan.ANCHOR[0], plan.ANCHOR[1], plan.height(*plan.ANCHOR)])
    b.tube([ground - [0, 0, 0.4], ground + [0, 0, 1.1]], [0.14, 0.11], 6, WOOD0, WOOD1)
    rope(b, ground + [0, 0, 1.0], hang[0], 0.05)


def build():
    """Alle Netze der Orte: {"Orte": festes Netz, "Laub": Kronen, "Felsen": Felssockel}, dazu das Flügelkreuz der Mühle."""
    b, leaf, rock = Build(), Build(), Build()
    mill(b)
    tree(b, leaf)
    harbour(b)
    lighthouse(b, rock)
    floaters(b, leaf, rock)
    return {"Orte": b.data(), "Laub": leaf.data(), "Felsen": rock.data()}, mill_sails()


def collision():
    """Stoß- und Laufflächen der Orte als einfache Körper (ein Netz, wird im Spiel zur festen Kollision)."""
    c, grey = Build(), np.array([0.5, 0.5, 0.5])
    a, length, yaw = jetty_frame()
    c.push((a[0], a[1], 0.0), yaw=yaw)
    c.box((length / 2, 0, plan.DECK - 0.11), (length, 2.2, 0.31), grey)
    c.box((length + 1.85, 0.65, plan.DECK - 0.11), (3.7, 3.7, 0.31), grey)
    c.pop()
    c.lathe([(0.0, -1.6), (plan.LIGHT_R - 0.1, -1.6), (3.1, 2.8), (0.0, 2.84)], 12, grey, grey, 0.0, (plan.LIGHT[0], plan.LIGHT[1], 0))
    c.lathe([(1.8, 2.7), (1.25, 11.2), (0.0, 11.2)], 10, grey, grey, 0.0, (plan.LIGHT[0], plan.LIGHT[1], 0))
    c.lathe([(2.3, -0.3), (1.6, 6.0), (0.0, 7.8)], 10, grey, grey, 0.0, (plan.MILL[0], plan.MILL[1], plan.height(*plan.MILL)))
    z = plan.height(*plan.TREE)
    c.lathe([(2.1, -0.4), (1.4, 2.0), (1.35, 8.6), (0.0, 8.6)], 10, grey, grey, 0.0, (plan.TREE[0], plan.TREE[1], z))
    c.lathe([(0.0, TREE_HOUSE - 0.4), (2.35, TREE_HOUSE - 0.4), (2.35, TREE_HOUSE - 0.24), (0.0, TREE_HOUSE - 0.24)], 10, grey, grey, 0.0, (plan.TREE[0] - 0.7, plan.TREE[1] - 2.2, z))
    for x, y, h, r in plan.FLOATERS:
        c.lathe([(0.05, -2.1 * r), (r, -0.1 * r), (r, 0.2), (0.0, 0.3)], 10, grey, grey, 0.0, (x, y, h))
    return c.data()
