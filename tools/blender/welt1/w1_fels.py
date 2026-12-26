"""Felsmassive von Welt 1 als Skulptur (Abstandsfeld -> Marching Cubes) im Stil der Grafikprobe: dicke, runde Klippen mit
Gesteinsbändern, darüber eine wulstige Grasdecke, die an der Kante überhängt. Grundrisse, Höhen, Höhlen und Rampen kommen aus
w1_plan (also aus island_shape) – die Oberkanten liegen dort, wo die Lauffläche liegt."""
import numpy as np
from skimage.measure import marching_cubes

import w1_plan as plan
from felder import smax, smin, step, wobble, wobble3

S = plan.S
CELL = 0.15
INSET = 0.12            # so weit steht die Felswand hinter dem Grundriss zurück (die Grasdecke ragt bis zur Kante der Lauffläche vor)


class Grid:
    """Raumgitter in Blender-Achsen (x = Osten, y = Norden = -z der Welt, z = Höhe) mit getrennten Achsen."""

    def __init__(self, lo, hi, cell=CELL):
        self.lo, self.cell = np.array(lo, np.float32), cell
        ax = [np.arange(lo[i], hi[i] + cell * 0.5, cell, dtype=np.float32) for i in range(3)]
        self.x, self.y, self.z = ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]

    def mesh(self, d):
        if d.min() >= 0 or d.max() <= 0:
            return None
        v, f, _n, _q = marching_cubes(d, 0.0, spacing=(self.cell,) * 3)
        return (v + self.lo).astype(np.float32), f.astype(np.int32)


def walls(g):
    """Wie weit die Felswand vor- oder zurückspringt: große runde Buckel und waagerechte Gesteinsbänder."""
    bulge = 0.34 * wobble3(g.x, g.y, g.z, 0.50, 2.0).astype(np.float32)
    bands = 0.09 * np.abs(np.sin(g.z * (np.pi / 0.95) + 1.8 * wobble3(g.x, g.y, g.z * 0.3, 0.35, 8.0))).astype(np.float32)
    return bulge + bands


def cap(z, foot, top, x2, y2, seed):
    """Grasdecke über einem Grundriss: zur Kante hin dicker, hängt über und läuft stellenweise in Lappen herab."""
    f = foot + 0.11 * wobble(x2, y2, 1.9, seed)[:, :, None]
    near = step(-0.8, 0.0, f)
    drip = (np.clip(wobble(x2, y2, 1.25, seed + 30) - 0.30, 0, 1) * 1.7)[:, :, None]
    centre = top - 0.10 - (0.22 + 0.50 * drip) * near * near
    thick = 0.20 + (0.08 + 0.28 * drip) * near
    return smax(f, np.abs(z - centre) - thick, 0.15)


def _piece(b, foot, z, shape, x2, y2, zw):
    """Abstandsfelder eines Körpers auf seinem Ausschnitt: (Fels, Grasdecke oder None)."""
    k = min(1.0, b.radius / 4.0)                                  # kleine Körper bekommen flachere Buckel
    grassy = b.top == "grass"
    if b.kind == "ramp":
        ax, az, ay, bx, bz, by = b.ramp
        top = (ay + (by - ay) * plan.segment_distance(x2, zw, (ax, az), (bx, bz))[1]).astype(np.float32)[:, :, None]
        rock = smax(foot + 0.10 + 0.5 * shape, z - (top - 0.16), 0.16)
        return rock, cap(z, foot - 0.05, top, x2, y2, b.seed)
    height = max(b.y1 - b.y0, 0.1)
    rise = np.clip((z - b.y0) / height, 0, 1)
    out = b.over * (rise * rise if height > 2.0 else 1.0)         # Überhang: oben weiter draußen als unten
    wall = foot - out + INSET + shape * k
    if grassy:
        rock = smax(wall, z - (b.y1 - 0.16), 0.16)
        lid = cap(z, foot - b.over - plan.LIP + 0.02, np.float32(b.y1), x2, y2, b.seed)
    else:                                                         # nackter Fels: oben bis zur Kante der Lauffläche, runde Kante
        rock = smax(wall - (INSET + plan.LIP) * step(b.y1 - 1.1, b.y1 - 0.15, z), z - b.y1, 0.22)
        lid = None
    if b.kind == "ledge":                                         # Sims: Unterseite läuft zur Wand hin dick aus
        rock = smax(rock, (b.y0 + 0.2 - z) + 1.1 * foot, 0.15)
    elif b.kind == "float":                                       # schwebender Fels: darunter ein zackiger Kegel
        rock = smax(rock, (b.y0 - z) + (b.depth / max(b.radius, 0.5)) * (foot - b.over) + 0.6 * shape, 0.3)
    elif b.y0 > float(plan.sample(plan.raster().base, b.centre[0], b.centre[1])[0]) + 1.0:
        rock = smax(rock, b.y0 - z, 0.3)                          # liegt auf anderen Körpern auf (Felsbogen): flache Unterseite
    return rock, lid


def sculpt(group, cell=CELL):
    """Formt eine Gruppe sich berührender Körper. Gibt (Fels, Gras) zurück, je (Punkte, Dreiecke) in Blender-Achsen oder None."""
    r = plan.raster()
    x0, x1 = min(b.box[0] for b in group), max(b.box[1] for b in group)
    z0, z1 = min(b.box[2] for b in group), max(b.box[3] for b in group)
    ground = r.base[int((x0 + plan.HALF) / plan.STEP):int((x1 + plan.HALF) / plan.STEP) + 2, int((z0 + plan.HALF) / plan.STEP):int((z1 + plan.HALF) / plan.STEP) + 2]
    low = min(b.y0 - (b.depth if b.kind == "float" else 0.0) for b in group)
    lo_z = (low - 0.6) if any(b.kind in ("float", "ledge") for b in group) and len(group) == 1 else max(low, float(ground.min())) - 0.8
    g = Grid((x0, -z1, lo_z), (x1, -z0, max(b.y1 for b in group) + 0.9), cell)
    x2, y2 = np.broadcast_arrays(g.x[:, :, 0], g.y[:, :, 0])
    zw = -y2                                                       # z der Welt
    shape = walls(g)
    size = (g.x.shape[0], g.y.shape[1], g.z.shape[2])
    rock, grass = np.full(size, 9.0, np.float32), np.full(size, 9.0, np.float32)
    for b in group:
        ix = np.flatnonzero((g.x[:, 0, 0] > b.box[0]) & (g.x[:, 0, 0] < b.box[1]))
        iy = np.flatnonzero((-g.y[0, :, 0] > b.box[2]) & (-g.y[0, :, 0] < b.box[3]))
        iz = np.flatnonzero(g.z[0, 0, :] < b.y1 + 0.9)
        if not len(ix) or not len(iy) or not len(iz):
            continue
        a, c, e = slice(ix[0], ix[-1] + 1), slice(iy[0], iy[-1] + 1), slice(0, iz[-1] + 1)
        foot = plan.poly_sdf(b.poly, x2[a, c], zw[a, c]).astype(np.float32)[:, :, None]
        piece, lid = _piece(b, foot, g.z[:, :, e], shape[a, c, e], x2[a, c], y2[a, c], zw[a, c])
        rock[a, c, e] = smin(rock[a, c, e], piece, 0.3)
        if lid is not None:
            grass[a, c, e] = np.minimum(grass[a, c, e], lid)
    zw3 = -g.y
    for (cx0, cx1, cz0, cz1, ylo, yhi) in S.CUTS:                   # Höhlen und Durchbrüche: Boden eben, Wände und Decke bucklig
        if cx0 > x1 or cx1 < x0 or cz0 > z1 or cz1 < z0 or ylo > g.z.max() or yhi < g.z.min():
            continue
        side = np.maximum(np.maximum(cx0 - g.x, g.x - cx1), np.maximum(cz0 - zw3, zw3 - cz1))
        hole = np.maximum(np.maximum(side + 0.3 * shape, ylo - g.z), g.z - yhi + 0.35 * shape + 0.1)
        rock = smax(rock, -hole, 0.25)
        grass = np.maximum(grass, -(hole - 0.15))
    return _above_ground(g.mesh(rock), r, 0.6), _above_ground(g.mesh(grass), r, 0.9)


def _above_ground(mesh, r, depth):
    """Wirft Dreiecke weg, die ganz unter dem Grundgelände liegen (dort sieht sie niemand)."""
    if mesh is None:
        return None
    v, f = mesh
    hidden = v[:, 2] < plan.sample(r.base, v[:, 0], -v[:, 1]) - depth
    f = f[~hidden[f].all(axis=1)]
    used = np.unique(f)
    index = np.full(len(v), -1, np.int64)
    index[used] = np.arange(len(used))
    return v[used], index[f].astype(np.int32)


def under_grass(p, bodies):
    """Wie dicht ein Punkt unter einer Grasdecke liegt (1 = direkt darunter, 0 = ab 1,6 m tiefer): dort ist der Fels schattig und
    bemoost. p in Blender-Achsen."""
    best = np.zeros(len(p))
    for b in bodies:
        if b.top != "grass":
            continue
        near = np.flatnonzero((p[:, 0] > b.box[0]) & (p[:, 0] < b.box[1]) & (-p[:, 1] > b.box[2]) & (-p[:, 1] < b.box[3]) & (p[:, 2] < b.y1 + 0.3) & (p[:, 2] > b.y1 - 1.7))
        if not len(near):
            continue
        x, zw = p[near, 0], -p[near, 1]
        foot = plan.poly_sdf(b.poly, x, zw) - b.over - plan.LIP
        top = b.y1
        if b.kind == "ramp":
            ax, az, ay, bx, bz, by = b.ramp
            top = ay + (by - ay) * plan.segment_distance(x, zw, (ax, az), (bx, bz))[1]
        below = top - p[near, 2]
        best[near] = np.maximum(best[near], np.where((foot < 0.6) & (below > -0.25), 1 - np.clip(below / 1.6, 0, 1), 0))
    return best
