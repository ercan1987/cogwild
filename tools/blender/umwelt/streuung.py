"""Bewuchs der Grafikprobe verteilen: wo welche Pflanze steht. Gibt je Pflanzenart eine Liste (x, y, z, Drehung, Größe, Farbton 0..1)
zurück. Regeln aus dem Grundriss (probe_plan.py): Gras überall auf den Grasdecken außer auf dem Weg, am Wegrand und an den Kanten
dichter und höher; Blumen in Gruppen entlang des Wegs; Farne am Weg und am Fuß der Klippen; Schilf und Seerosen am flachen Ufer;
Großblattpflanzen, hohes Gras und Palmen an gesetzten Stellen; Ranken hängen von den Kanten der Klippen."""
import numpy as np

import probe_plan as plan
from felder import step, wobble

PALMS = [  # x, y, Drehung, Größe, Art (0 = hoch und gerade, 1 = kürzer und geneigt)
    (-11.5, 3.6, 0.6, 1.0, 1), (11.8, 5.2, 2.6, 1.05, 0), (-4.6, -2.6, 2.2, 0.8, 1), (4.9, 0.4, 5.4, 0.85, 1), (13.5, -9.6, 4.2, 0.95, 1), (-15.2, -10.2, 1.0, 0.9, 1),
    (3.2, 13.2, 0.3, 1.0, 0), (-12.6, 9.6, 3.9, 0.95, 0), (15.6, 15.5, 1.9, 0.9, 1), (-1.4, 9.6, 4.9, 0.8, 1), (9.8, -12.4, 0.2, 0.7, 1)]
BIG_LEAVES = [(-2.3, -17.2), (4.3, -17.0), (-3.4, -16.0), (-5.6, -16.6), (-8.2, -15.2), (-6.4, -18.4), (6.6, -17.6), (10.6, -16.0), (8.0, -18.6), (-6.6, 1.6), (5.6, -5.6), (-1.6, 4.8), (-5.6, 7.4), (11.6, 9.0),
              (7.6, 2.6), (-14.6, 5.0), (3.6, 9.8), (-9.4, 4.4), (12.8, -11.6), (-12.2, -12.4)]
REEDS = [(-4.6, -9.0), (-6.2, -7.4), (-3.6, -5.0), (5.4, -8.2), (7.0, -10.0), (6.2, -4.4), (-8.6, -0.4), (9.4, -17.4), (11.4, -15.2), (7.4, -19.4), (-9.8, -16.8),
         (-3.4, -1.6), (4.8, -1.0), (-11.0, -8.6), (11.2, -7.8)]
LILIES = [(-7.8, -6.6), (-9.6, -4.0), (-6.0, -4.8), (8.2, -8.6), (10.0, -6.0), (7.4, -1.0), (-12.0, -2.4), (12.6, -3.2)]


def grassland(x, y):
    """(liegt auf einer Grasdecke, Abstand zur Kante nach innen, Höhe der Oberseite)."""
    inside, edge, top = np.zeros(np.shape(x), bool), np.full(np.shape(x), 9.0), np.zeros(np.shape(x))
    for foot, height, _seed, _flare in plan.bodies(x, y):
        better = (foot < -0.12) & (height + 0.07 >= top - 1e-6)
        top = np.where(better, height + 0.07, top)
        edge = np.where(better, -foot, edge)
        inside |= foot < -0.12
    free = (plan.tower(x, y)[0] > 0.6) & (np.hypot(x - plan.POND[0], y - plan.POND[1]) > plan.POND_R + 0.25) & (np.abs(top - plan.ground(x, y)) < 0.05)
    return inside & free, edge, top


def jitter(rng, spacing, lo=-26.0, hi=30.0):
    ax = np.arange(lo, hi, spacing)
    x, y = np.meshgrid(ax, ax)
    return (x + rng.uniform(-0.5, 0.5, x.shape) * spacing).ravel(), (y + rng.uniform(-0.5, 0.5, y.shape) * spacing).ravel()


def rows(x, y, z, rng, size=(0.8, 1.25), tint=None):
    n = len(x)
    return np.column_stack([x, y, z, rng.uniform(0, 2 * np.pi, n), rng.uniform(*size, n) if np.ndim(size[0]) == 0 else size[0],
                            rng.uniform(0, 1, n) if tint is None else tint])


def scatter(light=False):
    rng = np.random.default_rng(12)
    out = {}
    # Gras: Dichte nach Lage – am Weg und an der Kante voll, in der Fläche lichter
    x, y = jitter(rng, 0.8 if light else 0.36)
    ok, edge, top = grassland(x, y)
    path = plan.path_distance(x, y)
    keep = ok & (path > 1.55) & (rng.uniform(0, 1, len(x)) < 0.50 + 0.5 * np.maximum(step(4.0, 1.6, path), step(1.6, 0.2, edge)))
    size = 0.85 + 0.55 * np.maximum(step(3.2, 1.6, path), step(1.2, 0.15, edge))[keep] * rng.uniform(0.6, 1.0, keep.sum()) + rng.uniform(-0.15, 0.15, keep.sum())
    patch = 0.5 + 0.5 * wobble(x[keep], y[keep], 0.25, 31.0)
    both = rows(x[keep], y[keep], top[keep] - 0.03, rng, (size,), np.clip(patch + rng.uniform(-0.2, 0.2, keep.sum()), 0, 1))
    pick = rng.uniform(0, 1, len(both)) < 0.6
    out["Gras"], out["GrasB"] = both[pick], both[~pick]
    # kurze Büschel im Weg zwischen den Platten
    x, y = jitter(rng, 0.8)
    ok, edge, top = grassland(x, y)
    path = plan.path_distance(x, y)
    keep = ok & (path > 0.9) & (path < 1.55) & (rng.uniform(0, 1, len(x)) < 0.5)
    out["GrasB"] = np.vstack([out["GrasB"], rows(x[keep], y[keep], top[keep] - 0.16, rng, (0.5, 0.8))])
    # Blumen: Gruppen einer Farbe, die meisten nah am Weg
    x, y = jitter(rng, 2.3)
    ok, edge, top = grassland(x, y)
    path = plan.path_distance(x, y)
    centres = np.flatnonzero(ok & (path > 1.8) & (rng.uniform(0, 1, len(x)) < (0.8 if light else 1.0) * (0.30 + 0.6 * step(7.0, 2.0, path))))
    groups = {"BlumeWeiss": [], "BlumeRosa": [], "BlumeGelb": []}
    for i in centres:
        kind = rng.choice(list(groups), p=(0.45, 0.3, 0.25))
        k = int(rng.integers(4, 8) if light else rng.integers(5, 11))
        gx, gy = x[i] + rng.normal(0, 0.55, k), y[i] + rng.normal(0, 0.55, k)
        gok, _e, gtop = grassland(gx, gy)
        gok &= plan.path_distance(gx, gy) > 1.5
        groups[kind].append(rows(gx[gok], gy[gok], gtop[gok] - 0.02, rng, (0.8, 1.3)))
    for i, (fx, fy, fz, fr) in enumerate(plan.FLOATERS):                 # auch auf den schwebenden Inseln wächst etwas
        k = 5 if light else 14
        q, d = rng.uniform(0, 2 * np.pi, k), fr * np.sqrt(rng.uniform(0.02, 0.6, k))
        top = fz + 0.30 - 0.16 * (d / fr) ** 2
        out["Gras"] = np.vstack([out["Gras"], rows(fx + d * np.cos(q), fy + d * np.sin(q), top - 0.03, rng, (0.8, 1.3))])
        groups[list(groups)[i % 3]].append(rows(fx + 0.7 * d[:3] * np.cos(q[:3] + 1.0), fy + 0.7 * d[:3] * np.sin(q[:3] + 1.0), fz + 0.30 - 0.16 * (0.7 * d[:3] / fr) ** 2 - 0.02, rng, (0.8, 1.2)))
    for kind, parts in groups.items():
        out[kind] = np.vstack(parts) if parts else np.zeros((0, 6))
    # Farne: beidseits des Wegs und am Fuß der Klippen
    x, y = jitter(rng, 1.5)
    ok, edge, top = grassland(x, y)
    path = plan.path_distance(x, y)
    foot_up = plan.upper(x, y)[0]
    at_wall = (foot_up > 0.5) & (foot_up < 1.6) | (np.abs(plan.tower(x, y)[1] - 0.9) < 0.5)
    keep = ok & (((path > 1.9) & (path < 3.0) & (rng.uniform(0, 1, len(x)) < 0.55)) | (at_wall & (rng.uniform(0, 1, len(x)) < 0.6)) | ((edge < 0.9) & (rng.uniform(0, 1, len(x)) < 0.22)))
    out["Farn"] = rows(x[keep], y[keep], top[keep] - 0.03, rng, (0.75, 1.25))
    # Hohes Gras: im Sand am Rand der Grasdecken und auf den Dünen
    x, y = jitter(rng, 1.3)
    sand = plan.sand(x, y)
    near = np.min([b[0] for b in plan.bodies(x, y)], axis=0)
    keep = (sand > 0.45) & (near > 0.15) & (plan.ground(x, y) - sand < 0.01) & (rng.uniform(0, 1, len(x)) < 0.10 + 0.75 * step(1.8, 0.3, near))
    out["Hochgras"] = rows(x[keep], y[keep], sand[keep], rng, (0.7, 1.2))
    for name, places, size in (("Grossblatt", BIG_LEAVES, (0.85, 1.3)), ("Schilf", REEDS, (0.8, 1.2)), ("Seerose", LILIES, (0.9, 1.5))):
        p = np.array(places)
        z = np.zeros(len(p)) if name == "Seerose" else np.maximum(plan.ground(p[:, 0], p[:, 1]), -0.05)
        row = rows(p[:, 0], p[:, 1], z, rng, size)
        out[name] = row if name == "Grossblatt" else row[plan.ground(p[:, 0], p[:, 1]) - plan.sand(p[:, 0], p[:, 1]) < 0.02]      # Schilf und Seerosen nicht auf Geröll
    out["Seerose"] = np.vstack([out["Seerose"], [[plan.POND[0] + 0.5, plan.POND[1] - 0.3, plan.T1 - 0.12, 1.0, 0.9, 0.5]]])
    p = np.array(PALMS)
    palms, kinds = palm_rows()
    out["Palme"], out["PalmeB"] = palms[kinds == 0], palms[kinds == 1]
    # Pilze: verstreut im Gras, gehäuft unter dem Riesenbaum
    x, y = jitter(rng, 2.6 if light else 1.6)
    ok, edge, top = grassland(x, y)
    tree = np.hypot(x - plan.TREE[0], y - plan.TREE[1])
    keep = ok & (plan.path_distance(x, y) > 2.2) & (((wobble(x, y, 0.3, 77.0) > 0.2) & (rng.uniform(0, 1, len(x)) < 0.5)) | ((tree > 3.4) & (tree < 7.5) & (rng.uniform(0, 1, len(x)) < 0.8)))
    out["Pilz"] = rows(x[keep], y[keep], top[keep] - 0.02, rng, (0.8, 2.0))
    # Büsche: an den Kanten der Terrassen und am Fuß der Felswände
    x, y = jitter(rng, 2.6 if light else 1.5)
    ok, edge, top = grassland(x, y)
    foot_up = plan.upper(x, y)[0]
    keep = ok & (plan.path_distance(x, y) > 2.6) & (((edge < 1.2) & (rng.uniform(0, 1, len(x)) < 0.35)) | ((foot_up > 0.6) & (foot_up < 2.0) & (rng.uniform(0, 1, len(x)) < 0.5)))
    out["Busch"] = rows(x[keep], y[keep], top[keep] - 0.05, rng, (0.8, 1.6))
    # Seesterne: am Spülsaum
    x, y = jitter(rng, 1.7)
    sand = plan.sand(x, y)
    keep = (sand > 0.0) & (sand < 0.45) & (plan.ground(x, y) - sand < 0.01) & (rng.uniform(0, 1, len(x)) < 0.3)
    out["Seestern"] = rows(x[keep], y[keep], sand[keep] + 0.01, rng, (0.7, 1.5))
    out["Ranke"] = vines(rng, 4.5 if light else 0.95)
    # Kiesel: lose über den Strand, am Wasser dichter
    x, y = jitter(rng, 2.0 if light else 1.3)
    sand = plan.sand(x, y)
    keep = (sand > -0.25) & (plan.ground(x, y) - sand < 0.01) & (rng.uniform(0, 1, len(x)) < 0.10 + 0.5 * step(0.5, 0.0, sand))
    stones = rows(x[keep], y[keep], sand[keep] - 0.02, rng, (0.5, 1.9))
    x, y = jitter(rng, 1.4 if light else 1.0)                              # Kiesel auch am Wegrand im Gras
    ok, edge, top = grassland(x, y)
    path = plan.path_distance(x, y)
    keep = ok & (path > 0.95) & (path < 1.9) & (rng.uniform(0, 1, len(x)) < 0.4)
    stones = np.vstack([stones, rows(x[keep], y[keep], top[keep] - 0.05, rng, (0.5, 1.3))])
    pick = rng.uniform(0, 1, len(stones)) < 0.5
    out["Kiesel"], out["KieselB"] = stones[pick], stones[~pick]
    # Blumen vorn am Strand, die den Blick einrahmen
    front = np.array([(-2.9, -16.6), (-1.7, -16.4), (-3.3, -17.4), (3.7, -16.4), (5.0, -16.8), (4.6, -15.8), (3.2, -17.6)])
    out["BlumeRosa"] = np.vstack([out["BlumeRosa"], rows(front[:, 0], front[:, 1], plan.sand(front[:, 0], front[:, 1]), rng, (1.6, 2.4))])
    for kind, rows_ in out.items():                                       # an den gebauten Orten wächst nichts
        if len(rows_):
            out[kind] = rows_[plan.places(rows_[:, 0], rows_[:, 1]) > 0]
    return out


def palm_rows():
    """Die Palmen mit fester Drehung, Größe und Farbton (Reihen wie bei scatter) und ihre Art (0 = hoch, 1 = geneigt). Fest, damit
    PC- und Browser-Fassung dieselben Palmen zeigen und die Stoßflächen der Stämme passen."""
    p = np.array(PALMS)
    return np.column_stack([p[:, 0], p[:, 1], plan.ground(p[:, 0], p[:, 1]), p[:, 2], p[:, 3], (np.arange(len(p)) * 0.37) % 1.0]), p[:, 4]


def vines(rng, spacing):
    """Ranken an den Kanten der Klippen: Punkte auf der Kantenlinie, dort wo es darunter wirklich abwärts geht; Drehung zeigt nach außen."""
    x, y = jitter(rng, 0.2)
    found = []
    for index in range(len(plan.bodies(x[:1], y[:1]))):
        foot, top, _seed, _flare = plan.bodies(x, y)[index]
        e = 0.05
        gx = (plan.bodies(x + e, y)[index][0] - foot) / e
        gy = (plan.bodies(x, y + e)[index][0] - foot) / e
        norm = np.maximum(np.hypot(gx, gy), 1e-6)
        ox, oy = x - gx / norm * foot, y - gy / norm * foot                    # auf die Kante schieben
        drop = (top - plan.ground(ox + gx / norm * 0.8, oy + gy / norm * 0.8)) > 1.4
        keep = (np.abs(foot) < 0.1) & drop & (plan.tower(ox, oy)[0] > 0.3)
        cell = set()
        for i in np.flatnonzero(keep):
            key = (int(ox[i] / spacing), int(oy[i] / spacing))
            if key not in cell and rng.uniform() < 0.7:
                cell.add(key)
                found.append((ox[i], oy[i], top[i] - 0.22, np.arctan2(gy[i], gx[i]) - np.pi / 2, rng.uniform(0.7, 1.5), rng.uniform(0, 1)))
    return np.array(found) if found else np.zeros((0, 6))
