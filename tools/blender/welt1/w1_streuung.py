"""Bewuchs von Welt 1: Standorte je Pflanzenart als Zeilen (x, y, z, Drehung, Größe, Farbton) in Blender-Achsen – Gras und Blumen
auf der Wiese und auf den Grasdecken der Felsen, Farne und Büsche am Fuß der Wände, hohes Gras am Rand zum Sand, Kiesel und
Seesterne am Strand, Schilf am See. Kleine Arten kommen in Kacheln von 48 m (Name „Gras_K12“), damit das Spiel ferne Kacheln
weglassen kann. Große Pflanzen halten Abstand zu allem, was im Level steht (aus der erzeugten Szene gelesen)."""
import os
import re

import numpy as np

import w1_boden as boden
import w1_plan as plan
from felder import step, wobble

S = plan.S
SCENE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../scenes/levels/klapperklippen_neu.tscn")
TILE = 48.0


def things():
    """Orte (x, z) von allem, was die Szene ins Level stellt."""
    text = open(SCENE).read() if os.path.exists(SCENE) else ""
    at = [m.group(1).split(",") for m in re.finditer(r"instance=ExtResource[^\n]*\ntransform = Transform3D\(([^)]*)\)", text)]
    return np.array([(float(v[9]), float(v[11])) for v in at]) if at else np.zeros((0, 2))


def jitter(rng, spacing, half=90.0):
    ax = np.arange(-half, half, spacing)
    x, z = np.meshgrid(ax, ax)
    return (x + rng.uniform(-0.5, 0.5, x.shape) * spacing).ravel(), (z + rng.uniform(-0.5, 0.5, z.shape) * spacing).ravel()


def surface(x, z):
    """Oberste Grasfläche an jedem Ort: (Höhe, Abstand zur Kante in m – negativ = innen –, liegt auf Gras?)."""
    r = plan.raster()
    h = plan.sample(r.base, x, z)
    edge = plan.sample(MEADOW, x, z)
    grass = edge < 0
    for b in plan.bodies():
        near = np.flatnonzero((x > b.box[0]) & (x < b.box[1]) & (z > b.box[2]) & (z < b.box[3]))
        if not len(near):
            continue
        d = plan.poly_sdf(b.poly, x[near], z[near]) - b.over - plan.LIP
        top = b.y1
        if b.kind == "ramp":
            ax, az, ay, bx, bz, by = b.ramp
            top = ay + (by - ay) * plan.segment_distance(x[near], z[near], (ax, az), (bx, bz))[1]
        on = (d < 0) & (top > h[near])
        h[near] = np.where(on, top, h[near])
        edge[near] = np.where(on, d, edge[near])
        grass[near] = np.where(on, b.top == "grass", grass[near])
    return h, edge, grass


def rows(x, z, h, rng, size=(0.8, 1.25), tint=None):
    n = len(x)
    return np.column_stack([x, -z, h, rng.uniform(0, 2 * np.pi, n), rng.uniform(*size, n), rng.uniform(0, 1, n) if tint is None else tint])


def tiles(name, r, n=4):
    """Teilt die Zeilen einer Art in n × n Kacheln: {„Gras_K12“: Zeilen}; n = 1 lässt die Art als ein Netz."""
    if n == 1:
        return {name: r}
    size = 2 * plan.HALF / n
    i = np.clip(((r[:, 0] + plan.HALF) // size).astype(int), 0, n - 1)
    j = np.clip(((-r[:, 1] + plan.HALF) // size).astype(int), 0, n - 1)
    return {f"{name}_K{a}{b}": r[(i == a) & (j == b)] for a in range(n) for b in range(n) if ((i == a) & (j == b)).any()}


def scatter(light=False):
    global MEADOW
    MEADOW = boden.meadow_foot()
    rng = np.random.default_rng(21)
    r = plan.raster()
    stuff = things()

    def clear(x, z, radius):
        if not len(stuff):
            return np.ones(len(x), bool)
        return np.array([np.hypot(stuff[:, 0] - a, stuff[:, 1] - b).min() > radius for a, b in zip(x, z)])

    out = {}
    # Gras: am Weg und an Kanten dicht, in der Fläche lichter und in großen Flecken
    x, z = jitter(rng, 2.1 if light else 0.6)
    h, edge, grass = surface(x, z)
    path = plan.sample(r.path, x, z)
    patch = 0.5 + 0.5 * wobble(x, z, 0.21, 31.0)
    keep = grass & (edge < -0.25) & (path > 1.5) & (rng.uniform(0, 1, len(x)) < 0.35 + 0.65 * np.maximum(np.maximum(step(4.0, 1.6, path), step(-1.6, -0.3, edge)), patch * patch))
    both = rows(x[keep], z[keep], h[keep] + 0.02, rng, (0.85, 1.45), np.clip(patch[keep] + rng.uniform(-0.2, 0.2, keep.sum()), 0, 1))
    pick = rng.uniform(0, 1, len(both)) < 0.6
    if light:                                                   # sparsame Fassung: eine Grasart in 2 × 2 Kacheln (wenige Zeichenaufrufe)
        out.update(tiles("Gras", both, 2))
    else:
        out.update(tiles("Gras", both[pick]))
        out.update(tiles("GrasB", both[~pick]))
    # Blumen: Farbe wechselt in großen Flecken, die meisten nah am Weg
    x, z = jitter(rng, 6.5 if light else 2.0)
    h, edge, grass = surface(x, z)
    path = plan.sample(r.path, x, z)
    keep = grass & (edge < -0.4) & (path > 1.7) & (rng.uniform(0, 1, len(x)) < 0.25 + 0.6 * step(7.0, 2.0, path)) & clear(x, z, 0.9)
    hue = wobble(x, z, 0.09, 5.0) + rng.uniform(-0.25, 0.25, len(x))
    for name, sel in (("BlumeGelb", hue < -0.12), ("BlumeRosa", (hue >= -0.12) & (hue < 0.2)), ("BlumeWeiss", hue >= 0.2)):
        out.update(tiles(name, rows(x[keep & sel], z[keep & sel], h[keep & sel] + 0.02, rng, (0.9, 1.5)), 1 if light else 4))
    # Farne und Büsche am Fuß der Felswände (auf der Wiese, nicht auf dem Weg, mit Abstand zu allem im Level)
    x, z = jitter(rng, 2.6 if light else 1.3)
    h, edge, grass = surface(x, z)
    wall = np.full(len(x), 9.0)
    for b in plan.bodies():
        if b.kind == "mesa" and b.y1 - b.y0 > 2.5:
            near = np.flatnonzero((x > b.box[0] - 3) & (x < b.box[1] + 3) & (z > b.box[2] - 3) & (z < b.box[3] + 3))
            wall[near] = np.minimum(wall[near], np.abs(plan.poly_sdf(b.poly, x[near], z[near])))
    base = grass & (edge < -0.3) & (plan.sample(r.path, x, z) > 2.2) & (np.abs(h - plan.sample(r.base, x, z)) < 0.05)
    keep = base & (wall > 0.5) & (wall < 2.0) & (rng.uniform(0, 1, len(x)) < 0.55) & clear(x, z, 2.0)
    out["Farn"] = rows(x[keep], z[keep], h[keep] + 0.02, rng, (0.75, 1.25))
    keep = base & (wall > 0.9) & (wall < 2.6) & (rng.uniform(0, 1, len(x)) < 0.10) & clear(x, z, 3.0)
    out["Busch"] = rows(x[keep], z[keep], h[keep] - 0.03, rng, (0.8, 1.5))
    keep = base & (wall > 0.4) & (wall < 1.6) & (rng.uniform(0, 1, len(x)) < 0.07) & clear(x, z, 2.4)
    out["Grossblatt"] = rows(x[keep], z[keep], h[keep] + 0.02, rng, (0.8, 1.3))
    # hohes Gras im Sand am Rand der Wiese
    x, z = jitter(rng, 2.4 if light else 1.1)
    edge, ground = plan.sample(MEADOW, x, z), plan.sample(r.base, x, z)
    keep = (edge > 0.15) & (edge < 1.7) & (ground > 0.9) & ~plan.sample(r.steep.astype(np.float32), x, z).astype(bool) & (plan.sample(r.path, x, z) > 1.8) & (rng.uniform(0, 1, len(x)) < 0.5)
    keep &= ~boden._covered(x, z, ground, 0.0) & (np.hypot(x - S.ARENA[0], z - S.ARENA[1]) > S.ARENA[2] + 1.0)
    out.update(tiles("Hochgras", rows(x[keep], z[keep], ground[keep], rng, (0.7, 1.2)), 1 if light else 4))
    # Strand: Kiesel und Seesterne
    x, z = jitter(rng, 5.5 if light else 3.0)
    ground = plan.sample(r.base, x, z)
    beach = (plan.sample(MEADOW, x, z) > 1.0) & (np.hypot(x * 0.95, z) > 40.0) & ~boden._covered(x, z, ground, 0.0) & (np.hypot(x - S.ARENA[0], z - S.ARENA[1]) > S.ARENA[2] + 1.0)
    keep = beach & (ground > 0.25) & (ground < 1.7) & (rng.uniform(0, 1, len(x)) < 0.45) & clear(x, z, 1.5)
    stones = rows(x[keep], z[keep], ground[keep] - 0.02, rng, (0.6, 1.5))
    pick = rng.uniform(0, 1, len(stones)) < 0.5
    out["Kiesel"], out["KieselB"] = stones[pick], stones[~pick]
    keep = beach & (ground > 0.05) & (ground < 0.6) & (rng.uniform(0, 1, len(x)) < 0.25)
    out["Seestern"] = rows(x[keep], z[keep], ground[keep] + 0.01, rng, (0.7, 1.5))
    # Schilf im flachen Wasser am Ufer des Sees
    x, z = jitter(rng, 2.6 if light else 1.3)
    ground = plan.sample(r.base, x, z)
    keep = (np.hypot(x - S.LAKE[0], z - S.LAKE[1]) < S.LAKE[2] + 3.0) & (ground > S.LAKE_SURFACE - 0.5) & (ground < S.LAKE_SURFACE + 0.25) & (rng.uniform(0, 1, len(x)) < 0.6) & clear(x, z, 1.6)
    out["Schilf"] = rows(x[keep], z[keep], ground[keep], rng, (0.8, 1.3))
    return {k: v for k, v in out.items() if len(v)}
