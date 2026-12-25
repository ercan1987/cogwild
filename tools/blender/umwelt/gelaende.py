"""Gelände der Grafikprobe als Netze (numpy): Fels und Grasdecken als Skulptur (Abstandsfeld -> Marching Cubes), Sand als Höhenfeld,
Steinplatten des Wegs, Felsbrocken und die Lauffläche für die Kollision. Formen im Stil der Vorlage: dicke, runde Klippen mit
Gesteinsbändern; darüber eine wulstige Grasdecke, die an der Kante überhängt und in Lappen herabläuft."""
import numpy as np
from skimage.measure import marching_cubes

import probe_plan as plan
from felder import polyline, smax, smin, step, wobble, wobble3

CELL = 0.12
LO, HI = (-29.5, -18.8, -2.7), (29.5, 31.4, 19.6)
LIP = plan.LIP                                          # so weit steht die Grasdecke über die Felswand hinaus


class Grid:
    """Raumgitter mit getrennten Achsen: Felder der Ebene haben die Form (nx, ny, 1) und breiten sich erst beim Verknüpfen aus."""

    def __init__(self, lo=LO, hi=HI, cell=CELL):
        self.lo, self.cell = np.array(lo, np.float32), cell
        ax = [np.arange(lo[i], hi[i] + cell * 0.5, cell, dtype=np.float32) for i in range(3)]
        self.x, self.y, self.z = ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]

    def mesh(self, d):
        v, f, _n, _q = marching_cubes(d, 0.0, spacing=(self.cell,) * 3)
        return (v + self.lo).astype(np.float32), f.astype(np.int32)


def walls(g):
    """Wie weit die Felswand an jeder Stelle vor- oder zurückspringt: große runde Buckel und waagerechte Gesteinsbänder."""
    bulge = 0.34 * wobble3(g.x, g.y, g.z, 0.50, 2.0).astype(np.float32)
    bands = 0.09 * np.abs(np.sin(g.z * (np.pi / 0.95) + 1.8 * wobble3(g.x, g.y, g.z * 0.3, 0.35, 8.0))).astype(np.float32)
    return bulge + bands


def body(g, foot, top, shape, flare):
    """Felskörper unter einem Grundriss: Wand um LIP zurückgesetzt, nach unten breiter werdend (flare je Meter; an Geröllhängen so
    viel, dass ein begehbarer Hang entsteht – dort sind die Buckel der Wand flacher), oben unter der Grasdecke."""
    depth = np.clip(top - g.z, 0, 4.0)
    rough = 1.0 - 0.6 * np.clip((flare - plan.WALL) / plan.SCREE, 0, 1)
    return smax(foot + LIP + shape * rough - flare * depth, g.z - (top - 0.16), 0.16)


def cap(g, foot, top, x2, y2, seed):
    """Grasdecke über einem Grundriss: zur Kante hin dicker, hängt über und läuft stellenweise in Lappen herab."""
    f = foot + 0.11 * wobble(x2, y2, 1.9, seed)[:, :, None]
    near = step(-0.8, 0.0, f)
    drip = (np.clip(wobble(x2, y2, 1.25, seed + 30) - 0.30, 0, 1) * 1.7)[:, :, None]
    centre = top - 0.10 - (0.22 + 0.50 * drip) * near * near
    thick = 0.20 + (0.08 + 0.28 * drip) * near
    return smax(f, np.abs(g.z - centre) - thick, 0.15)


def fields(g):
    """Abstandsfelder (negativ = Material) für Fels und Gras auf dem Gitter."""
    x2, y2 = np.broadcast_arrays(g.x[:, :, 0], g.y[:, :, 0])
    shape = walls(g)
    path = plan.path_distance(x2, y2)
    trench = 0.14 * step(1.75, 1.2, path)                # unter dem Weg liegt die Grasdecke tiefer: die Platten stehen heraus
    up = plan.tower(x2, y2)[0].astype(np.float32)[:, :, None]
    trench = trench.astype(np.float32)[:, :, None]
    size = (g.x.shape[0], g.y.shape[1], g.z.shape[2])
    rock, grass = np.full(size, 9.0, np.float32), np.full(size, 9.0, np.float32)
    for foot, top, seed, flare in plan.bodies(x2, y2):
        near = foot < 7.5                                    # nur der Ausschnitt um den Körper wird gerechnet (Kuppen sind klein)
        ix, iy = np.flatnonzero(near.any(axis=1)), np.flatnonzero(near.any(axis=0))
        a, b = slice(max(ix[0] - 2, 0), ix[-1] + 3), slice(max(iy[0] - 2, 0), iy[-1] + 3)
        part = Grid.__new__(Grid)
        part.x, part.y, part.z = g.x[a], g.y[:, b], g.z
        foot, top, flare = foot.astype(np.float32)[a, b, None], np.asarray(top, np.float32)[a, b, None], np.asarray(flare, np.float32)[a, b, None]
        piece, lid = body(part, foot, top, shape[a, b], flare), cap(part, foot, top - trench[a, b], x2[a, b], y2[a, b], seed)
        rock[a, b] = smin(rock[a, b], piece, 0.3)
        grass[a, b] = np.minimum(grass[a, b], lid)
    rock = smin(rock, smax(up + 1.3 * shape - 0.05 * np.clip(13.0 - g.z, 0, 6), g.z - plan.TOWER_TOP, 0.3), 0.5)
    pond = np.sqrt(((g.x - plan.POND[0]) / plan.POND_R) ** 2 + ((g.y - plan.POND[1]) / plan.POND_R) ** 2 + ((g.z - plan.T1 - 0.05) / 0.62) ** 2) - 1.0
    ax, ay, az = plan.ALCOVE
    alcove = np.sqrt(((g.x - ax) / 2.5) ** 2 + ((g.y - ay - 1.0) / 1.9) ** 2 + ((g.z - az) / 2.5) ** 2) - 1.0
    notch = np.sqrt(((g.x - plan.FALL[0]) / 0.85) ** 2 + ((g.y - plan.FALL[1] - 0.6) / 1.5) ** 2 + ((g.z - plan.T2 - 0.1) / 0.42) ** 2) - 1.0      # Rinne des Wasserfalls
    rock = np.maximum(rock, -pond * 0.6)
    rock = smax(rock, -alcove * 1.2, 0.25)
    grass = np.maximum(grass, -(pond + 0.12) * 0.6)
    grass = np.maximum(grass, -(notch + 0.1) * 0.4)
    grass = np.maximum(grass, -(up + 0.9))                # im Turm braucht es keine Decke
    return rock.astype(np.float32), grass.astype(np.float32)


def sand(cell=0.25, half=30.0):
    """Sand und Meeresboden als Höhenfeld-Netz."""
    ax = np.arange(-half, half + cell * 0.5, cell, dtype=np.float32)
    x, y = np.meshgrid(ax, ax, indexing="ij")
    v = np.column_stack([x.ravel(), y.ravel(), plan.sand(x, y).ravel()]).astype(np.float32)
    n = len(ax)
    i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel()
    return v, np.column_stack([i, i + n, i + n + 1, i + 1]).astype(np.int32)


def walk(cell=0.3, half=31.5):
    """Lauffläche für die Kollision: Höhenfeld der begehbaren Flächen, Felsbrocken eingeschlossen."""
    ax = np.arange(-half, half + cell * 0.5, cell, dtype=np.float32)
    x, y = np.meshgrid(ax, ax, indexing="ij")
    h = plan.ground(x, y)
    pond = np.hypot(x - plan.POND[0], y - plan.POND[1]) / plan.POND_R
    h = np.where(pond < 1, np.minimum(h, plan.T1 - 0.14 - 0.42 * (1 - pond ** 2)), h)      # Teich: flache Mulde unter der Wasserfläche
    for (cx, cy, cz), (rx, ry, rz) in plan.BOULDERS:
        k = 1 - ((x - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
        h = np.where(k > 0, np.maximum(h, cz + rz * np.sqrt(np.maximum(k, 0))), h)
    v = np.column_stack([x.ravel(), y.ravel(), h.ravel()]).astype(np.float32)
    n = len(ax)
    i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel()
    return v, np.column_stack([i, i + n, i + n + 1, i + 1]).astype(np.int32)


def water(cell=0.4, half=34.0, far=(42.0, 56.0, 80.0, 130.0, 220.0, 420.0)):
    """Wasserfläche auf Meereshöhe: innen fein, nach außen in großen Schritten bis zum Horizont. Gibt (Punkte, Vierecke, Tiefe in m,
    Abstand zum Ufer in m) zurück; Ufer sind der Strand, Felswände und Felsbrocken."""
    ax = np.arange(-half, half + cell * 0.5, cell)
    ax = np.concatenate([-np.array(far[::-1]), ax, np.array(far)]).astype(np.float32)
    x, y = np.meshgrid(ax, ax, indexing="ij")
    depth = np.clip(-plan.sand(np.clip(x, -40, 40), np.clip(y, -40, 40)), 0, 3.0)
    edge = np.maximum(np.abs(x), np.abs(y))
    depth = np.maximum(depth, -plan.SEA_FLOOR * step(24.0, half - 1.0, edge))      # zum Rand des feinen Netzes hin überall volle Tiefe: keine Kante im Meer
    shore = depth * 3.4
    for foot, top, _seed, flare in plan.bodies(x, y):
        shore = np.minimum(shore, np.maximum(foot + LIP - flare * np.clip(top, 0, 4.0), 0))      # Fuß der Wand oder des Geröllhangs auf Meereshöhe
    shore = np.minimum(shore, np.maximum(np.hypot(x - plan.LIGHT[0], y - plan.LIGHT[1]) - plan.LIGHT_R, 0))      # Felssockel des Leuchtturms
    for (cx, cy, cz), (rx, ry, rz) in plan.BOULDERS:
        if abs(cz) < rz:                                          # ragt aus dem Wasser
            k = np.sqrt(max(1 - (cz / rz) ** 2, 0.0))             # Querschnitt auf Meereshöhe
            shore = np.minimum(shore, np.maximum((np.hypot((x - cx) / (rx * k), (y - cy) / (ry * k)) - 1) * min(rx, ry) * k, 0))
    v = np.column_stack([x.ravel(), y.ravel(), np.zeros(x.size)]).astype(np.float32)
    n = len(ax)
    i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel()
    return v, np.column_stack([i, i + n, i + n + 1, i + 1]).astype(np.int32), depth.ravel(), shore.ravel()


def blob(rings=14, seg=22, power=2.0):
    """Einheitskugel bzw. gerundeter Quader (power > 2) als Gitternetz: (Punkte, Vierecke). Die Vierecke laufen von außen gesehen
    gegen den Uhrzeigersinn, damit die Außenseite die Vorderseite ist – andersherum zeichnet das Fels-Material nur die Innenseite
    der abgewandten Hälfte, und von oben sieht man durch den Brocken hindurch."""
    a = np.linspace(0, np.pi, rings + 1)[:, None]
    b = np.linspace(0, 2 * np.pi, seg, endpoint=False)[None, :]
    sgn = lambda t: np.sign(t) * np.abs(t) ** (2.0 / power)
    v = np.stack([sgn(np.sin(a)) * sgn(np.cos(b)), sgn(np.sin(a)) * sgn(np.sin(b)), sgn(np.cos(a)) * np.ones_like(b)], -1).reshape(-1, 3)
    f = [(r * seg + s, (r + 1) * seg + s, (r + 1) * seg + (s + 1) % seg, r * seg + (s + 1) % seg) for r in range(rings) for s in range(seg)]
    return v.astype(np.float32), np.array(f, np.int32)


def boulders(light=False):
    """Felsbrocken: runde, leicht kantige Klumpen mit Buckeln. light = sparsame Fassung mit wenigen Flächen je Brocken."""
    vs, fs, n = [], [], 0
    for i, (c, r) in enumerate(plan.BOULDERS):
        v, f = blob(7, 11, 3.4) if light else blob(12, 18, 3.4) # kantig-rund wie ein abgeschliffener Klotz
        rng = np.random.default_rng(100 + i)
        for _ in range(4):                                      # ein paar schräge Flächen abschleifen
            face = rng.normal(size=3)
            face[2] = abs(face[2]) * 0.6
            face /= np.linalg.norm(face)
            over = np.maximum(v @ face - rng.uniform(0.62, 0.8), 0)
            v = v - over[:, None] * face * 0.85
        yaw = rng.uniform(0, 6.283)
        v = v @ np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]]).T
        v = v * (1 + 0.10 * wobble3(v[:, 0] * 2 + i, v[:, 1] * 2, v[:, 2] * 2, 1.1, i)[:, None]) * np.array(r) + np.array(c)
        if r[2] > 1.7 * max(r[0], r[1]):                        # Felszahn: steht schief
            up = (v[:, 2] - (c[2] - r[2]))[:, None]
            v = v + np.array([rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.0]) * up
        vs.append(v)
        fs.append(f + n)
        n += len(v)
    return np.vstack(vs).astype(np.float32), np.vstack(fs)


def slabs(light=False):
    """Steinplatten des Wegs: breite, abgerundete Tritte; am Hang als Stufen. Gibt (Punkte, Vierecke, Mitten) zurück.
    light = sparsame Fassung mit wenigen Flächen je Platte."""
    rng = np.random.default_rng(5)
    vs, fs, mids, n = [], [], [], 0
    line, dirs = polyline(plan.PATH, 0.05)
    h = plan.ground(line[:, 0], line[:, 1])
    at = 0
    while at < len(line) - 1:
        slope = abs(h[min(at + 20, len(line) - 1)] - h[at]) / 1.0
        depth = 0.62 if slope > 0.17 else 1.12                              # am Hang kurze Stufen
        narrow = float(plan.tower(np.array([line[at][0]]), np.array([line[at][1]]))[1][0]) < 0.3 and h[at] > plan.TIER - 0.2      # auf dem Wendelpfad ist wenig Platz
        mid = min(at + int(depth / 0.05 / 2), len(line) - 1)
        c, d = line[mid], dirs[mid]
        size = np.array([depth * 0.5 * rng.uniform(0.86, 0.98), rng.uniform(0.78, 0.95) if narrow else rng.uniform(1.15, 1.5), 0.20])
        v, f = blob(4, 8, 5.0) if light else blob(8, 16, 5.0)
        v = v * (1 + 0.035 * wobble3(v[:, 0] * 3 + at, v[:, 1] * 3, v[:, 2] * 3, 1.0, at)[:, None]) * size
        yaw = np.arctan2(d[1], d[0]) + rng.uniform(-0.24, 0.24)             # schief verlegt
        cs, sn = np.cos(yaw), np.sin(yaw)
        top = h[mid] + 0.07 + rng.uniform(-0.02, 0.03) + (0.05 if slope > 0.17 else 0.0)
        world = np.column_stack([c[0] + v[:, 0] * cs - v[:, 1] * sn + rng.uniform(-0.2, 0.2), c[1] + v[:, 0] * sn + v[:, 1] * cs, top - 0.20 + v[:, 2] + v[:, 1] * rng.uniform(-0.09, 0.09)])      # verrutscht und leicht gekippt
        vs.append(world)
        fs.append(f + n)
        mids.append((c[0], c[1], top))
        n += len(v)
        at += int((depth + rng.uniform(0.12, 0.26)) / 0.05)
    return np.vstack(vs).astype(np.float32), np.vstack(fs), np.array(mids)
