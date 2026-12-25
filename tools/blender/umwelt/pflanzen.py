"""Pflanzen der Landschaft als kleine Netze (numpy): Grasbüschel, Blumen, Farne, Großblattpflanzen, Schilf, Ranken, Seerosen, Palmen.
Jede Pflanze ist ein Dict name -> (Punkte, Dreiecke/Vierecke, Farben RGBA). Die Farbe ist gemalt (unten dunkel, zur Spitze hell und
gelblich); im vierten Kanal steht, wie stark der Wind den Punkt bewegt (0 am Fuß .. 1 an der Spitze). Achsen: z oben, Fuß im Ursprung."""
import numpy as np


def lin(h):
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


class Shape:
    """Sammelt Punkte, Flächen und Farben eines Netzes."""

    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def add(self, v, f, c):
        n = len(self.v)
        self.v += [tuple(p) for p in v]
        self.f += [tuple(int(i) + n for i in q) for q in f]
        self.c += [tuple(q) for q in c]

    def data(self):
        return np.array(self.v, np.float32), self.f, np.array(self.c, np.float32)

    def blade(self, base, yaw, length, width, lean0, lean1, seg, col0, col1, taper=0.75, fold=0.0, wave=0.0, wind=1.0, twist=0.0, round_tip=0.0, saw=0.0):
        """Ein Halm oder Blatt: wächst am Fuß fast senkrecht (lean0, Grad von der Senkrechten) und neigt sich bis zur Spitze auf lean1.
        fold knickt es längs der Mittelrippe (V-Form), wave wellt den Rand, saw zackt ihn (Farnwedel), round_tip macht aus der
        Spitze ein rundes Blattende."""
        t = np.linspace(0, 1, seg + 1)
        ang = np.radians(lean0 + (lean1 - lean0) * t ** 1.3)
        step_len = length / seg
        out = np.concatenate([[0], np.cumsum(np.sin(ang[:-1]) * step_len)])
        up = np.concatenate([[0], np.cumsum(np.cos(ang[:-1]) * step_len)])
        if round_tip:
            w = width * np.sin(np.pi * np.clip(t * (1 - 0.5 * round_tip) + 0.5 * round_tip * t * t, 0, 1) ** 0.75) ** 0.6 * (1 - 0.15 * t)
            w[0] = width * 0.12
        else:
            w = width * (1 - t ** 1.6 * taper) * (0.55 + 0.45 * np.minimum(t * 5, 1))
        if saw:
            w = w * (1 - saw * (np.arange(seg + 1) % 2))
        w[-1] = max(w[-1] * 0.15, 0.002)
        cy, sy = np.cos(yaw), np.sin(yaw)
        side = np.array([-sy, cy, 0.0])
        ahead = np.array([cy, sy, 0.0])
        pts, cols = [], []
        for i in range(seg + 1):
            centre = np.array(base) + ahead * out[i] + np.array([0, 0, up[i]])
            lift = fold * w[i]                                 # Ränder höher als die Mittelrippe
            wob = wave * np.sin(i * 2.4 + yaw * 3) * w[i]
            tw = twist * t[i]
            s2 = side * np.cos(tw) + np.array([0, 0, 1]) * np.sin(tw)
            col = col0 + (col1 - col0) * t[i] ** 0.8
            if fold:
                pts += [centre - s2 * w[i] + [0, 0, lift + wob], centre, centre + s2 * w[i] + [0, 0, lift - wob]]
                cols += [np.append(col * 1.06, t[i] ** 1.5 * wind), np.append(col * 0.82, t[i] ** 1.5 * wind), np.append(col * 1.06, t[i] ** 1.5 * wind)]
            else:
                pts += [centre - s2 * w[i], centre + s2 * w[i]]
                cols += [np.append(col, t[i] ** 1.5 * wind)] * 2
        k = 3 if fold else 2
        faces = []
        for i in range(seg):
            for j in range(k - 1):
                a = i * k + j
                faces.append((a, a + 1, a + k + 1, a + k))
        self.add(pts, faces, cols)
        return np.array(base) + ahead * out[-1] + np.array([0, 0, up[-1]])

    def disc(self, centre, r, n, col, normal_up=True, wind=0.0, cup=0.0, rim_col=None):
        """Scheibe (Blütenmitte, Seerosenblatt); cup wölbt den Rand hoch."""
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)
        pts = [np.array(centre)] + [np.array(centre) + [r * np.cos(q), r * np.sin(q), cup * r] for q in a]
        cols = [np.append(col, wind)] + [np.append(col if rim_col is None else rim_col, wind)] * n
        self.add(pts, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], cols)

    def tube(self, line, radii, sides, col0, col1, wind=0.0):
        """Schlauch entlang einer Punktfolge (Stängel, Stamm)."""
        line = np.array(line, float)
        pts, cols = [], []
        for i, p in enumerate(line):
            d = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
            d /= np.linalg.norm(d)
            x = np.cross(d, [0, 1, 0.01])
            x /= np.linalg.norm(x)
            y = np.cross(d, x)
            t = i / (len(line) - 1)
            for s in range(sides):
                q = 2 * np.pi * s / sides
                pts.append(p + (x * np.cos(q) + y * np.sin(q)) * radii[i])
                shade = 0.82 + 0.18 * np.cos(q - 0.8)
                cols.append(np.append((col0 + (col1 - col0) * t) * shade, t * wind))
        faces = [(i * sides + s, i * sides + (s + 1) % sides, (i + 1) * sides + (s + 1) % sides, (i + 1) * sides + s) for i in range(len(line) - 1) for s in range(sides)]
        self.add(pts, faces, cols)


GREEN0, GREEN1, GREEN2 = lin("#2f6a1b"), lin("#6fae28"), lin("#c6e25a")      # Fuß, Mitte, sonnige Spitze
LEAF0, LEAF1 = lin("#2a6a26"), lin("#8ccb3a")


def grass_tuft(seed, blades=9, seg=4, height=0.50, light=False):
    rng, s = np.random.default_rng(seed), Shape()
    for i in range(blades):
        yaw = 2 * np.pi * i / blades + rng.uniform(-0.4, 0.4)
        r = rng.uniform(0.0, 0.07)
        tip = GREEN1 + (GREEN2 - GREEN1) * rng.uniform(0.2, 1.0)
        s.blade((r * np.cos(yaw), r * np.sin(yaw), -0.03), yaw, height * rng.uniform(0.6, 1.15), 0.034 if light else 0.028, rng.uniform(2, 14), rng.uniform(30, 75),
                seg, GREEN0, tip, taper=0.9)
    return s.data()


def tall_grass(seed, blades=8, seg=5):
    rng, s = np.random.default_rng(seed), Shape()
    for i in range(blades):
        yaw = rng.uniform(0, 2 * np.pi)
        s.blade((rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), -0.03), yaw, rng.uniform(0.7, 1.15), 0.022, rng.uniform(2, 10), rng.uniform(25, 60), seg,
                lin("#587a22"), lin("#d9d776"), taper=0.92)
    return s.data()


def flower(seed, petal, heart, stems=3, petals=9, seg=3):
    """Blumenstaude: ein paar Stängel mit Blättchen und je einer Blüte aus Blütenblättern um ein gewölbtes Herz."""
    rng, s = np.random.default_rng(seed), Shape()
    for k in range(stems):
        yaw = rng.uniform(0, 2 * np.pi)
        h = rng.uniform(0.28, 0.50)
        top = s.blade((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -0.02), yaw, h, 0.010, rng.uniform(0, 10), rng.uniform(10, 28), seg, GREEN0, GREEN1, taper=0.2)
        for side in (0.9, -1.1)[:1 if stems == 1 else 2]:
            s.blade((0.02 * np.cos(yaw), 0.02 * np.sin(yaw), h * 0.25), yaw + side * 1.3, 0.16, 0.030, 35, 80, 3, GREEN0, GREEN2, round_tip=0.6, fold=0.0 if stems == 1 else 0.25)
        size = rng.uniform(0.07, 0.10)
        tilt = rng.uniform(0.15, 0.5)
        for j in range(petals):
            a = 2 * np.pi * j / petals
            base = top + np.array([0, 0, 0.004])
            s.blade(base, a, size, size * 0.30, 62 - 30 * tilt, 86, 3, petal * 0.86, petal, round_tip=0.8, wind=0.0)
            s.c[-12:] = [tuple(np.append(np.array(c[:3]), 1.0)) for c in s.c[-12:]]          # die Blüte geht mit der Stängelspitze
        s.disc(top + np.array([0, 0, 0.012]), size * 0.30, 7, heart, wind=1.0, cup=-0.25, rim_col=heart * 0.8)
    return s.data()


def fern(seed, fronds=15, seg=9):
    rng, s = np.random.default_rng(seed), Shape()
    for i in range(fronds):
        ring = i % 3
        yaw = 2 * np.pi * i / fronds + rng.uniform(-0.25, 0.25)
        s.blade((0.05 * np.cos(yaw), 0.05 * np.sin(yaw), -0.04), yaw, rng.uniform(0.75, 1.15) * (1.0, 0.85, 0.6)[ring], 0.13, (20, 8, 2)[ring] + rng.uniform(0, 8),
                (105, 80, 50)[ring] + rng.uniform(-10, 10), seg, LEAF0 * 0.9, LEAF1 * rng.uniform(0.9, 1.15), taper=0.85, fold=0.22, saw=0.38, wind=0.6)
    return s.data()


def big_leaf(seed, leaves=6, seg=8):
    rng, s = np.random.default_rng(seed), Shape()
    for i in range(leaves):
        yaw = 2 * np.pi * i / leaves + rng.uniform(-0.3, 0.3)
        stalk = rng.uniform(0.25, 0.55)
        tip = s.blade((0.04 * np.cos(yaw), 0.04 * np.sin(yaw), -0.04), yaw, stalk, 0.022, rng.uniform(2, 12), rng.uniform(15, 30), 3, LEAF0, LEAF0 * 1.2, taper=0.1, wind=0.3)
        s.blade(tip - np.array([0, 0, 0.0]), yaw, rng.uniform(0.85, 1.3), rng.uniform(0.22, 0.30), rng.uniform(15, 30), rng.uniform(70, 115), seg, lin("#256b2a"), lin("#7fc43c"),
                round_tip=0.35, fold=0.30, wave=0.10, wind=0.7)
    return s.data()


def reeds(seed, blades=7, cattails=3):
    rng, s = np.random.default_rng(seed), Shape()
    for i in range(blades):
        yaw = rng.uniform(0, 2 * np.pi)
        s.blade((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), -0.08), yaw, rng.uniform(1.2, 1.9), 0.030, rng.uniform(1, 7), rng.uniform(12, 40), 6, lin("#356f24"),
                lin("#a9cf58"), taper=0.9, wind=0.8)
    for i in range(cattails):
        x, y, h = rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(1.4, 2.0)
        bend = rng.uniform(-0.12, 0.12)
        line = [(x + bend * t * t, y, -0.08 + h * t) for t in np.linspace(0, 1, 5)]
        s.tube(line, [0.012] * 5, 4, lin("#4d7a28"), lin("#8aa83e"), wind=1.0)
        top = np.array(line[-1])
        s.tube([top - [0, 0, 0.30], top - [0, 0, 0.26], top - [0, 0, 0.06], top - [0, 0, 0.02]], [0.012, 0.038, 0.038, 0.012], 6, lin("#6b3d1c"), lin("#9a5c2a"), wind=0.0)
        s.c[-24:] = [tuple(np.append(np.array(c[:3]), 1.0)) for c in s.c[-24:]]
    return s.data()


def vine(seed, length=1.3, leaves=9):
    """Ranke, die von einer Kante herabhängt (wächst nach unten, Ursprung oben)."""
    rng, s = np.random.default_rng(seed), Shape()
    n = 4 if leaves < 5 else 7
    line = [(0.05 * np.sin(t * 5 + seed), 0.06 * t + 0.03 * np.cos(t * 4), -length * t) for t in np.linspace(0, 1, n)]
    s.tube(line, [0.014 if leaves >= 5 else 0.02] * n, 3, lin("#3d6b22"), lin("#5d8f2c"))
    s.c[-3 * n:] = [tuple(np.append(np.array(c[:3]), i // 3 / (n - 1.0))) for i, c in enumerate(s.c[-3 * n:])]      # unten schwingt die Ranke am stärksten
    for i in range(leaves):
        t = (i + 0.5) / leaves
        p = np.array([0.05 * np.sin(t * 5 + seed), 0.06 * t, -length * t])
        big = leaves < 5                                                  # sparsame Fassung: wenige, größere, flache Blätter
        s.blade(p, rng.uniform(0, 2 * np.pi), rng.uniform(0.10, 0.17) * (1.6 if big else 1.0), 0.08 if big else 0.05, 60, 120, 3, LEAF0, LEAF1 * rng.uniform(0.9, 1.2), round_tip=0.7,
                fold=0.0 if big else 0.2, wind=0.0)
        k = 8 if big else 12
        s.c[-k:] = [tuple(np.append(np.array(c[:3]), t)) for c in s.c[-k:]]
    return s.data()


def water_lily(seed, pads=3, light=False):
    rng, s = np.random.default_rng(seed), Shape()
    for i in range(pads):
        a = 2 * np.pi * i / pads + rng.uniform(-0.4, 0.4)
        r, d = rng.uniform(0.22, 0.34), rng.uniform(0.25, 0.5)
        c = np.array([d * np.cos(a), d * np.sin(a), 0.012 + 0.004 * i])
        cut = rng.uniform(0, 2 * np.pi)                                  # Kerbe des Blatts
        ang = cut + np.linspace(0.22, 2 * np.pi - 0.22, 11)
        pts = [c] + [c + [r * np.cos(q), r * np.sin(q), 0.01] for q in ang]
        s.add(pts, [(0, 1 + k, 2 + k) for k in range(10)], [np.append(lin("#2f8a3a"), 0)] + [np.append(lin("#63b548"), 0)] * 11)
    for ring, (n, lean, size) in enumerate(((7, 68, 0.13), (6, 40, 0.11), (4, 15, 0.08))[:1 if light else 3]):
        for j in range(n):
            s.blade((0, 0, 0.03), 2 * np.pi * (j + 0.5 * ring) / n, size, size * 0.42, lean - 25, lean, 3, lin("#f08fb4"), lin("#ffd7e6"), round_tip=0.5, fold=0.3, wind=0.0)
    s.disc((0, 0, 0.07), 0.03, 6, lin("#ffcf3a"))
    return s.data()


def palm(seed, height=6.2, fronds=11, lean=0.18, simple=False, leaf_step=1):
    """Palme. simple = Wedel als ein gezacktes Blatt statt Rippe mit Fiederblättern; leaf_step > 1 = sparsame Fassung mit
    weniger, dafür breiteren Fiederblättern und einfachem Stamm."""
    lite = simple or leaf_step > 1
    rng, s = np.random.default_rng(seed), Shape()
    n = 8 if lite else 16
    side = rng.uniform(0, 2 * np.pi)
    line, radii = [], []
    for i in range(n + 1):
        t = i / n
        off = lean * height * t ** 1.8
        line.append((off * np.cos(side), off * np.sin(side), -0.3 + (height + 0.3) * t))
        radii.append((0.37 - 0.20 * t) * (1 + 0.12 * (i % 2)) * (1.45 if i == 0 else 1))      # Ringe am Stamm
    sides = 6 if lite else 9
    s.tube(line, radii, sides, lin("#8b6a3a"), lin("#b9995a"), wind=0.15)
    for k in range(len(s.c) - (n + 1) * sides, len(s.c)):                    # Ringe am Stamm: jeder zweite dunkler
        ring = (k - (len(s.c) - (n + 1) * sides)) // sides
        if ring % 2:
            s.c[k] = tuple(np.append(np.array(s.c[k][:3]) * 0.66, s.c[k][3]))
    top = np.array(line[-1])
    for i in range(fronds):
        yaw = 2 * np.pi * i / fronds + rng.uniform(-0.2, 0.2)
        droop = rng.uniform(95, 135) if i % 3 else rng.uniform(60, 85)
        length = rng.uniform(2.6, 3.4)
        if simple:
            s.blade(top, yaw, length, 0.52, rng.uniform(25, 45), droop, 8, lin("#2f7a2a"), lin("#9fd044") * rng.uniform(0.9, 1.1), taper=0.9, fold=0.28, saw=0.55, wind=0.6)
            continue
        seg = 9
        t = np.linspace(0, 1, seg + 1)
        ang = np.radians(rng.uniform(25, 45) + (droop - 35) * t ** 1.4)
        out = np.concatenate([[0], np.cumsum(np.sin(ang[:-1]) * length / seg)])
        up = np.concatenate([[0], np.cumsum(np.cos(ang[:-1]) * length / seg)])
        rib = [top + [np.cos(yaw) * out[k], np.sin(yaw) * out[k], up[k]] for k in range(seg + 1)]
        s.tube(rib, [0.035 * (1 - 0.8 * q) for q in t], 3, lin("#5f8a2a"), lin("#9cc247"), wind=0.0)
        s.c[-3 * (seg + 1):] = [tuple(np.append(np.array(c[:3]), 0.25 + 0.75 * (k // 3) / seg)) for k, c in enumerate(s.c[-3 * (seg + 1):])]
        for k in range(1, seg * 2, leaf_step):                                       # Fiederblätter beidseits der Rippe, hängen leicht
            q = k / (seg * 2)
            p = np.array(rib[k // 2]) * (1 - (k % 2) * 0.5) + np.array(rib[min(k // 2 + 1, seg)]) * ((k % 2) * 0.5)
            for sgn in (1, -1):
                ln = 0.95 * np.sin(np.pi * min(q * 1.15 + 0.08, 1)) ** 0.7 + 0.15
                s.blade(p, yaw + sgn * (1.2 - 0.55 * q), ln * 1.1, 0.15 * (1.7 if leaf_step > 1 else 1.0), 58, 104, 2 if leaf_step > 1 else 3, lin("#2f7a2a"), lin("#9fd044") * rng.uniform(0.9, 1.1), taper=0.9, fold=0.0, wind=0.0)
                s.c[-8:] = [tuple(np.append(np.array(c[:3]), 0.3 + 0.7 * q)) for c in s.c[-8:]]
    for i in range(0 if lite else 4):                                   # Kokosnüsse unter der Krone
        a = side + i * 1.6
        c = top + [0.26 * np.cos(a), 0.26 * np.sin(a), -0.22]
        s.tube([c + [0, 0, 0.17], c + [0, 0, 0.10], c - [0, 0, 0.10], c - [0, 0, 0.17]], [0.02, 0.15, 0.15, 0.02], 7, lin("#5a3a1c"), lin("#7a4f26"))
    return s.data()


def pebble(seed, rings=4, seg=7):
    """Kiesel für den Strand: flacher, kantiger Stein, oben hell."""
    rng, s = np.random.default_rng(seed), Shape()
    base = lin("#a89a86") * rng.uniform(0.85, 1.1)
    pts, cols = [], []
    for i in range(rings + 1):
        lat = np.pi * i / rings
        for j in range(seg):
            k = 1 + rng.uniform(-0.16, 0.16)
            a = 2 * np.pi * j / seg
            pts.append((0.16 * np.sin(lat) * np.cos(a) * k, 0.12 * np.sin(lat) * np.sin(a) * k, 0.03 + 0.085 * np.cos(lat)))
            cols.append(np.append(base * (0.62 + 0.5 * (np.cos(lat) * 0.5 + 0.5)), 0.0))
    s.add(pts, [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(rings) for j in range(seg)], cols)
    return s.data()


def lathe(s, profile, sides, col0, col1, centre=(0, 0, 0), wind=0.0):
    """Drehkörper um die Hochachse aus einem Profil (Radius, Höhe)."""
    prof, w = np.array(profile, float), sides + 1
    pts, cols = [], []
    for i, (r, z) in enumerate(prof):
        for j in range(w):
            q = 2 * np.pi * (j % sides) / sides
            pts.append((centre[0] + r * np.cos(q), centre[1] + r * np.sin(q), centre[2] + z))
            cols.append(np.append((col0 + (col1 - col0) * i / (len(prof) - 1)) * (0.86 + 0.14 * np.cos(q - 0.8)), wind))
    s.add(pts, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(len(prof) - 1) for j in range(sides)], cols)


def mushroom(seed, light=False):
    """Fliegenpilze: dicker heller Stiel, roter Hut mit weißen Punkten; ein großer und zwei kleine."""
    rng, s, sides = np.random.default_rng(seed), Shape(), 6 if light else 10
    for x, y, k in ((0, 0, 1.0), (0.22, 0.12, 0.6), (-0.15, 0.2, 0.45))[:1 if light else 3]:
        lathe(s, [(0.06 * k, -0.03), (0.045 * k, 0.17 * k), (0.0, 0.18 * k)], sides, lin("#e6d8ba"), lin("#fff6e2"), (x, y, 0))
        lathe(s, [(0.045 * k, 0.13 * k), (0.21 * k, 0.14 * k), (0.20 * k, 0.21 * k), (0.14 * k, 0.31 * k), (0.0, 0.36 * k)], sides, lin("#b3241a"), lin("#f4523a"), (x, y, 0))
        for _ in range(0 if light else 6):
            a, r = rng.uniform(0, 2 * np.pi), rng.uniform(0.04, 0.15) * k
            s.disc((x + r * np.cos(a), y + r * np.sin(a), (0.365 - 1.3 * (r / k) ** 2) * k + 0.004), rng.uniform(0.016, 0.03) * k, 6, lin("#fffaf0"))
    return s.data()


def bush(seed, light=False):
    """Runder Busch: dunkle Laubkuppel mit hellen Blattbüscheln obenauf."""
    rng, s = np.random.default_rng(seed), Shape()
    rings, seg = (3, 6) if light else (5, 9)
    pts, cols, w = [], [], seg + 1
    for i in range(rings + 1):
        lat = 0.62 * np.pi * i / rings
        for j in range(w):
            a = 2 * np.pi * (j % seg) / seg
            k = 0.55 * (1 + 0.16 * np.sin(a * 3 + lat * 2.0) * np.cos(a * 2 - 1.3))
            pts.append((np.sin(lat) * np.cos(a) * k, np.sin(lat) * np.sin(a) * k, np.cos(lat) * k * 0.85 + 0.12))
            cols.append(np.append(lin("#2b6a26") + (lin("#79b838") - lin("#2b6a26")) * (0.5 + 0.5 * np.cos(lat)) ** 0.8, 0.15 * np.cos(lat) ** 2))
    s.add(pts, [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(rings) for j in range(seg)], cols)
    for _ in range(5 if light else 16):
        d = rng.normal(size=3)
        d[2] = abs(d[2]) + 0.25
        d /= np.linalg.norm(d)
        s.blade(d * [0.5, 0.5, 0.42] + [0, 0, 0.12], np.arctan2(d[1], d[0]) + rng.uniform(-0.5, 0.5), rng.uniform(0.26, 0.4), 0.11, 80 - 60 * d[2], 105 - 40 * d[2], 2 if light else 3,
                lin("#35782a"), lin("#a4d24a") * rng.uniform(0.9, 1.2), round_tip=0.6, fold=0.0 if light else 0.18, wind=0.5)
    return s.data()


def starfish(seed):
    """Seestern für den Strand."""
    s, pts, cols = Shape(), [(0, 0, 0.055)], [np.append(lin("#ffb98a"), 0)]
    for i in range(10):
        a, r = 2 * np.pi * i / 10 + seed, 0.26 if i % 2 == 0 else 0.095
        pts.append((r * np.cos(a), r * np.sin(a), 0.012))
        cols.append(np.append(lin("#e85c38") if i % 2 == 0 else lin("#ff9a6a"), 0))
    s.add(pts, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], cols)
    return s.data()


def kit(light=False):
    """Alle Pflanzen: name -> (Punkte, Flächen, Farben). light = sparsame Fassung für Browser und Handy."""
    return {
        "Gras": grass_tuft(1, 4 if light else 9, 2 if light else 4, light=light), "GrasB": grass_tuft(2, 4 if light else 8, 2 if light else 4, 0.38, light=light),
        "Hochgras": tall_grass(3, 5 if light else 8, 3 if light else 5),
        "BlumeWeiss": flower(4, lin("#fffdf2"), lin("#ffc932"), 2 if light else 3, 6 if light else 9, 2 if light else 3),
        "BlumeRosa": flower(5, lin("#ff9cc0"), lin("#ffe07a"), 2 if light else 3, 6 if light else 8, 2 if light else 3),
        "BlumeGelb": flower(6, lin("#ffd83a"), lin("#e07a1a"), 2 if light else 3, 6 if light else 8, 2 if light else 3), "Farn": fern(7, 7 if light else 15, 3 if light else 9),
        "Grossblatt": big_leaf(8, 4 if light else 6, 4 if light else 8), "Schilf": reeds(9, 4 if light else 7, 1 if light else 3), "Ranke": vine(10, 1.3, 3 if light else 9),
        "Seerose": water_lily(11, 2 if light else 3, light), "Kiesel": pebble(14, 2 if light else 5, 5 if light else 9), "KieselB": pebble(15, 2 if light else 4, 5 if light else 8), "Palme": palm(12, 6.4, 6 if light else 11, 0.16, False, 3 if light else 1), "PalmeB": palm(13, 5.2, 6 if light else 10, 0.30, False, 3 if light else 1),
        "Pilz": mushroom(16, light), "Busch": bush(17, light), "Seestern": starfish(18),
    }
