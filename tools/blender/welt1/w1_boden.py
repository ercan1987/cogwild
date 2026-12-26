"""Grundgelände von Welt 1 in Blender-Achsen (x = Osten, y = Norden = -z der Welt, z = Höhe): Sand und Meeresboden als Höhennetz,
die Wiese als wulstige Grasdecke mit lappigem Rand (wie die Decken der Felsen), Meer und See als Wasserflächen und die
Lauffläche des Grundgeländes für die Kollision."""
import numpy as np

import w1_plan as plan
from felder import step, wobble, wobble3
from w1_fels import Grid, _above_ground, cap

S = plan.S
TILE = 48.0


def _net(ax, ay, h):
    """Höhennetz über zwei Achsen: (Punkte, Vierecke, von oben gesehen gegen den Uhrzeigersinn)."""
    x, y = np.meshgrid(ax, ay, indexing="ij")
    v = np.column_stack([x.ravel(), y.ravel(), np.asarray(h, np.float32).ravel()]).astype(np.float32)
    n = len(ay)
    i = (np.arange(len(ax) - 1)[:, None] * n + np.arange(n - 1)[None, :]).ravel()
    return v, np.column_stack([i, i + n, i + n + 1, i + 1]).astype(np.int32)


def _covered(x, zw, h, shrink):
    """Liegt der Ort tief im Inneren eines Felsteils, das bis unter den Boden reicht? Dort braucht es keinen Boden. Gerechnet wird
    mit den an Höhlen zerschnittenen Teilen (S.pieces): In Höhlen und Hallen bleibt der Boden erhalten."""
    out = np.zeros(x.shape, bool)
    for (_name, poly, y0, y1, _top, _flare, _under) in S.pieces():
        xs, zs = [q[0] for q in poly], [q[1] for q in poly]
        near = (x > min(xs)) & (x < max(xs)) & (zw > min(zs)) & (zw < max(zs))
        if near.any():
            out[near] |= (plan.poly_sdf([(q[0], q[1]) for q in poly], x[near], zw[near]) < -shrink) & (y0 <= h[near] - 0.3) & (y1 > h[near] + 0.5)
    return out


def ground(cell, half=96.0, far=170.0, cut=True):
    """Sand, Meeresboden und Steilhänge als ein Höhennetz; außen ein grober Rand bis in den Nebel."""
    r = plan.raster()
    ax = np.arange(-half, half + cell * 0.5, cell)
    ax = np.concatenate([[-far, -(half + 30)], ax, [half + 30, far]])
    x, y = np.meshgrid(ax, ax, indexing="ij")
    h = plan.sample(r.base, x.ravel(), -y.ravel()).reshape(x.shape)
    h[(np.abs(x) > half) | (np.abs(y) > half)] = -7.0
    v, f = _net(ax, ax, h)
    if cut:
        mid = v[f].mean(axis=1)
        f = f[~_covered(mid[:, 0], -mid[:, 1], mid[:, 2], cell + 1.2)]
    return v, f


def meadow_foot():
    """Abstand zum Rand der Wiese (innen negativ) auf dem Insel-Raster: Grasland ohne das Innere der Felsmassive."""
    r = plan.raster()
    x, z = np.meshgrid(r.axis, r.axis, indexing="ij")
    foot = r.foot.copy()
    for b in plan.bodies():
        if b.kind != "mesa":
            continue
        i = slice(max(int((b.box[0] + plan.HALF) / plan.STEP), 0), int((b.box[1] + plan.HALF) / plan.STEP) + 2)
        j = slice(max(int((b.box[2] + plan.HALF) / plan.STEP), 0), int((b.box[3] + plan.HALF) / plan.STEP) + 2)
        inside = plan.poly_sdf(b.poly, x[i, j], z[i, j])
        foot[i, j] = np.where(b.y0 <= r.base[i, j], np.maximum(foot[i, j], -(inside + 1.0)), foot[i, j])
    return foot


def meadow(cell=0.15):
    """Wiese in Kacheln von 48 m: Liste aus (Name, Punkte, Dreiecke). Unter den Wegen liegt die Decke tiefer (dort liegen Platten)."""
    r = plan.raster()
    foot_all = meadow_foot()
    out = []
    edges = np.arange(-plan.HALF, plan.HALF, TILE)
    for i, x0 in enumerate(edges):
        for j, z0 in enumerate(edges):
            a, b = int((x0 + plan.HALF) / plan.STEP), int((z0 + plan.HALF) / plan.STEP)
            n = int(TILE / plan.STEP) + 1
            inside = foot_all[a:a + n, b:b + n] < 0.3
            if not inside.any():
                continue
            heights = r.base[a:a + n, b:b + n][inside]
            g = Grid((x0 - 0.45, -(z0 + TILE) - 0.45, float(heights.min()) - 1.7), (x0 + TILE + 0.45, -z0 + 0.45, float(heights.max()) + 0.5), cell)
            x2, y2 = np.broadcast_arrays(g.x[:, :, 0], g.y[:, :, 0])
            foot = plan.sample(foot_all, x2.ravel(), -y2.ravel()).reshape(x2.shape)[:, :, None]
            # an der Kachelgrenze endet die Decke genau auf der Linie, damit die Nachbarn lückenlos anschließen
            fence = np.maximum(np.maximum(x0 - g.x, g.x - (x0 + TILE)), np.maximum(-(z0 + TILE) - g.y, g.y + z0))
            trench = 0.14 * step(1.75, 1.2, plan.sample(r.path, x2.ravel(), -y2.ravel()).reshape(x2.shape))
            top = (plan.sample(r.base, x2.ravel(), -y2.ravel()).reshape(x2.shape) - trench)[:, :, None]
            mesh = _above_ground(g.mesh(np.maximum(cap(g.z, foot, top, x2, y2, 70.0), fence)), r, 0.22)
            if mesh is not None and len(mesh[1]):
                out.append((f"Wiese_{i}{j}", mesh[0], mesh[1]))
    return out


def blob(rings, seg, power):
    """Gerundeter Quader als Gitternetz (Punkte, Vierecke; Außenseite vorn) – wie in tools/blender/umwelt/gelaende.py."""
    a = np.linspace(0, np.pi, rings + 1)[:, None]
    b = np.linspace(0, 2 * np.pi, seg, endpoint=False)[None, :]
    sgn = lambda t: np.sign(t) * np.abs(t) ** (2.0 / power)
    v = np.stack([sgn(np.sin(a)) * sgn(np.cos(b)), sgn(np.sin(a)) * sgn(np.sin(b)), sgn(np.cos(a)) * np.ones_like(b)], -1).reshape(-1, 3)
    f = [(r * seg + s, (r + 1) * seg + s, (r + 1) * seg + (s + 1) % seg, r * seg + (s + 1) % seg) for r in range(rings) for s in range(seg)]
    return v.astype(np.float32), np.array(f, np.int32)


def boulders(light=False):
    """Lose Felsbrocken und Felszähne aus w1_form: runde, leicht kantige Klumpen mit Buckeln; Zähne stehen schief."""
    vs, fs, n = [], [], 0
    for i, ((x, y, z), (rx, ry, rz)) in enumerate(plan.w1_form.BOULDERS):
        v, f = blob(5, 8, 3.4) if light else blob(12, 18, 3.4)
        rng = np.random.default_rng(100 + i)
        for _ in range(4):                                      # ein paar schräge Flächen abschleifen
            face = rng.normal(size=3)
            face[2] = abs(face[2]) * 0.6
            face /= np.linalg.norm(face)
            v = v - np.maximum(v @ face - rng.uniform(0.62, 0.8), 0)[:, None] * face * 0.85
        yaw = rng.uniform(0, 6.283)
        v = v @ np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]]).T
        v = v * (1 + 0.10 * wobble3(v[:, 0] * 2 + i, v[:, 1] * 2, v[:, 2] * 2, 1.1, i)[:, None]) * np.array((rx, rz, ry)) + np.array((x, -z, y))
        if ry > 1.7 * max(rx, rz):
            v = v + np.array([rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.0]) * (v[:, 2] - (y - ry))[:, None]
        vs.append(v)
        fs.append(f + n)
        n += len(v)
    return np.vstack(vs).astype(np.float32), np.vstack(fs)


def slabs(light=False):
    """Steinplatten auf den Wegen und Erdrampen: breite, abgerundete Tritte, schief verlegt. Sie liegen knapp über der Lauffläche."""
    rng = np.random.default_rng(5)
    lines = [[(x, z, None) for x, z in line] for line in S.PATHS]
    lines += [[(ax, az, ay), (bx, bz, by)] for (ax, az, ay, bx, bz, by, _w, kind) in S.ramp_list() if kind == "path"]
    vs, fs, n = [], [], 0
    for line in lines:
        for (ax, az, ay), (bx, bz, by) in zip(line, line[1:]):
            length = float(np.hypot(bx - ax, bz - az))
            at = rng.uniform(0.2, 0.9)
            while at < length - 0.3:
                t = at / length
                x, z = ax + (bx - ax) * t, az + (bz - az) * t
                top = (S.height(x, z) if ay is None else ay + (by - ay) * t) + 0.05 + rng.uniform(-0.015, 0.02)
                size = np.array([0.56 * rng.uniform(0.86, 0.98), rng.uniform(1.0, 1.35), 0.18])
                v, f = blob(3, 6, 5.0) if light else blob(7, 14, 5.0)
                v = v * (1 + 0.035 * wobble3(v[:, 0] * 3 + at, v[:, 1] * 3, v[:, 2] * 3, 1.0, at)[:, None]) * size
                yaw = np.arctan2(-(bz - az), bx - ax) + rng.uniform(-0.24, 0.24)
                cs, sn = np.cos(yaw), np.sin(yaw)
                vs.append(np.column_stack([x + v[:, 0] * cs - v[:, 1] * sn + rng.uniform(-0.15, 0.15), -z + v[:, 0] * sn + v[:, 1] * cs, top - 0.18 + v[:, 2]]))
                fs.append(f + n)
                n += len(v)
                at += 1.12 + rng.uniform(0.12, 0.3)
    return np.vstack(vs).astype(np.float32), np.vstack(fs)


def sea(cell, half=100.0, far=(140.0, 220.0, 420.0)):
    """Meer auf Höhe 0: (Punkte, Vierecke, Tiefe 0..1, Ufernähe 0..1). Flächen ganz über Land entfallen."""
    r = plan.raster()
    ax = np.concatenate([-np.array(far[::-1]), np.arange(-half, half + cell * 0.5, cell), np.array(far)])
    x, y = np.meshgrid(ax, ax, indexing="ij")
    base = plan.sample(r.base, x.ravel(), -y.ravel()).reshape(x.shape)
    base[(np.abs(x) > plan.HALF) | (np.abs(y) > plan.HALF)] = -7.0
    depth = np.clip(-base, 0, 3.0)
    shore = depth * 3.4
    for b in plan.bodies():
        if b.kind == "mesa" and b.y0 < 0.0 < b.y1:
            near = (x > b.box[0] - 3) & (x < b.box[1] + 3) & (-y > b.box[2] - 3) & (-y < b.box[3] + 3)
            shore[near] = np.minimum(shore[near], np.maximum(plan.poly_sdf(b.poly, x[near], -y[near]), 0))
    v, f = _net(ax, ax, np.zeros(x.shape))
    f = f[(base.ravel()[f] < 0.3).any(axis=1)]
    return v, f, (depth / 3.0).ravel(), (1 - np.clip(shore / 2.4, 0, 1)).ravel()


def lake(cell):
    """Tiefer See: Wasserfläche auf seiner eigenen Höhe."""
    r = plan.raster()
    cx, cz, rad = S.LAKE
    ax, ay = np.arange(cx - rad - 5, cx + rad + 5 + cell * 0.5, cell), np.arange(-cz - rad - 5, -cz + rad + 5 + cell * 0.5, cell)
    x, y = np.meshgrid(ax, ay, indexing="ij")
    base = plan.sample(r.base, x.ravel(), -y.ravel()).reshape(x.shape)
    v, f = _net(ax, ay, np.full(x.shape, S.LAKE_SURFACE))
    f = f[(base.ravel()[f] < S.LAKE_SURFACE + 0.15).any(axis=1)]
    depth = np.clip(S.LAKE_SURFACE - base, 0, 3.0)
    return v, f, (depth / 3.0).ravel(), (1 - np.clip(depth * 3.4 / 2.4, 0, 1)).ravel()


def walk(cell=1.0, half=86.0, far=170.0):
    """Lauffläche des Grundgeländes für die Kollision: dieselbe Höhenfunktion wie der Sand, im 1-m-Raster."""
    r = plan.raster()
    ax = np.concatenate([[-far], np.arange(-half, half + cell * 0.5, cell), [far]])
    x, y = np.meshgrid(ax, ax, indexing="ij")
    h = plan.sample(r.base, x.ravel(), -y.ravel()).reshape(x.shape)
    h[(np.abs(x) > half) | (np.abs(y) > half)] = -7.0
    v, f = _net(ax, ax, h)
    mid = v[f].mean(axis=1)
    return v, f[~_covered(mid[:, 0], -mid[:, 1], mid[:, 2], cell + 1.6)]
