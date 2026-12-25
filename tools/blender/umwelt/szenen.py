"""Kleine Szenen der Grafikprobe – Liebe zum Detail: Lagerfeuer, Hängematte, Briefkasten, Garten mit Vogelscheuche, Wäscheleine,
Werkbank, Rastplatz, Handkarren, Angelplatz, Aussichtsbank mit Fernrohr, Laternen am Weg und das Wasserrad am Teich. Die Orte stehen
in probe_plan.SITES; dort bleibt der Boden ruhig und frei. Alles Feste wird mit b.solid markiert (Stoßfläche)."""
import numpy as np

import dinge
import orte
import probe_plan as plan
from dinge import BRASS0, BRASS1, CLOTH, CLOTH_A, CLOTH_B, METAL, ROPE, STONE, WOOD0, WOOD1, WOOD2
from felder import polyline
from pflanzen import lin

SOIL, LEAFY, PUMPKIN, IRON = lin("#5a3d24"), lin("#5fae36"), lin("#f08a1c"), lin("#3b3f46")
STRIPES = [lin("#e8674a"), lin("#f7ead0"), lin("#3fb6c9"), lin("#ffd23a"), lin("#8cc84a")]


def site(name, dx=0.0, dy=0.0, up=0.0):
    """Punkt einer Szene auf dem Boden: Mitte aus plan.SITES plus Versatz."""
    x, y = plan.SITES[name][0] + dx, plan.SITES[name][1] + dy
    return np.array([x, y, plan.height(x, y) + up])


def sheet(b, grid, cols, kind=CLOTH):
    """Tuch aus einem Punktgitter (Zeilen × Spalten); cols = Farbe je Zeile."""
    rows, n = len(grid), len(grid[0])
    pts = [p for row in grid for p in row]
    b.add(pts, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(rows - 1) for j in range(n - 1)],
          [np.append(cols[i % len(cols)], kind) for i in range(rows) for _ in range(n)])


def campfire(b):
    """Lagerfeuer am Strand: Steinkreis, Scheite, Flamme, zwei Stämme als Bank, Kessel am Dreibein."""
    c = site("feuer")
    b.solid = True
    for q in np.linspace(0, 2 * np.pi, 9)[:-1]:
        b.lathe([(0.0, -0.05), (0.17, 0.0), (0.15, 0.13), (0.0, 0.2)], 6, lin("#8d8576"), lin("#cfc7b6"), STONE, c + [0.62 * np.cos(q), 0.62 * np.sin(q), 0], 0.2, q)
    for q, far in ((0.6, 1.75), (3.5, 1.9)):                              # Sitzstämme
        mid, side = c + [far * np.cos(q), far * np.sin(q), 0.2], np.array([-np.sin(q), np.cos(q), 0.0])
        b.tube([mid - side * 0.95, mid + side * 0.95], [0.23, 0.21], 7, WOOD0, WOOD1)
    b.solid = False
    for q in (0.3, 2.4, 4.5):                                             # Scheite lehnen aneinander
        b.tube([c + [0.42 * np.cos(q), 0.42 * np.sin(q), 0.03], c + [-0.08 * np.cos(q), -0.08 * np.sin(q), 0.52]], [0.075, 0.06], 5, WOOD0 * 0.7, WOOD1 * 0.8)
    for q, h, w in ((0.0, 0.95, 0.30), (1.05, 0.8, 0.26), (2.1, 1.05, 0.24)):   # Flamme: drei gekreuzte Zungen, leuchten
        d = np.array([np.cos(q), np.sin(q), 0.0]) * w
        b.add([c - d + [0, 0, 0.12], c + d + [0, 0, 0.12], c + d * 0.5 + [0, 0, h * 0.55], c + [0.04, 0.02, h], c - d * 0.5 + [0, 0, h * 0.5]],
              [(0, 1, 2, 4), (4, 2, 3)], [np.append(lin("#ff7a1a") * 1.5, CLOTH)] * 2 + [np.append(lin("#ffc23a") * 1.7, CLOTH)] * 2 + [np.append(lin("#ffb02a") * 1.6, CLOTH)])
    top = c + [0, 0, 1.55]
    for q in (0.9, 3.0, 5.1):                                             # Dreibein mit Kessel
        b.tube([c + [1.0 * np.cos(q), 1.0 * np.sin(q), 0.0], top], [0.035, 0.03], 4, WOOD0, WOOD1)
    b.tube([top, top - [0, 0, 0.5]], [0.012, 0.012], 3, IRON, IRON)
    b.lathe([(0.0, 0.0), (0.17, 0.03), (0.21, 0.16), (0.17, 0.28), (0.13, 0.28)], 8, IRON * 0.8, IRON * 1.6, METAL, top - [0, 0, 0.8])


def hammock(b):
    """Hängematte zwischen zwei schiefen Pfählen, daneben eine Kiste als Tisch mit Becher."""
    p, q = site("matte", -1.55, -0.3), site("matte", 1.55, 0.3)
    b.solid = True
    for foot, lean in ((p, -0.28), (q, 0.28)):
        b.tube([foot - [0, 0, 0.4], foot + [lean * 0.5, 0, 0.9], foot + [lean, 0, 1.75]], [0.11, 0.095, 0.08], 6, WOOD0, WOOD1)
    b.solid = False
    a, c = p + [-0.28, 0, 1.6], q + [0.28, 0, 1.6]
    along, across = (c - a), np.array([-(c - a)[1], (c - a)[0], 0.0]) / np.linalg.norm((c - a)[:2])
    grid = [[a + along * (0.12 + 0.76 * t) + across * 0.42 * s * np.sin(np.pi * t) ** 0.6 - [0, 0, 0.78 * np.sin(np.pi * t) + 0.10 * (1 - s * s) * np.sin(np.pi * t)]
             for s in np.linspace(-1, 1, 5)] for t in np.linspace(0, 1, 9)]
    sheet(b, grid, [STRIPES[0], STRIPES[1], STRIPES[0], STRIPES[1], STRIPES[2], STRIPES[1], STRIPES[0], STRIPES[1], STRIPES[0]])
    for end, row in ((a, grid[0]), (c, grid[-1])):
        for k in (0, 2, 4):
            b.tube([end, row[k]], [0.012, 0.012], 3, ROPE, ROPE)
    t = site("matte", 0.3, 1.5)
    b.solid = True
    orte.crate(b, t + [0, 0, 0.3], 0.6, 0.4)
    b.solid = False
    b.lathe([(0.0, 0.0), (0.07, 0.0), (0.085, 0.16), (0.07, 0.16)], 7, lin("#3fb6c9"), lin("#bfeaf2"), CLOTH, t + [0.05, 0.02, 0.62])


def mailbox(b):
    """Briefkasten am Wegbeginn: schiefer Pfosten, roter Kasten mit Dach, Messingfähnchen, ein Brief schaut heraus."""
    c = site("post")
    b.push(c, yaw=0.5)
    b.solid = True
    b.tube([(0, 0, -0.3), (0.03, 0, 0.6), (0.0, 0, 1.15)], [0.075, 0.065, 0.06], 6, WOOD0, WOOD1)
    b.box((0, 0, 1.33), (0.56, 0.34, 0.34), CLOTH_A * 0.95, CLOTH)
    b.solid = False
    b.box((0, 0, 1.53), (0.66, 0.44, 0.07), WOOD0 * 1.3)
    b.box((0.29, 0, 1.33), (0.02, 0.22, 0.05), lin("#40241a"), CLOTH)       # Schlitz
    b.add([(0.30, -0.09, 1.31), (0.44, -0.09, 1.29), (0.44, 0.09, 1.29), (0.30, 0.09, 1.31)], [(0, 1, 2, 3)], [np.append(CLOTH_B, CLOTH)] * 4)
    b.box((-0.05, 0.19, 1.52), (0.03, 0.03, 0.30), BRASS0, METAL)
    b.add([(-0.05, 0.21, 1.66), (-0.05, 0.21, 1.50), (0.14, 0.21, 1.58)], [(0, 1, 2)], [np.append(lin("#ffd23a"), CLOTH)] * 3)
    b.pop()


def sprout(b, at, size, rng):
    """Büschel aus drei Blättern (Gemüse)."""
    for k in range(3):
        q = rng.uniform(0, 2 * np.pi)
        d = np.array([np.cos(q), np.sin(q), 0.0])
        b.add([at - d * 0.03 * size, at + d * 0.03 * size + [0, 0, 0.02], at + d * 0.24 * size + [0, 0, 0.30 * size]], [(0, 1, 2)],
              [np.append(LEAFY * 0.7, CLOTH)] * 2 + [np.append(LEAFY * 1.25, CLOTH)])


def garden(b):
    """Gemüsegarten: Zaun aus Latten, drei Beete mit Pflänzchen, Kürbisse, Vogelscheuche mit Hut, Gießkanne."""
    rng = np.random.default_rng(8)
    b.solid = True
    corners = [site("garten", sx * 2.0, sy * 1.6) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i, p in enumerate(corners):
        q = corners[(i + 1) % 4]
        if i == 0:                                                         # vorn bleibt eine Lücke als Eingang
            q = p + (q - p) * 0.32
        for t in np.linspace(0, 1, 5 if i else 2):
            at = p + (q - p) * t
            at[2] = plan.height(at[0], at[1])
            b.box(at + [0, 0, 0.36 + 0.04 * rng.uniform(-1, 1)], (0.09, 0.09, 0.80), WOOD2 * rng.uniform(0.8, 1.0), yaw=rng.uniform(0, 1))
        b.tube([p + [0, 0, 0.55], q + [0, 0, 0.55]], [0.03, 0.03], 4, WOOD1, WOOD1)
    b.solid = False
    for row in (-0.9, 0.0, 0.9):
        mid = site("garten", 0.1, row)
        b.tube([mid + [-1.5, 0, 0.0], mid + [-1.2, 0, 0.07], mid + [1.2, 0, 0.07], mid + [1.5, 0, 0.0]], [0.05, 0.3, 0.3, 0.05], 6, SOIL * 1.5, SOIL * rng.uniform(1.7, 2.1))      # aufgehäufeltes Beet
        for t in np.linspace(-1.25, 1.25, 6):
            sprout(b, mid + [t, rng.uniform(-0.08, 0.08), 0.22], rng.uniform(1.2, 1.9), rng)
    for dx, dy, r in ((-1.4, -0.45, 0.24), (-1.15, 0.5, 0.18), (1.5, 0.45, 0.28)):
        at = site("garten", dx, dy)
        b.lathe([(0.0, 0.0), (r * 0.8, 0.02), (r, r * 0.55), (r * 0.75, r * 1.05), (0.0, r * 1.1)], 8, PUMPKIN * 0.75, PUMPKIN * 1.15, CLOTH, at, 0.1, dx)
        b.tube([at + [0, 0, r * 1.05], at + [0.03, 0.02, r * 1.3]], [0.03, 0.02], 4, LEAFY * 0.6, LEAFY)
    s = site("garten", 1.2, -0.9)                                           # Vogelscheuche
    b.solid = True
    b.tube([s - [0, 0, 0.3], s + [0.04, 0, 1.0], s + [0, 0, 1.95]], [0.06, 0.055, 0.05], 5, WOOD0, WOOD1)
    b.solid = False
    b.tube([s + [-0.75, 0, 1.45], s + [0.75, 0, 1.52]], [0.045, 0.04], 5, WOOD0, WOOD1)
    b.lathe([(0.36, 0.9), (0.30, 1.2), (0.24, 1.5), (0.12, 1.62)], 8, STRIPES[0] * 0.75, STRIPES[0], CLOTH, s, 0.12, 1.0)      # Kittel, unten ausgefranst
    for side in (-1, 1):
        b.tube([s + [side * 0.2, 0, 1.5], s + [side * 0.72, 0, 1.47 + 0.035 * side]], [0.11, 0.09], 5, STRIPES[0] * 0.8, STRIPES[0] * 0.95)
        b.add([s + [side * 0.72, -0.06, 1.42], s + [side * 0.72, 0.06, 1.42], s + [side * 0.95, 0.0, 1.30]], [(0, 1, 2)], [np.append(lin("#e9d27a"), CLOTH)] * 3)      # Strohhand
    orte.ball(b, s + [0, 0, 1.86], 0.24, lin("#d9bd7a"), lin("#f3e2a8"), 5, 8, 0.05, 2.0, CLOTH, 1.0)
    b.lathe([(0.0, 0.34), (0.2, 0.2), (0.21, 0.08), (0.42, 0.02), (0.42, 0.0)], 9, lin("#7a5a2a"), lin("#c9a05a"), CLOTH, s + [0, 0, 1.92])
    w = site("garten", -0.6, -1.25)                                         # Gießkanne
    b.lathe([(0.0, 0.0), (0.13, 0.0), (0.15, 0.26), (0.11, 0.28)], 7, lin("#2f8f8a"), lin("#7fd3c8"), METAL, w)
    b.tube([w + [0.12, 0, 0.1], w + [0.36, 0, 0.3]], [0.03, 0.02], 4, lin("#2f8f8a"), lin("#7fd3c8"))


def laundry(b):
    """Wäscheleine zwischen zwei Stangen: Hemd, Hose, Socken, Tuch; darunter ein Korb."""
    p, q = site("leine", -1.5, -0.2, 1.9), site("leine", 1.5, 0.2, 2.0)
    b.solid = True
    for top in (p, q):
        b.tube([top - [0, 0, top[2] - plan.height(top[0], top[1]) + 0.3], top + [0, 0, 0.1]], [0.07, 0.05], 5, WOOD0, WOOD1)
    b.solid = False
    line = lambda t: p + (q - p) * t - np.array([0, 0, 0.22 * np.sin(np.pi * t)])
    b.tube([line(t) for t in np.linspace(0, 1, 9)], [0.012] * 9, 3, ROPE, ROPE)
    side = (q - p) / np.linalg.norm(q - p)
    for t, w, h, col in ((0.16, 0.46, 0.55, STRIPES[0]), (0.34, 0.30, 0.70, STRIPES[2]), (0.50, 0.13, 0.30, STRIPES[1]), (0.58, 0.13, 0.28, STRIPES[1]), (0.78, 0.56, 0.62, STRIPES[3])):
        top = line(t)
        b.add([top - side * w / 2, top + side * w / 2, top + side * w * 0.46 + [0.05, 0.06, -h], top - side * w * 0.46 + [0.05, 0.06, -h]], [(0, 1, 2, 3)],
              [np.append(col, CLOTH)] * 2 + [np.append(col * 0.78, CLOTH)] * 2)
    b.lathe([(0.0, 0.0), (0.26, 0.0), (0.32, 0.24), (0.30, 0.26)], 8, lin("#8a6a3a"), lin("#d9b574"), 0.0, site("leine", 0.2, -0.8))


def workbench(b):
    """Werkbank am Weg: Tisch, Werkzeugkiste, zwei Messingräder, Hammer, Bauplan."""
    c = site("werkbank")
    b.push(c, yaw=2.3)
    b.solid = True
    b.box((0, 0, 0.82), (1.7, 0.75, 0.09), WOOD2)
    for sx in (-0.72, 0.72):
        for sy in (-0.28, 0.28):
            b.box((sx, sy, 0.40), (0.09, 0.09, 0.80), WOOD1)
    b.box((0, 0, 0.22), (1.5, 0.6, 0.05), WOOD1 * 0.9)
    b.box((-0.5, 0.05, 0.99), (0.46, 0.26, 0.24), CLOTH_A * 0.8, CLOTH)
    b.solid = False
    b.add([(0.05, -0.25, 0.875), (0.62, -0.28, 0.875), (0.64, 0.16, 0.875), (0.07, 0.19, 0.875)], [(0, 1, 2, 3)], [np.append(lin("#e9f1f7"), CLOTH)] * 4)      # Bauplan
    b.tube([(0.2, 0.25, 0.9), (0.52, 0.3, 0.9)], [0.022, 0.022], 4, WOOD0, WOOD1)                                                                       # Hammer
    b.box((0.55, 0.305, 0.9), (0.09, 0.2, 0.09), IRON, METAL)
    for x, r, lean in ((1.05, 0.42, 0.35), (-1.1, 0.30, -0.4)):                # Räder lehnen an der Bank
        b.push((x, 0.15, r * 0.95), pitch=np.pi / 2 + lean * 0.3, yaw=lean)
        b.cog(r, 9, r * 0.22, BRASS0, BRASS1, spokes=4)
        b.pop()
    b.pop()


def rest(b):
    """Rastplatz am Teich: Bank aus zwei Klötzen und einem Brett, Picknickdecke mit Korb, Laterne."""
    c = site("rast")
    b.push(c, yaw=0.9)
    b.solid = True
    for sx in (-0.6, 0.6):
        b.tube([(sx, 0, -0.1), (sx, 0, 0.36)], [0.17, 0.16], 7, WOOD0, WOOD1)
    b.box((0, 0, 0.42), (1.75, 0.42, 0.09), WOOD2)
    b.solid = False
    b.pop()
    d = site("rast", 0.9, -1.0, 0.05)
    grid = [[d + [0.36 * (i - 1.5), 0.36 * (j - 1.5), 0.02 * np.sin(i * 2.0 + j)] for j in range(4)] for i in range(4)]
    for i in range(3):
        for j in range(3):
            col = CLOTH_A if (i + j) % 2 else CLOTH_B
            b.add([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], [(0, 1, 2, 3)], [np.append(col, CLOTH)] * 4)
    b.lathe([(0.0, 0.0), (0.17, 0.0), (0.21, 0.18), (0.19, 0.2)], 7, lin("#8a6a3a"), lin("#d9b574"), 0.0, d + [0.15, 0.1, 0.02])
    b.push(site("rast", -1.1, 0.9), yaw=2.6)
    b.solid = True
    dinge.lantern(b)
    b.solid = False
    b.pop()


def cart(b):
    """Handkarren mit zwei Rädern, beladen mit Kiste, Fass und einem Zahnrad."""
    c = site("karren", up=0.42)
    b.push(c, yaw=1.1, pitch=0.12)
    b.solid = True
    b.box((0, 0, 0.0), (1.5, 0.9, 0.08), WOOD2)
    for sy in (-0.45, 0.45):
        b.box((0, sy, 0.17), (1.5, 0.06, 0.28), WOOD1)
        b.push((0.05, sy * 1.2, -0.04), roll=np.pi / 2)
        b.lathe([(0.0, -0.04), (0.40, -0.04), (0.40, 0.04), (0.0, 0.04)], 10, WOOD0, WOOD1)
        b.pop()
    b.box((-0.75, 0, 0.17), (0.06, 0.9, 0.28), WOOD1)
    for sy in (-0.36, 0.36):
        b.tube([(0.7, sy, 0.02), (1.45, sy, -0.02)], [0.035, 0.03], 4, WOOD0, WOOD1)
    orte.crate(b, (-0.38, 0.1, 0.32), 0.52, 0.2)
    orte.barrel(b, (0.3, -0.08, 0.04))
    b.solid = False
    b.push((0.2, 0.36, 0.36), pitch=1.2)
    b.cog(0.3, 8, 0.07, BRASS0, BRASS1, spokes=4)
    b.pop()
    b.pop()


def fishing(b):
    """Angelplatz am Kopf des Stegs: Angel lehnt am Geländer, Schnur ins Wasser, Eimer mit Fisch."""
    a, c = np.array(plan.JETTY_A), np.array(plan.JETTY_B)
    along = (c - a) / np.linalg.norm(c - a)
    foot = np.array([c[0] + along[0] * 1.9 + along[1] * 0.75, c[1] + along[1] * 1.9 - along[0] * 0.75, plan.DECK + 0.05])
    tip = foot + [along[0] * 1.9, along[1] * 1.9, 1.75]
    b.tube([foot, foot + (tip - foot) * 0.5 + [0, 0, 0.12], tip], [0.03, 0.02, 0.01], 4, WOOD1, WOOD2)
    b.tube([tip, tip + [along[0] * 0.25, along[1] * 0.25, -2.35]], [0.006, 0.006], 3, CLOTH_B, CLOTH_B)
    b.lathe([(0.0, 0.0), (0.07, 0.03), (0.0, 0.14)], 6, CLOTH_A, CLOTH_B, CLOTH, tip + [along[0] * 0.25, along[1] * 0.25, -2.4])              # Schwimmer
    pail = foot + [-along[1] * 0.55 - along[0] * 0.3, along[0] * 0.55 - along[1] * 0.3, 0.0]
    b.lathe([(0.0, 0.0), (0.15, 0.0), (0.19, 0.30), (0.17, 0.30)], 8, lin("#6a7480"), lin("#c2ccd6"), METAL, pail)
    b.add([pail + [-0.1, 0, 0.30], pail + [0.02, 0.03, 0.44], pail + [0.12, 0, 0.31], pail + [0.02, -0.03, 0.26]], [(0, 1, 2, 3)], [np.append(lin("#6fc3d9"), CLOTH)] * 4)


def lookout(b):
    """Aussichtsbank mit Fernrohr auf der Turmspitze."""
    q = np.radians(205.0)
    c = np.array([plan.TOWER[0] + 4.6 * np.cos(q), plan.TOWER[1] + 4.6 * np.sin(q), plan.TOWER_TOP + 0.05])
    b.push(c, yaw=q + np.pi / 2)
    b.solid = True
    b.box((0, 0, 0.42), (1.5, 0.4, 0.08), WOOD2)
    b.box((0, 0.2, 0.75), (1.5, 0.07, 0.34), WOOD1)
    for sx in (-0.6, 0.6):
        b.box((sx, 0, 0.2), (0.09, 0.36, 0.42), WOOD0 * 1.3)
        b.box((sx, 0.2, 0.55), (0.07, 0.07, 0.75), WOOD0 * 1.3)
    b.pop()
    t = c + [1.7 * np.cos(q) - 0.9 * np.sin(q), 1.7 * np.sin(q) + 0.9 * np.cos(q), 0.0]
    for k in (0.4, 2.5, 4.6):
        b.tube([t + [0.4 * np.cos(k), 0.4 * np.sin(k), 0.0], t + [0, 0, 1.25]], [0.03, 0.025], 4, WOOD0, WOOD1)
    b.solid = False
    aim = np.array([np.cos(q), np.sin(q), -0.12])
    b.tube([t + [0, 0, 1.3] - aim * 0.45, t + [0, 0, 1.3] + aim * 0.15, t + [0, 0, 1.3] + aim * 0.55], [0.06, 0.075, 0.09], 7, BRASS0, BRASS1)


def lanterns(b):
    """Laternen am Weg: abwechselnd links und rechts, etwa alle 13 m."""
    line, dirs = polyline(plan.PATH_LOW, 13.0)
    b.solid = True
    for i, ((x, y), d) in enumerate(list(zip(line, dirs))[1:]):
        side = 1 if i % 2 else -1
        at = (x - d[1] * side * 2.1, y + d[0] * side * 2.1)
        if float(plan.places(np.array([at[0]]), np.array([at[1]]))[0]) < 0.6:
            continue
        b.push((at[0], at[1], plan.height(*at)), yaw=np.arctan2(d[1], d[0]) + (np.pi / 2 if side < 0 else -np.pi / 2))
        dinge.lantern(b)
        b.pop()
    b.solid = False


def wheel_spot():
    """Ort und Blickrichtung des Wasserrads: östlich neben dem Wasserfall, über dem Teich."""
    return np.array([plan.FALL[0] + 1.75, plan.FALL[1] - 1.55, plan.T1 + 1.02]), 0.0


def wheel_frame(b):
    """Gestell des Wasserrads: zwei Böcke mit der Achse, eine Rinne führt das Wasser vom Fall aufs Rad."""
    c, _yaw = wheel_spot()
    b.solid = True
    for sx in (-0.62, 0.62):
        for sy in (-0.7, 0.7):
            foot = np.array([c[0] + sx, c[1] + sy, 0.0])
            foot[2] = plan.height(foot[0], foot[1]) - 0.3
            b.tube([foot, c + [sx, 0, 0.08]], [0.07, 0.06], 5, WOOD0, WOOD1)
    b.tube([c - [0.8, 0, 0], c + [0.8, 0, 0]], [0.07, 0.07], 6, WOOD0 * 0.8, WOOD1)
    b.solid = False
    b.box(c + [-0.05, 1.1, 1.28], (0.5, 1.5, 0.05), WOOD1 * 0.9)             # Rinne
    for sx in (-0.25, 0.25):
        b.box(c + [-0.05 + sx, 1.1, 1.37], (0.05, 1.5, 0.2), WOOD1)


def wheel():
    """Das Wasserrad als eigenes Netz (dreht sich): (Name, Netz, Ort, Drehung)."""
    b = dinge.Build()
    c, _yaw = wheel_spot()
    for side in (-0.24, 0.24):
        b.lathe([(0.92, side - 0.03), (1.06, side - 0.03), (1.06, side + 0.03), (0.92, side + 0.03), (0.92, side - 0.03)], 16, WOOD0, WOOD1)
        for s in range(4):
            b.push((0, 0, side), yaw=np.pi / 4 * s)
            b.box((0, 0, 0), (1.9, 0.09, 0.05), WOOD1)
            b.pop()
    for s in range(12):                                                    # Schaufeln
        b.push(yaw=2 * np.pi * s / 12)
        b.box((1.08, 0, 0), (0.30, 0.05, 0.56), WOOD2 * 0.9, yaw=0.5)
        b.pop()
    b.lathe([(0.0, -0.36), (0.13, -0.36), (0.13, 0.36), (0.0, 0.36)], 8, WOOD0, WOOD1)
    return ("Wasserrad1", b.data(), tuple(c), (0.0, np.pi / 2, 0.0))


def gate_banner(b):
    """Wimpelkette über dem Felstor: von einer Stange auf dem einen Felsen zur Stange auf dem anderen."""
    tops = []
    for x, y, _r, _rise, _seed in plan.GATES[:2]:
        foot = np.array([x, y, plan.height(x, y)])
        b.solid = True
        b.tube([foot - [0, 0, 0.3], foot + [0.04, 0, 0.8], foot + [0, 0, 1.6]], [0.08, 0.07, 0.05], 5, WOOD0, WOOD1)
        b.solid = False
        b.lathe([(0.0, 0.0), (0.11, 0.04), (0.07, 0.16), (0.0, 0.22)], 6, BRASS0, BRASS1, METAL, foot + [0, 0, 1.58])
        tops.append(foot + [0, 0, 1.5])
    orte.bunting(b, tops[0], tops[1], 0.16)


def build(b):
    """Alle Szenen in das feste Netz b setzen."""
    for make in (campfire, hammock, mailbox, garden, laundry, workbench, rest, cart, fishing, lookout, lanterns, wheel_frame, gate_banner):
        make(b)
