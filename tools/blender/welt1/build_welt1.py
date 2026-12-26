"""Gelände von Welt 1 (Klapperklippen) im Stil der Grafikprobe bauen.
Aufruf: python3 tools/blender/welt1/build_welt1.py [gelaende] [leicht] [kollision] [streuung] – ohne Angabe alles.
Ergebnis in assets/models/welt1/: gelaende.glb (Fels und Grasdecken je Gegend, Wiese in Kacheln, Sand, Wegplatten, Meer, See, Stege)
mit der ausgedünnten Fassung gelaende_leicht.glb für Browser und Handy, kollision.glb (Lauffläche) und streuung.glb /
streuung_leicht.glb (Standorte des Bewuchses; die Pflanzen selbst kommen aus assets/models/grafikprobe/pflanzen*.glb).
Vor „streuung“ die Szene erzeugen (tools/levelgen/klapperklippen/gen_w1.py): Große Pflanzen halten Abstand zu allem im Level."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "../umwelt")]
import bpy  # zuerst: bmesh und mathutils kommen mit bpy
import numpy as np

import w1_boden as boden
import w1_fels as fels
import w1_plan as plan
import w1_streuung as streuung
from felder import step, wobble, wobble3

S = plan.S
OUT = os.path.abspath(os.path.join(HERE, "../../../assets/models/welt1"))
SUN = np.array([0.4132, -0.4924, 0.766])                  # Richtung zur Sonne wie der Knoten „Sonne“ der Szene (in Blender-Achsen)


def make(name, v, f, smooth=0, ratio=1.0):
    """Netz anlegen, Treppchen der Skulptur glätten, ausdünnen, weich schattieren."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist())
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    if smooth:
        m = o.modifiers.new("glatt", "SMOOTH")
        m.factor, m.iterations = 0.5, smooth
        bpy.ops.object.modifier_apply(modifier=m.name)
    if ratio < 1.0:
        m = o.modifiers.new("duenn", "DECIMATE")
        m.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=m.name)
        me.validate()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.calc_loop_triangles()
    print(f"{name}: {len(me.loop_triangles)} Dreiecke", flush=True)
    return o


def points(o):
    p = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", p)
    n = np.empty_like(p)
    o.data.vertices.foreach_get("normal", n)
    return p.reshape(-1, 3), n.reshape(-1, 3)


def colour(o, rgb):
    c = np.ones((len(o.data.vertices), 4))
    c[:, :3] = np.clip(rgb, 0, 1)
    at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", c.ravel())
    return o


def shadowed(casters, p, n):
    """Liegt ein Punkt im Schlagschatten (1) oder in der Sonne (0)? Für die sparsame Fassung, die im Spiel keine Schatten rechnet."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    deps = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(o, deps) for o in casters]
    sun, out = Vector(SUN), np.zeros(len(p))
    for i in np.flatnonzero(n @ SUN > 0.05):
        start = Vector(p[i] + n[i] * 0.15 + SUN * 0.2)
        out[i] = float(any(t.ray_cast(start, sun, 160.0)[0] is not None for t in trees))
    return out


def join(parts):
    """Mehrere (Punkte, Dreiecke) zu einem Netz."""
    vs, fs, n = [], [], 0
    for v, f in parts:
        vs.append(v)
        fs.append(f + n)
        n += len(v)
    return np.vstack(vs), np.vstack(fs)


def water_level(p):
    """Höhe des Wassers über einem Punkt: Meer 0, im Seebecken die Höhe des Sees."""
    return np.where(np.hypot(p[:, 0] - S.LAKE[0], -p[:, 1] - S.LAKE[1]) < S.LAKE[2] + 4.0, S.LAKE_SURFACE, 0.0)


def terrain(light=False):
    rocks, caps, bodies = {}, {}, plan.bodies()
    for group in plan.groups():
        rock, grass = fels.sculpt(group)
        where = plan.region(group)
        if rock is not None:
            rocks.setdefault(where, []).append(rock)
        if grass is not None:
            caps.setdefault(where, []).append(grass)
    objs, rock_objs, grass_objs = [], [], []
    for where, parts in rocks.items():
        rock_objs.append(make("Fels_" + where, *join(parts), smooth=4, ratio=0.016 if light else 0.40))
    rock_objs.append(make("Fels_Brocken", *boden.boulders(light)))
    for where, parts in caps.items():
        grass_objs.append(make("Gras_" + where, *join(parts), smooth=5, ratio=0.011 if light else 0.30))
    lawn = boden.meadow()
    if light:                                                   # sparsame Fassung: die ganze Wiese als ein Netz (ein Zeichenaufruf)
        grass_objs.append(make("Wiese", *join([(v, f) for _n, v, f in lawn]), smooth=5, ratio=0.008))
    else:
        grass_objs += [make(name, v, f, smooth=5, ratio=0.07) for name, v, f in lawn]
    sand = make("Sand", *boden.ground(2.0 if light else 0.5), ratio=0.5 if light else 0.4)
    wv, wf, depth, shore = boden.sea(4.0 if light else 1.0)
    sea = colour(make("Wasser", wv, wf), np.column_stack([depth, shore, np.zeros(len(depth))]))          # R = Tiefe, G = Ufernähe
    lv, lf, depth, shore = boden.lake(2.0 if light else 0.7)
    pond = colour(make("See", lv, lf), np.column_stack([depth, shore, np.zeros(len(depth))]))
    cast = (lambda o: shadowed(rock_objs + grass_objs, *points(o))) if light else (lambda o: 0.0)
    # Fels: R = Helligkeit (Sockel und Stellen unter der Grasdecke dunkler), G = Moos, B = Nässe an der Wasserlinie
    for o in rock_objs:
        p, n = points(o)
        under = fels.under_grass(p, bodies)
        cave = 0.5 + 0.5 * wobble3(p[:, 0], p[:, 1], p[:, 2], 0.5, 2.0)
        shade = np.clip(0.80 + 0.22 * n[:, 2] + 0.22 * (0.5 - cave) - 0.30 * under ** 2, 0, 1)
        ledge = np.clip(n[:, 2] - 0.74, 0, 1) * (wobble3(p[:, 0], p[:, 1], p[:, 2], 0.9, 5.0) > 0.12)
        moss = np.clip(step(0.82, 1.0, under) * 0.85 + (0.0 if light else 0.6) * ledge, 0, 1)
        colour(o, np.column_stack([shade * (1 - 0.40 * cast(o)), moss, step(0.55, -0.15, p[:, 2] - water_level(p))]))
    # Gras: R = Helligkeit (Unterseite und Lappen dunkler), G = Erde (festgetretener Weg), B = Farbwechsel in großen Flecken
    r = plan.raster()
    for o in grass_objs:
        p, n = points(o)
        path = plan.sample(r.path, p[:, 0], -p[:, 1]) if o.name.startswith("Wiese") else np.full(len(p), 9.0)
        colour(o, np.column_stack([np.clip(0.55 + 0.45 * n[:, 2], 0, 1) * (1 - 0.42 * cast(o)), step(1.7, 1.1, path) * (n[:, 2] > 0.5), 0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.18, 31.0)]))
    # Sand: R = Nässe (am Wasser und darunter), G = Farbwechsel, B = Tiefe unter Wasser
    p, n = points(sand)
    level = p[:, 2] - water_level(p)
    colour(sand, np.column_stack([step(0.32, -0.05, level), (0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.25, 13.0)) * (1 - 0.9 * cast(sand)), np.clip(-level / 2.6, 0, 1)]))
    slab = make("Platten", *boden.slabs(light))                 # Platten: R = Helligkeit (Oberseite hell), G = wenig Moos
    p, n = points(slab)
    colour(slab, np.column_stack([np.clip(0.5 + 0.5 * n[:, 2], 0, 1) * (1 - 0.40 * cast(slab)), 0.10 + 0.10 * wobble(p[:, 0] * 0.6, p[:, 1] * 0.6, 0.5, 3.0), np.zeros(len(p))]))
    return rock_objs + grass_objs + [sand, slab, sea, pond, bridges()]


def spots(light=False):
    """Standorte des Bewuchses als winzige Dreiecke je Pflanze: Mitte = Ort, Farbe = (Größe / 3, Drehung / 2π, Farbton, 1).
    Das Spiel liest sie mit src/visual/scatter.gd; der Name vor dem Unterstrich ist die Pflanzenart."""
    objs, total = [], 0
    tri = np.array([[0.02, 0, 0], [-0.01, 0.0173, 0], [-0.01, -0.0173, 0]])
    for name, rows in streuung.scatter(light).items():
        v = (rows[:, None, :3] + tri[None]).reshape(-1, 3)
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist())
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        c = np.repeat(np.column_stack([rows[:, 4] / 3.0, (rows[:, 3] % (2 * np.pi)) / (2 * np.pi), rows[:, 5], np.ones(len(rows))]), 3, axis=0)
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.clip(c, 0, 1).ravel())
        total += len(rows)
        objs.append(o)
    kinds = {}
    for o in objs:
        kinds[o.name.split("_")[0]] = kinds.get(o.name.split("_")[0], 0) + len(o.data.polygons)
    print("Bewuchs:", total, "Pflanzen in", len(objs), "Netzen –", kinds, flush=True)
    return objs


def bridges():
    """Hängebrücken und die Sandrutsche: vorerst im alten Stil aus dem bisherigen Baukasten (eigenes Netz „Stege“)."""
    from blendkit import Builder
    from island_mesh import Mesher
    b = Builder()
    m = Mesher(b, True)
    for ramp in S.ramp_list():
        if ramp[7] != "path":
            m.ramp(ramp)
    return b.to_object("Stege")


def collision():
    """Lauffläche: Grundgelände im 1-m-Raster, Felsmassive, Simse, schwebende Felsen und Rampen genau wie in Klapperklippen 2.0."""
    from blendkit import Builder
    from island_mesh import Mesher
    b = Builder()
    m = Mesher(b, False)
    for piece in S.pieces():
        m.mesa(piece)
    for ramp in S.ramp_list():
        m.ramp(ramp)
    return [b.to_object("Fels-colonly"), make("Grund-colonly", *boden.walk()), make("Brocken-colonly", *boden.boulders(True))]


def export(name, objs):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_materials="NONE", export_animations=False)
    print("geschrieben:", name, flush=True)


def main():
    parts = [a for a in sys.argv[1:] if a in ("gelaende", "leicht", "kollision", "streuung")] or ["gelaende", "leicht", "kollision", "streuung"]
    if "gelaende" in parts:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("gelaende", terrain())
    if "leicht" in parts:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("gelaende_leicht", terrain(light=True))
    if "streuung" in parts:
        for light, tail in ((False, ""), (True, "_leicht")):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            export("streuung" + tail, spots(light))
    if "kollision" in parts:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("kollision", collision())


main()
