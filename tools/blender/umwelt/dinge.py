"""Requisiten der Grafikprobe als Netze (numpy): Boot, Laterne, Pfosten mit Seil, Messing-Zahnräder am Felsturm, schwebende
Gold-Zahnräder am Weg, Hütte auf dem Turm, Wasserfall, Teich und ferne Inseln. Farbe ist gemalt (Punktfarbe); im vierten Kanal steht,
wie metallisch die Stelle ist (0 = Holz, Stoff, Stein .. 1 = Messing). Achsen wie im Grundriss: x Osten, y Norden, z oben."""
import numpy as np

import probe_plan as plan
from felder import polyline
from pflanzen import Shape, lin

WOOD0, WOOD1, WOOD2 = lin("#5f3511"), lin("#a86a2c"), lin("#d9a25a")
BRASS0, BRASS1 = lin("#9a6a12"), lin("#f0c04a")
GOLD0, GOLD1 = lin("#e09a10"), lin("#ffe066")
ROPE, CLOTH_A, CLOTH_B = lin("#c8a56a"), lin("#e8674a"), lin("#f7ead0")
BOAT, LANTERN = (-5.9, -13.3), (-8.1, -11.9)
STONE, CLOTH, ROOF, METAL = 0.25, 0.5, 0.75, 1.0           # Baustoff im vierten Farbkanal (0 = Holz): liest painted_prop.gdshader
HARD = None                                               # sammelt beim Bauen alles, was als fest markiert ist (Stoßflächen; setzt das Bauskript)
LIGHT = False                                             # sparsame Fassung für Browser und Handy: weniger Seiten und Segmente (setzt das Bauskript)
TOWER_COGS = [(-70.8, 13.2, 1.75, 12, -0.45), (-44.0, 12.9, 1.15, 9, 0.30), (-101.0, 15.6, 0.85, 8, 0.30)]   # Winkel am Turm, Höhe, Radius, Zähne, Abstand zur Wand
ISLANDS = [(-78, 86, 17, 15), (58, 128, 24, 22), (118, 34, 13, 10), (-128, 14, 15, 9), (14, 176, 30, 27), (-34, 120, 9, 13)]


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    cz, sz, cy, sy, cx, sx = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def lean_at(lean, z):
    """Versatz eines schiefen Baus in der Höhe z: wächst nach oben im Bogen (Comic-Schieflage)."""
    z0, tall, dx, dy = lean
    t = np.clip((np.asarray(z, float) - z0) / tall, 0, 1.5) ** 2
    return np.column_stack([dx * t, dy * t, np.zeros(np.size(t))]) if np.ndim(z) else np.array([dx * float(t), dy * float(t), 0.0])


def massiv(v, breit=0.6, dick=0.06):
    """Ist dieses Bauteil etwas, worauf man stehen oder wogegen man laufen kann? Gemessen an seinen Hauptachsen (Lage egal):
    Die zweitgrößte Ausdehnung muss mindestens `breit` sein (sonst ist es ein Seil, eine Stange, ein Pfosten), die kleinste
    mindestens `dick` (sonst ist es Stoff: Fahne, Wimpel, Segel)."""
    v = np.asarray(v, float)
    if len(v) < 4:
        return False
    w = v - v.mean(axis=0)
    _u, _s, vt = np.linalg.svd(w, full_matrices=False)
    e = np.sort(np.ptp(w @ vt.T, axis=0))[::-1]
    return e[1] >= breit and e[2] >= dick


class Build(Shape):
    """Shape mit Lage: push() verschiebt und dreht alles, was danach hinzukommt, bis pop()."""

    def __init__(self):
        super().__init__()
        self.r, self.p, self.stack = np.eye(3), np.zeros(3), []
        self.solid, self.lean = False, None               # solid: was jetzt entsteht, ist auch Stoßfläche; lean: (Fußhöhe, Höhe, dx, dy) eines schiefen Baus
        self.auto = False                                 # auto: Alles Massive wird von selbst fest (siehe massiv) – für Welten, in denen man überall landen kann

    def push(self, pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0):
        self.stack.append((self.r, self.p))
        self.p, self.r = self.p + self.r @ np.array(pos, float), self.r @ rot(yaw, pitch, roll)

    def pop(self):
        self.r, self.p = self.stack.pop()

    def add(self, v, f, c):
        v = np.asarray(v, float) @ self.r.T + self.p
        if self.lean is not None:
            v = v + lean_at(self.lean, v[:, 2])
        Shape.add(self, v, f, c)
        if HARD is not None and self is not HARD and (self.solid or (self.auto and massiv(v))):
            Shape.add(HARD, v, f, c)

    def tube(self, line, radii, sides, col0, col1, wind=0.0):
        super().tube(line, radii, min(sides, 4) if LIGHT else sides, col0, col1, wind)

    def box(self, centre, size, col, metal=0.0, yaw=0.0):
        half, turn = np.array(size) / 2.0, rot(yaw)
        for normal, shade in (((1, 0, 0), 0.86), ((-1, 0, 0), 0.74), ((0, 1, 0), 0.80), ((0, -1, 0), 0.94), ((0, 0, 1), 1.08), ((0, 0, -1), 0.55)):
            n = np.array(normal, float)
            a = np.array([n[1], n[2], n[0]])
            b = np.cross(n, a)
            quad = np.array([n + sa * a + sb * b for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * half
            self.add(quad @ turn.T + centre, [(0, 1, 2, 3)], [np.append(col * shade, metal)] * 4)

    def lathe(self, profile, sides, col0, col1, metal=0.0, centre=(0, 0, 0), wob=0.0, seed=0.0):
        """Drehkörper um die z-Achse aus einem Profil (Radius, Höhe); wob beult ihn unregelmäßig aus."""
        sides = max(5, int(sides * 0.55)) if LIGHT else sides
        prof, w = np.array(profile, float), sides + 1
        pts, cols = [], []
        for i, (r, z) in enumerate(prof):
            for s in range(w):
                q = 2 * np.pi * (s % sides) / sides
                k = 1 + wob * np.sin(q * 3 + seed + z * 0.4) * np.cos(q * 2 - seed * 1.7)
                pts.append((centre[0] + r * k * np.cos(q), centre[1] + r * k * np.sin(q), centre[2] + z))
                cols.append(np.append((col0 + (col1 - col0) * i / (len(prof) - 1)) * (0.84 + 0.16 * np.cos(q - 0.8)), metal))
        self.add(pts, [(i * w + s, i * w + s + 1, (i + 1) * w + s + 1, (i + 1) * w + s) for i in range(len(prof) - 1) for s in range(sides)], cols)

    def cog(self, radius, teeth, thick, col0, col1, metal=1.0, spokes=5, simple=False, open_back=False, full=False):
        """Zahnrad flach in der xy-Ebene (Achse z): Zahnkranz, Speichen, Nabe. simple = spitze Zähne aus je zwei Punkten;
        open_back = sparsam, aber mit richtigen Zähnen: der Kranz ist eine Scheibe in der Mitte der Dicke (von beiden Seiten zu
        sehen, das Material zeichnet beide Seiten), dazu Speichen und eine einfache Nabe (für die kleinen Sammelräder)."""
        if LIGHT and not open_back and not full:             # full = auch in der sparsamen Fassung alle Zähne und Speichen (Sammelräder)
            teeth, spokes = max(6, teeth - 3), 3
        tooth = ((0.0, 0.86), (0.3, 1.0)) if simple else ((0.0, 0.86), (0.14, 1.0), (0.46, 1.0), (0.60, 0.86))
        ang, rad = [], []
        for t in range(teeth):
            for frac, r in tooth:
                ang.append(2 * np.pi * (t + frac) / teeth)
                rad.append(r * radius)
        ang, rad, m, h = np.array(ang), np.array(rad), teeth * len(tooth), thick / 2
        outer = np.column_stack([rad * np.cos(ang), rad * np.sin(ang)])
        inner = np.column_stack([np.cos(ang), np.sin(ang)]) * radius * 0.64
        ring = [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)]
        up = lambda xy, z: np.column_stack([xy, np.full(len(xy), z)])
        self.add(np.vstack([up(inner, 0.0 if open_back else h), up(outer, 0.0 if open_back else h)]), ring, [np.append(col1, metal)] * (2 * m))
        if not open_back:
            self.add(np.vstack([up(outer, -h), up(inner, -h)]), ring, [np.append(col0 * 0.8, metal)] * (2 * m))
        wall = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
        self.add(np.vstack([up(outer, -h), up(outer, h)]), wall, [np.append(col0 * (0.85 + 0.25 * (i % 4 in (1, 2))), metal) for i in range(m)] * 2)
        if not open_back:
            self.add(np.vstack([up(inner, h), up(inner, -h)]), wall, [np.append(col0 * 0.7, metal)] * (2 * m))
        hub = radius * 0.22
        if open_back:
            self.lathe([(0, -h * 1.5), (hub * 1.2, -h * 1.5), (hub * 1.2, h * 1.5), (0, h * 1.5)], 12, col0, col1, metal)
        else:
            self.lathe([(0, -h * 1.5), (hub, -h * 1.5), (hub, h * 1.5), (hub * 0.55, h * 2.1), (0, h * 2.1)], 12, col0, col1, metal)
        for s in range(spokes):
            self.push(yaw=2 * np.pi * s / spokes)
            self.box((radius * 0.43, 0, 0), (radius * 0.46, radius * 0.13, thick * 0.7), col1 * 0.9, metal)
            self.pop()


def boat(b):
    """Ruderboot mit Mast, gestreiftem Segel und Messingrad, liegt schräg auf dem Strand."""
    length, width, deep, n, k = (4.6, 0.98, 0.78, 9, 5) if LIGHT else (4.6, 0.98, 0.78, 16, 9)
    us, ss = np.linspace(-1, 1, n + 1), np.linspace(-1, 1, 2 * k + 1)
    half = lambda u: width * max(1 - abs(u) ** 2.6, 0) ** 0.55
    sheer = lambda u: 0.42 * u * u + 0.10 * max(u, 0) ** 3
    pts, cols = [], []
    for u in us:
        for s in ss:
            plank = int(abs(s) * 5.999)
            col = (WOOD0 + (WOOD1 - WOOD0) * (0.25 + 0.6 * abs(s))) * (0.86 + 0.20 * (plank % 2)) * (1.0 - 0.25 * (abs(abs(s) * 6 % 1 - 0.5) > 0.44))
            pts.append((u * length / 2, half(u) * np.sign(s) * abs(s) ** 0.75, -deep * (1 - abs(s) ** 2.4) * (1 - 0.35 * u ** 4) + sheer(u)))
            cols.append(np.append(col, 0))
    w = 2 * k + 1
    b.add(pts, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n) for j in range(2 * k)], cols)
    for side in (1, -1):                                                 # Dollbord
        b.tube([(u * length / 2, side * half(u), sheer(u) + 0.02) for u in us], [0.055] * (n + 1), 5, WOOD1, WOOD2)
    for u in (-0.42, 0.38):                                              # Ruderbänke
        b.box((u * length / 2, 0, sheer(u) - 0.20), (0.30, 2 * half(u) * 0.93, 0.05), WOOD2 * 0.9)
    b.tube([(0.35, 0, -deep + 0.1), (0.35, 0, 1.6), (0.37, 0.02, 3.3)], [0.075, 0.062, 0.045], 7, WOOD0 * 1.2, WOOD1)                       # Mast
    b.tube([(0.35, -1.05, 2.80), (0.35, 0, 2.86), (0.35, 1.05, 2.80)], [0.035, 0.045, 0.035], 5, WOOD1, WOOD1)                              # Rah
    rows, cols_n = (4, 6) if LIGHT else (8, 12)                          # Segel: hängt von der Rah, bauscht sich, senkrechte Streifen
    pts, cols = [], []
    for i in range(rows + 1):
        t = i / rows
        for j in range(cols_n + 1):
            v = j / cols_n * 2 - 1
            pts.append((0.38 + 0.42 * np.sin(np.pi * t) * (1 - 0.5 * v * v) + 0.03 * np.sin(v * 9 + t * 5), v * (1.0 - 0.16 * t), 2.80 - 0.05 * v * v - 1.75 * t))
            cols.append(np.append((CLOTH_A if int((v + 1) * 3.499) % 2 == 0 else CLOTH_B) * (0.78 + 0.26 * np.sin(np.pi * t) ** 0.5), CLOTH))
    b.add(pts, [(i * (cols_n + 1) + j, i * (cols_n + 1) + j + 1, (i + 1) * (cols_n + 1) + j + 1, (i + 1) * (cols_n + 1) + j) for i in range(rows) for j in range(cols_n)], cols)
    for side in (-1, 1):                                                 # Schoten vom Segel zum Heck
        b.tube([(0.40, side * 0.84, 1.07), (-0.9, side * 0.7, 0.75), (-1.9, side * 0.42, sheer(-0.83) + 0.05)], [0.014] * 3, 3, ROPE, ROPE)
    b.push((0.25, -half(0.1) - 0.02, -0.12), roll=np.pi / 2 + 0.22)      # Messingrad an der Bordwand
    b.cog(0.44, 10, 0.07, BRASS0, BRASS1)
    b.pop()
    b.push((-0.6, 0.55, sheer(-0.26) + 0.06), yaw=0.2, pitch=-0.06)      # Riemen liegt über dem Dollbord
    b.tube([(-1.5, 0, 0), (0.9, 0, 0)], [0.03, 0.03], 5, WOOD1, WOOD2)
    b.box((1.2, 0, 0), (0.7, 0.20, 0.03), WOOD2)
    b.pop()


def lantern(b):
    b.tube([(0, 0, -0.4), (0.03, 0.02, 1.2), (0, 0, 2.5)], [0.10, 0.085, 0.07], 7, WOOD0, WOOD1)
    b.box((0.38, 0, 2.36), (0.95, 0.09, 0.09), WOOD1)
    b.tube([(0.02, 0, 1.9), (0.42, 0, 2.3)], [0.035, 0.035], 4, WOOD0, WOOD1)
    b.tube([(0.74, 0, 2.32), (0.74, 0, 2.10)], [0.012, 0.012], 3, ROPE, ROPE)
    b.lathe([(0.0, 2.12), (0.17, 2.02), (0.13, 2.0)], 6, BRASS0, BRASS1, 1.0, (0.74, 0, 0))
    b.lathe([(0.11, 1.70), (0.12, 2.0)], 6, lin("#ffd070") * 1.5, lin("#fff3c0") * 1.6, CLOTH, (0.74, 0, 0))          # Glas: leuchtet warm
    b.lathe([(0.0, 1.64), (0.14, 1.66), (0.14, 1.71), (0.0, 1.71)], 6, BRASS0, BRASS1, 1.0, (0.74, 0, 0))
    for q in range(4):
        b.box((0.74 + 0.115 * np.cos(q * np.pi / 2 + 0.78), 0.115 * np.sin(q * np.pi / 2 + 0.78), 1.85), (0.025, 0.025, 0.32), BRASS0, 1.0)


def fence(b):
    """Pfosten mit durchhängendem Seil beidseits des Wegs, wo er über Gras führt."""
    rng = np.random.default_rng(3)
    line, dirs = polyline(plan.PATH, 3.1)
    for side in (1, -1):
        last = None
        for (x, y), (dx, dy) in zip(line, dirs):
            px, py = x - dy * 1.95 * side, y + dx * 1.95 * side
            z = float(plan.ground(np.array([px]), np.array([py]))[0])
            on_grass = min(plan.lower(px, py)[0], plan.upper(px, py)[0]) < -0.45 and abs(z - float(plan.ground(np.array([x]), np.array([y]))[0])) < 0.5
            if not on_grass or rng.uniform() < 0.12:
                last = None
                continue
            top = np.array([px + rng.uniform(-0.2, 0.2), py + rng.uniform(-0.2, 0.2), z + rng.uniform(0.75, 1.15)])      # schiefe Pfosten
            b.solid = True
            b.tube([(px, py, z - 0.3), top], [0.10, 0.085], 6, WOOD0, WOOD1)
            b.lathe([(0.11, 0.0), (0.12, 0.06), (0.0, 0.12)], 6, WOOD1, WOOD2, 0.0, top - [0, 0, 0.02])
            if last is not None and np.linalg.norm(top - last) < 4.2:
                b.tube([last + (top - last) * t - [0, 0, 0.14 + 0.30 * np.sin(np.pi * t)] for t in np.linspace(0, 1, 6)], [0.022] * 6, 4, ROPE * 0.8, ROPE)
            last = top
    last = None                                                          # Geländer an der Außenkante des Wendelpfads
    for x, y in plan.spiral_line(plan.TIER_R - 0.45, 19.0):
        z = plan.height(x, y)
        if abs(np.degrees(np.arctan2(y - plan.TOWER[1], x - plan.TOWER[0]))) < 16 or z < plan.TIER - 0.3:      # wo die Rampe ankommt, bleibt es offen
            last = None
            continue
        top = np.array([x, y, z + rng.uniform(0.85, 1.0)])
        b.solid = True
        b.tube([(x, y, z - 0.3), top], [0.10, 0.085], 6, WOOD0, WOOD1)
        b.lathe([(0.11, 0.0), (0.12, 0.06), (0.0, 0.12)], 6, WOOD1, WOOD2, 0.0, top - [0, 0, 0.02])
        if last is not None and np.linalg.norm(top - last) < 4.6:
            b.tube([last + (top - last) * t - [0, 0, 0.14 + 0.26 * np.sin(np.pi * t)] for t in np.linspace(0, 1, 6)], [0.022] * 6, 4, ROPE * 0.8, ROPE)
        last = top


def hut(b):
    """Ausguck auf dem Felsturm: runde Holzhütte mit Strohdach und Wimpel."""
    b.push((plan.TOWER[0], plan.TOWER[1], plan.TOWER_TOP + 0.05))
    b.solid, b.lean = True, (plan.TOWER_TOP, 4.4, 0.35, -0.2)        # dieselbe Schieflage wie orte.HUT_LEAN
    b.lathe([(0, 0.0), (2.6, 0.0), (2.6, 0.14), (0, 0.14)], 14, WOOD0, WOOD1)
    b.lathe([(1.7, 0.14), (1.7, 2.0)], 14, WOOD1 * 0.8, WOOD2)
    b.lathe([(2.75, 1.65), (1.6, 2.95), (0.55, 3.9), (0.0, 4.35)], 14, lin("#b98a34"), lin("#f0d27c"), ROOF, wob=0.06)
    b.tube([(0, 0, 4.1), (0, 0, 6.0)], [0.05, 0.04], 5, WOOD0, WOOD1)
    b.add([(0, 0, 5.95), (0, 0, 5.45), (1.1, 0.1, 5.7)], [(0, 1, 2)], [np.append(CLOTH_A, CLOTH)] * 3)
    for q in range(10):
        a = 2 * np.pi * q / 10
        b.tube([(2.45 * np.cos(a), 2.45 * np.sin(a), 0.1), (2.45 * np.cos(a), 2.45 * np.sin(a), 1.0)], [0.06, 0.05], 5, WOOD0, WOOD1)
    b.tube([(2.45 * np.cos(a), 2.45 * np.sin(a), 0.95) for a in np.linspace(0, 2 * np.pi, 21)], [0.04] * 21, 4, WOOD1, WOOD1)
    b.pop()
    b.solid, b.lean = False, None


def static():
    """Alles Feste in einem Netz (ein Zeichenaufruf)."""
    b = Build()
    b.push((BOAT[0], BOAT[1], float(plan.ground(np.array([BOAT[0]]), np.array([BOAT[1]]))[0]) + 0.60), yaw=0.5, roll=0.26, pitch=-0.05)
    b.solid = True
    boat(b)
    b.pop()
    b.push((LANTERN[0], LANTERN[1], float(plan.ground(np.array([LANTERN[0]]), np.array([LANTERN[1]]))[0])), yaw=-0.5)
    lantern(b)
    b.pop()
    b.solid = False
    b.solid = True                                                        # Pfosten und Seile der Zäune sind fest
    fence(b)
    b.solid = False
    hut(b)
    for deg, z, radius, _teeth, gap in TOWER_COGS:                        # Achsen der Turmräder stecken im Fels
        a = np.radians(deg)
        c = np.array([plan.TOWER[0] + (plan.TOWER_R + gap) * np.cos(a), plan.TOWER[1] + (plan.TOWER_R + gap) * np.sin(a), z])
        b.push(c, yaw=a + np.pi / 2, roll=np.pi / 2)
        b.lathe([(radius * 0.13, -1.6), (radius * 0.13, 0.25), (0, 0.25)], 8, BRASS0 * 0.7, BRASS0, 1.0)
        b.pop()
    return b.data()


def tower_cogs():
    """Die großen Messingräder am Felsturm: (Name, Netz, Ort, Drehung als Euler xyz)."""
    out = []
    for i, (deg, z, radius, teeth, gap) in enumerate(TOWER_COGS):
        b, a = Build(), np.radians(deg)
        b.cog(radius, teeth, radius * 0.17, BRASS0, BRASS1, spokes=6 if radius > 1.5 else 5)
        out.append((f"Turmrad{i + 1}", b.data(), (plan.TOWER[0] + (plan.TOWER_R + gap) * np.cos(a), plan.TOWER[1] + (plan.TOWER_R + gap) * np.sin(a), z), (np.pi / 2, 0, a + np.pi / 2)))
    return out


def path_cogs(spacing=4.4):
    """Schwebende Gold-Zahnräder entlang des Wegs."""
    line = polyline(plan.PATH, 6.6 if LIGHT else spacing)[0][1:]
    z = plan.ground(line[:, 0], line[:, 1])
    return [(f"Zahnrad{i + 1:02d}", gold_cog(), (x, y, h + 1.25), (0, 0, 0)) for i, ((x, y), h) in enumerate(zip(line, z))]


def gold_cog():
    """Ein schwebendes Gold-Zahnrad (steht aufrecht, dreht sich im Spiel um die Hochachse)."""
    b = Build()
    b.push(roll=np.pi / 2)
    b.cog(0.33, 8, 0.10, GOLD0, GOLD1, spokes=4, full=True)
    b.pop()
    return b.data()


def waterfall():
    """Band des Wasserfalls von der oberen Terrasse in den Teich. Punktfarbe: R = quer 0..1, G = Länge / 8 m, B = Fallhöhe 0..1."""
    fx, fy = plan.FALL
    mid = [(fy + 1.1, plan.T2 + 0.10), (fy + 0.55, plan.T2 + 0.10), (fy + 0.05, plan.T2 + 0.04)]
    mid += [(fy + 0.05 - 1.05 * u ** 0.8, plan.T2 + 0.04 - (plan.T2 - plan.T1 + 0.30) * u ** 1.9) for u in np.linspace(0.08, 1, 12)]
    s, pts, cols = 0.0, [], []
    for i, (y, z) in enumerate(mid):
        s += 0.0 if i == 0 else float(np.hypot(y - mid[i - 1][0], z - mid[i - 1][1]))
        fall = np.clip((plan.T2 - z) / (plan.T2 - plan.T1), 0, 1)
        wide = 0.55 + 0.25 * fall
        for q in np.linspace(0, 1, 5):
            pts.append((fx + (q * 2 - 1) * wide + 0.3 * (1 - fall) * (y - fy), y - 0.13 * np.sin(np.pi * q) * (fall > 0), z))
            cols.append((q, s / 8.0, fall, 1.0))
    faces = [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(len(mid) - 1) for j in range(4)]
    return np.array(pts, np.float32), faces, np.array(cols, np.float32)


def pond():
    """Wasserfläche des Teichs. Punktfarbe wie beim Meer: R = Tiefe / 3, G = Ufernähe (auch dort, wo der Wasserfall aufschlägt)."""
    pts, cols, faces, rings, seg = [(plan.POND[0], plan.POND[1], plan.T1 - 0.12)], [(0.45, 0.0, 0, 1)], [], 5, 20
    for r in range(1, rings + 1):
        for s in range(seg):
            a, k = 2 * np.pi * s / seg, r / rings
            x, y = plan.POND[0] + (plan.POND_R + 0.5) * k * np.cos(a), plan.POND[1] + (plan.POND_R + 0.5) * k * np.sin(a)
            splash = np.clip(1 - np.hypot(x - plan.FALL[0], y - (plan.FALL[1] - 1.0)) / 1.1, 0, 1)
            pts.append((x, y, plan.T1 - 0.12))
            cols.append((0.45 * (1 - k ** 2), max(k ** 3, splash), 0, 1))
    faces += [(0, 1 + s, 1 + (s + 1) % seg) for s in range(seg)]
    faces += [(1 + (r - 1) * seg + s, 1 + r * seg + s, 1 + r * seg + (s + 1) % seg, 1 + (r - 1) * seg + (s + 1) % seg) for r in range(1, rings) for s in range(seg)]
    return np.array(pts, np.float32), faces, np.array(cols, np.float32)


def islands():
    """Ferne Felsinseln mit Grasdach als Kulisse."""
    b = Build()
    rock0, rock1, grass0, grass1 = lin("#a98a62"), lin("#dcbb82"), lin("#5f9a2c"), lin("#a6cc48")
    for i, (x, y, r, h) in enumerate(ISLANDS):
        b.lathe([(r * 1.12, -2.0), (r * 0.98, h * 0.12), (r * 0.86, h * 0.5), (r * 0.80, h * 0.78)], 16, rock0, rock1, 0.0, (x, y, 0), 0.14, i * 2.3)
        b.lathe([(r * 0.80, h * 0.74), (r * 0.90, h * 0.80), (r * 0.84, h * 0.88), (r * 0.5, h * 0.97), (0, h)], 16, grass0, grass1, 0.0, (x, y, 0), 0.14, i * 2.3)
        if r > 14:                                                       # zweite Stufe
            b.lathe([(r * 0.46, h * 0.9), (r * 0.40, h * 1.35)], 12, rock0, rock1, 0.0, (x + r * 0.2, y, 0), 0.12, i + 4.0)
            b.lathe([(r * 0.40, h * 1.32), (r * 0.46, h * 1.38), (r * 0.25, h * 1.48), (0, h * 1.5)], 12, grass0, grass1, 0.0, (x + r * 0.2, y, 0), 0.12, i + 4.0)
    return b.data()
