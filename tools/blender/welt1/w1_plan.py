"""Welt 1 (Klapperklippen) als Felder für den Geländebau im Stil der Grafikprobe. Die Form kommt unverändert aus
tools/blender/island_shape.py (Godot-Achsen: x = Osten, z = Süden, y = Höhe) – daraus entsteht auch die Lauffläche, auf der alle
Aufgaben stehen. Hier: Raster der Insel (Höhe, Rand des Graslands, Abstand zum Weg), die Felskörper mit Grundriss und die Gruppen
sich berührender Körper, die zusammen als eine Skulptur gebaut werden."""
import math
import os
import sys
from types import SimpleNamespace

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "../umwelt")]
import island_shape as S  # noqa: E402
import w1_form  # noqa: E402

w1_form.apply()                   # Graskuppen und lose Brocken zwischen den Orten (nur im laufenden Programm)

HALF, STEP = 96.0, 0.25           # Raster der Insel: -96..96 m in x und z, alle 25 cm
CACHE = "/tmp/w1_raster.npz"
LIP = 0.22                        # so weit ragt die Oberkante der Lauffläche über den Grundriss (wie tools/blender/island_mesh.py)
_raster = None


def poly_sdf(poly, x, z):
    """Abstand zum Rand eines Vielecks in Metern, innen negativ. x, z: gleich geformte Felder."""
    d2, inside = np.full(np.shape(x), 1e18), np.zeros(np.shape(x), bool)
    with np.errstate(divide="ignore", invalid="ignore"):
        for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
            ex, ez = bx - ax, bz - az
            t = np.clip(((x - ax) * ex + (z - az) * ez) / max(ex * ex + ez * ez, 1e-12), 0, 1)
            d2 = np.minimum(d2, (x - ax - ex * t) ** 2 + (z - az - ez * t) ** 2)
            inside ^= ((az > z) != (bz > z)) & (x < (bx - ax) * (z - az) / (bz - az) + ax)
    return np.where(inside, -1.0, 1.0) * np.sqrt(d2)


def segment_distance(x, z, a, b):
    ex, ez = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * ex + (z - a[1]) * ez) / max(ex * ex + ez * ez, 1e-12), 0, 1)
    return np.hypot(x - a[0] - ex * t, z - a[1] - ez * t), t


def raster():
    """Felder über die ganze Insel (Index [x, z]): axis, base = Höhe des Grundgeländes, foot = Abstand zum Rand des Graslands
    (innen negativ), path = Abstand zum nächsten Weg, steep = Steilhang (Kaimauer, Seebecken, Höhlengraben)."""
    global _raster
    if _raster is not None:
        return _raster
    stamp = "".join(str(os.path.getmtime(f)) for f in (S.__file__, __file__, w1_form.__file__))
    if os.path.exists(CACHE):
        data = np.load(CACHE)
        if str(data["stamp"]) == stamp:
            _raster = SimpleNamespace(**{k: data[k] for k in ("axis", "base", "foot", "path", "steep")})
            return _raster
    axis = np.arange(-HALF, HALF + STEP / 2, STEP)
    x, z = np.meshgrid(axis, axis, indexing="ij")
    base = np.frompyfunc(S.base, 2, 1)(x, z).astype(np.float32)
    land = np.frompyfunc(S.land_factor, 2, 1)(x, z).astype(np.float32)
    inland = np.frompyfunc(lambda a, b: S.region(a, b) == "land", 2, 1)(x, z).astype(bool)
    gx, gz = np.gradient(base, STEP)
    steep = np.hypot(gx, gz) > 1.1
    grass = (base > 1.62) & (land > 0.6) & inland & ~ndimage.binary_dilation(steep, iterations=3)
    grass = ndimage.binary_opening(grass, iterations=3)
    foot = ndimage.gaussian_filter((ndimage.distance_transform_edt(~grass) - ndimage.distance_transform_edt(grass)) * STEP, 2.0).astype(np.float32)
    path = np.full(x.shape, 99.0, np.float32)
    for line in S.PATHS:
        for a, b in zip(line, line[1:]):
            path = np.minimum(path, segment_distance(x, z, a, b)[0])
    for (ax, az, _ay, bx, bz, _by, w, kind) in S.ramp_list():
        if kind == "path":
            path = np.minimum(path, np.maximum(segment_distance(x, z, (ax, az), (bx, bz))[0] - w * 0.5 + 1.7, 0))
    np.savez(CACHE, stamp=stamp, axis=axis, base=base, foot=foot, path=path.astype(np.float32), steep=steep)
    _raster = SimpleNamespace(axis=axis, base=base, foot=foot, path=path, steep=steep)
    return _raster


def sample(field, x, z):
    """Wert eines Rasterfelds an beliebigen Orten (zwischen den Rasterpunkten gemittelt)."""
    x, z = np.atleast_1d(np.asarray(x, np.float64)), np.atleast_1d(np.asarray(z, np.float64))
    return ndimage.map_coordinates(field.astype(np.float32), [(x + HALF) / STEP, (z + HALF) / STEP], order=1, mode="nearest")


def _body(name, kind, poly, y0, y1, top, flare, seed, centre, depth=0.0, ramp=None):
    poly = [(p[0], p[1]) for p in poly]
    radius = sum(math.hypot(x - centre[0], z - centre[1]) for x, z in poly) / len(poly)
    over = flare * radius
    pad = LIP + over + 1.1
    xs, zs = [p[0] for p in poly], [p[1] for p in poly]
    return SimpleNamespace(name=name, kind=kind, poly=poly, y0=y0, y1=y1, top=top, flare=flare, seed=seed, centre=centre, radius=radius, over=over,
                           depth=depth, ramp=ramp, box=(min(xs) - pad, max(xs) + pad, min(zs) - pad, max(zs) + pad))


def bodies():
    """Alle Felskörper der Insel: Massive, Simse, schwebende Felsen und die Erdrampen der Wege."""
    out = []
    for (name, cx, cz, rx, rz, y0, y1, top, flare, seed, n) in S.MESAS:
        out.append(_body(name, "mesa", S.blob(cx, cz, rx, rz, seed, n), y0, y1, top, flare, seed, (cx, cz)))
    for i, (x, z, r, t) in enumerate(S.LEDGES):
        out.append(_body(f"Sims{i}", "ledge", S.blob(x, z, r, r * 0.8, 20 + i, 10), t - 1.3, t, "grass", 0.15, 20 + i, (x, z)))
    for (name, x, z, rx, rz, top, thick, depth, kind) in S.FLOATS:
        out.append(_body(name, "float", S.blob(x, z, rx, rz, 40 + len(name) + int(top), 12 if rx < 4 else 18), top - thick, top, kind, 0.1,
                         40 + len(name), (x, z), depth=depth))
    for i, (ax, az, ay, bx, bz, by, w, kind) in enumerate(S.ramp_list()):
        if kind != "path":
            continue
        length = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / length * w * 0.5, (bx - ax) / length * w * 0.5
        rect = [(ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz)]
        out.append(_body(f"Rampe{i}", "ramp", rect, min(ay, by) - 1.5, max(ay, by), "grass", 0.0, 60 + i, ((ax + bx) / 2, (az + bz) / 2), ramp=(ax, az, ay, bx, bz, by)))
    return out


def groups():
    """Körper, deren Umrisse sich berühren, als Gruppen: Sie werden gemeinsam geformt und verschmelzen weich. Schwebende Felsen
    bleiben einzeln; Rampen und Simse schließen sich dem Massiv an, an dem sie hängen, verbinden aber keine Massive miteinander."""
    all_ = bodies()
    mesas = [b for b in all_ if b.kind == "mesa"]
    parent = list(range(len(mesas)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def gap(a, b):
        """Kleinster Abstand zweier Umrisse (0 = sie überlappen); nur wenn sie auch in der Höhe aneinanderstoßen."""
        if a.box[0] > b.box[1] or b.box[0] > a.box[1] or a.box[2] > b.box[3] or b.box[2] > a.box[3] or a.y0 > b.y1 + 1.0 or b.y0 > a.y1 + 1.0:
            return 99.0
        pa, pb = np.array(a.poly), np.array(b.poly)
        return float(max(min(poly_sdf(b.poly, pa[:, 0], pa[:, 1]).min(), poly_sdf(a.poly, pb[:, 0], pb[:, 1]).min()), 0.0))

    for i, a in enumerate(mesas):
        for j in range(i):
            if gap(a, mesas[j]) < 0.8:
                parent[find(i)] = find(j)
    sets = {}
    for i, b in enumerate(mesas):
        sets.setdefault(find(i), []).append(b)
    out = list(sets.values())
    for b in all_:
        if b.kind == "float":
            out.append([b])
        elif b.kind in ("ledge", "ramp"):
            near = [(max(m.y1 for m in g if gap(b, m) < 1.5), k) for k, g in enumerate(out) if any(m.kind == "mesa" and gap(b, m) < 1.5 for m in g)]
            if near:
                out[max(near)[1]].append(b)
            else:
                out.append([b])
    return out


def region(group):
    """Sechs Gegenden, zu denen die Netze für die Ausgabe zusammengefasst werden (wenige Netze = wenige Zeichenaufrufe)."""
    x = sum(b.centre[0] for b in group) / len(group)
    z = sum(b.centre[1] for b in group) / len(group)
    if all(b.kind == "float" for b in group) and max(b.y1 for b in group) > 28.0:
        return "Himmel"
    if x >= 26.0:
        return "Ost"
    if z < -38.0:
        return "Nord"
    if x < -26.0:
        return "West"
    return "Sued" if z >= 26.0 else "Mitte"
