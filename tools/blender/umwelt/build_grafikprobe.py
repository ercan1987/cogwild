"""Grafikprobe (Klapperklippen, Vorlage A) bauen. Aufruf: python3 tools/blender/umwelt/build_grafikprobe.py [gelaende] [pflanzen] [dinge]
Ohne Angabe wird alles gebaut. Ergebnis in assets/models/grafikprobe/: gelaende.glb (Fels, Gras, Sand, Platten, Wasser, Lauffläche),
pflanzen.glb, streuung.glb (Orte des Bewuchses) – je mit einer ausgedünnten Fassung *_leicht.glb für Browser und Handy – und dinge.glb."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../marlo")]
import bpy  # zuerst: bmesh und mathutils kommen mit bpy
import numpy as np

import dinge
import gelaende
import orte
import pflanzen
import probe_plan as plan
import streuung
import szenen
from felder import step, wobble, wobble3

OUT = os.path.abspath(os.path.join(HERE, "../../../assets/models/grafikprobe"))


def make(name, v, f, smooth=0, ratio=1.0):
    """Netz anlegen, Treppchen der Skulptur glätten, ausdünnen, weich schattieren."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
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
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.calc_loop_triangles()
    print(f"{name}: {len(me.loop_triangles)} Dreiecke")
    return o


def points(o):
    p = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", p)
    n = np.empty_like(p)
    o.data.vertices.foreach_get("normal", n)
    return p.reshape(-1, 3), n.reshape(-1, 3)


def colour(o, rgb):
    """Masken als Punktfarbe (linear, 0..1) ablegen: Was die Kanäle bedeuten, steht beim jeweiligen Netz."""
    c = np.ones((len(o.data.vertices), 4))
    c[:, :3] = np.clip(rgb, 0, 1)
    at = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", c.ravel())
    return o


def covered(p):
    """Wie dicht ein Punkt unter einer Grasdecke liegt (1 = direkt darunter, 0 = ab 1,6 m tiefer): dort ist der Fels schattig und bemoost.
    Nur Punkte unterhalb der Decke zählen: Fels, der aus einer Grasfläche aufragt (Kuppen, Felstor, Felszähne, Brocken), liegt über
    deren Decke und bekommt höchstens am Fuß einen Moosrand – sonst läge über der ganzen Wand ein grüner Schleier."""
    x, y, z = p.T
    best = np.zeros(len(p))
    for foot, top, _seed, _flare in plan.bodies(x, y):
        below = top - z
        best = np.maximum(best, np.where((foot < 0.6) & (below > -0.25), 1 - np.clip(below / 1.6, 0, 1), 0))
    return best


SUN = np.array([0.4132, -0.4924, 0.766])                  # Richtung zur Sonne wie der Knoten „Sonne“ der Szene (hier in Blender-Achsen)


def shadowed(casters, p, n):
    """Liegt ein Punkt im Schlagschatten des Geländes (1) oder in der Sonne (0)? Für die vereinfachte Fassung, die im Spiel keine
    Schatten rechnet: Der Schatten wird in die Punktfarbe gemalt. Flächen, die von der Sonne wegzeigen, bleiben unberührt."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    deps = bpy.context.evaluated_depsgraph_get()
    trees = [BVHTree.FromObject(o, deps) for o in casters]
    sun, out = Vector(SUN), np.zeros(len(p))
    for i in np.flatnonzero(n @ SUN > 0.05):
        start = Vector(p[i] + n[i] * 0.12 + SUN * 0.15)
        out[i] = float(any(t.ray_cast(start, sun, 90.0)[0] is not None for t in trees))
    return out


def shade_casters():
    """Was außer dem Gelände Schatten wirft, als einfache Netze: Requisiten, Orte, Baumkrone, schwebende Inseln und Palmen. Nur für
    die gemalten Schatten der sparsamen Fassung (wird nicht exportiert)."""
    dinge.LIGHT, dinge.HARD = True, dinge.Build()
    objs = [raw("Schatten_Dinge", dinge.static())] + [raw("Schatten_" + name, data) for name, data in orte.build()[0].items()]
    dinge.LIGHT, dinge.HARD = False, None
    kit = pflanzen.kit(True)
    palm_rows, kinds = streuung.palm_rows()
    for i, ((x, y, z, yaw, size, _hue), kind) in enumerate(zip(palm_rows, kinds)):
        v, f, c = kit["PalmeB" if kind else "Palme"]
        cs, sn = np.cos(yaw), np.sin(yaw)
        v = np.asarray(v) * size
        objs.append(raw(f"Schatten_Palme{i}", (np.column_stack([x + v[:, 0] * cs - v[:, 1] * sn, y + v[:, 0] * sn + v[:, 1] * cs, z + v[:, 2]]), f, c)))
    return objs


def terrain(light=False):
    g = gelaende.Grid()
    rock_field, grass_field = gelaende.fields(g)
    rock = make("Fels", *g.mesh(rock_field), smooth=4, ratio=0.034 if light else 0.42)
    grass = make("Gras", *g.mesh(grass_field), smooth=5, ratio=0.021 if light else 0.26)
    del rock_field, grass_field
    lumps = make("Brocken", *gelaende.boulders(light))
    sand = make("Sand", *gelaende.sand(1.0 if light else 0.25))
    sv, sf, _mids = gelaende.slabs(light)
    slab = make("Platten", sv, sf)
    floor = make("Boden-colonly", *gelaende.walk())
    wv, wf, depth, shore = gelaende.water(1.9 if light else 0.4)
    sea = make("Wasser", wv, wf)
    colour(sea, np.column_stack([depth / -plan.SEA_FLOOR, 1 - np.clip(shore / 2.4, 0, 1), np.zeros(len(depth))]))   # R = Tiefe, G = Ufernähe
    extra = shade_casters() if light else []
    cast = (lambda o: shadowed([rock, grass, lumps] + extra, *points(o))) if light else (lambda o: 0.0)      # nur die vereinfachte Fassung braucht gemalte Schatten
    # Fels: R = Helligkeit (Sockel und Stellen unter der Grasdecke dunkler), G = Moos, B = Nässe an der Wasserlinie
    for o in (rock, lumps):
        p, n = points(o)
        under = covered(p)
        cave = 0.5 + 0.5 * wobble3(p[:, 0], p[:, 1], p[:, 2], 0.5, 2.0)                 # zurückspringende Stellen dunkler
        shade = np.clip(0.80 + 0.22 * n[:, 2] + 0.22 * (0.5 - cave) - 0.30 * under ** 2, 0, 1)
        ledge = np.clip(n[:, 2] - 0.74, 0, 1) * (wobble3(p[:, 0], p[:, 1], p[:, 2], 0.9, 5.0) > 0.12)       # Moos nur fleckweise auf Simsen und direkt unter der Grasdecke
        moss = np.clip(step(0.82, 1.0, under) * 0.85 + (0.0 if light else 0.6) * ledge, 0, 1)      # im groben Netz würden Moosflecken zu Flächen verlaufen
        colour(o, np.column_stack([shade * (1 - 0.40 * cast(o)), moss, step(0.55, -0.15, p[:, 2])]))
    # Gras: R = Helligkeit (Unterseite und Lappen dunkler), G = Erde (unter dem Weg), B = Farbwechsel in großen Flecken
    p, n = points(grass)
    colour(grass, np.column_stack([np.clip(0.55 + 0.45 * n[:, 2], 0, 1) * (1 - 0.42 * cast(grass)), step(1.7, 1.1, plan.path_distance(p[:, 0], p[:, 1])) * (n[:, 2] > 0.5),
                                   0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.18, 31.0)]))
    # Sand: R = Nässe (am Wasser und darunter), G = Farbwechsel, B = Tiefe unter Wasser
    p, n = points(sand)
    colour(sand, np.column_stack([step(0.32, -0.05, p[:, 2]), (0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.25, 13.0)) * (1 - 0.9 * cast(sand)), np.clip(-p[:, 2] / 2.6, 0, 1)]))
    # Platten: R = Helligkeit (Oberseite hell), G = Farbwechsel je Platte
    p, n = points(slab)
    colour(slab, np.column_stack([np.clip(0.5 + 0.5 * n[:, 2], 0, 1) * (1 - 0.40 * cast(slab)), 0.10 + 0.10 * wobble(p[:, 0] * 0.6, p[:, 1] * 0.6, 0.5, 3.0), np.zeros(len(p))]))      # G = wenig Moos: die Platten bleiben hell
    return [rock, lumps, grass, sand, slab, floor, sea]


def plants(light=False):
    """Jede Pflanzenart als eigenes Netz; die Farbe ist gemalt, im vierten Kanal steht die Windstärke."""
    objs = []
    for name, (v, f, c) in pflanzen.kit(light).items():
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(), [], f)
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.clip(c, 0, 1).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        objs.append(o)
    return objs


def spots(light=False):
    """Standorte des Bewuchses als winzige Dreiecke je Pflanze: Mitte = Ort, Farbe = (Größe / 3, Drehung / 2π, Farbton, 1).
    Das Spiel liest sie mit src/visual/scatter.gd und setzt dort die Pflanzen hin."""
    objs = []
    tri = np.array([[0.02, 0, 0], [-0.01, 0.0173, 0], [-0.01, -0.0173, 0]])
    for name, rows in streuung.scatter(light).items():
        if not len(rows):
            continue
        v = (rows[:, None, :3] + tri[None]).reshape(-1, 3)
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist())
        o = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(o)
        c = np.repeat(np.column_stack([rows[:, 4] / 3.0, (rows[:, 3] % (2 * np.pi)) / (2 * np.pi), rows[:, 5], np.ones(len(rows))]), 3, axis=0)
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.clip(c, 0, 1).ravel())
        print(f"{name}: {len(rows)} Stück")
        objs.append(o)
    return objs


def raw(name, data, at=(0, 0, 0), turn=(0, 0, 0)):
    """Fertiges Netz (Punkte, Flächen, Farben RGBA) als Objekt mit eigener Lage."""
    v, f, c = data
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], [tuple(int(i) for i in q) for q in f])
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = at, turn
    at_ = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    at_.data.foreach_set("color", np.asarray(c, np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def props(light=False):
    """Requisiten: ein Netz für alles Feste, eigene Knoten für alles, was sich dreht oder ein eigenes Material hat.
    light = sparsame Fassung (weniger Seiten und Segmente, weniger Gold-Zahnräder)."""
    dinge.LIGHT, dinge.HARD = light, dinge.Build()
    objs = [raw("Dinge", dinge.static()), raw("Wasserfall", dinge.waterfall()), raw("Teich", dinge.pond()), raw("Inseln", dinge.islands())]
    objs += [raw(*cog) for cog in dinge.tower_cogs() + dinge.path_cogs()]
    places, sails = orte.build()
    objs += [raw(name, data) for name, data in places.items()] + [raw(*sails), raw("Stoss-colonly", orte.collision())] + [raw(*cog) for cog in orte.extra_cogs()]
    objs.append(raw(*szenen.wheel()))
    spots_ = streuung.scatter(light)                                     # Schmetterlinge fliegen über Blumen: jede siebte Staude bekommt einen
    at = np.vstack([spots_[k][:, :3] for k in ("BlumeGelb", "BlumeRosa", "BlumeWeiss") if len(spots_[k])])[::7][:30]
    tri = np.array([[0.02, 0, 0], [-0.01, 0.0173, 0], [-0.01, -0.0173, 0]])
    objs.append(raw("Falter", ((at[:, None, :] + tri[None]).reshape(-1, 3), np.arange(len(at) * 3).reshape(-1, 3).tolist(), np.ones((len(at) * 3, 4)))))
    objs.append(raw("Hart-colonly", dinge.HARD.data()))                 # alles, was beim Bauen als fest markiert wurde
    for o in objs:
        o.data.calc_loop_triangles()
    print("Dinge:", sum(len(o.data.loop_triangles) for o in objs if "colonly" not in o.name), "Dreiecke in", len(objs), "Netzen")
    dinge.LIGHT, dinge.HARD = False, None
    return objs


def export(name, objs):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_materials="NONE", export_animations=False)
    print("geschrieben:", name)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def main():
    parts = [a for a in sys.argv[1:] if a in ("gelaende", "pflanzen", "dinge")] or ["gelaende", "pflanzen", "dinge"]
    if "gelaende" in parts:
        fresh()
        export("gelaende", terrain())
        fresh()
        export("gelaende_leicht", terrain(light=True))
    if "pflanzen" in parts:
        for light, tail in ((False, ""), (True, "_leicht")):
            fresh()
            export("pflanzen" + tail, plants(light))
            fresh()
            export("streuung" + tail, spots(light))
    if "dinge" in parts:
        fresh()
        export("dinge", props())
        fresh()
        export("dinge_leicht", props(light=True))


main()
