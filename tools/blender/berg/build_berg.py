"""Gelände des Bergs (Klapperklippen 3.0, K1) bauen. Aufruf: python3 tools/blender/berg/build_berg.py [gelaende] [bauten] [Gürtel …]
Mit Gürtel-Nummern entstehen nur deren Gelände-Dateien zum Ansehen (Fernform, Lauffläche und Bewuchs schreibt nur der ganze Lauf).
Ergebnis in assets/models/berg/: je Gürtel gelaende_<i>.glb (PC) und gelaende_<i>_leicht.glb (Browser, Handy) mit den Netzen
Fels_<i>_<q> und Gras_<i>_<q> je Sektor (Gürtel 0 dazu Sand und Wasser); fern.glb (grobe Fernform je Sektor, Farbe gemalt);
kollision.glb (Lauffläche); bauten.glb / bauten_leicht.glb; streuung.glb / streuung_leicht.glb (Standorte des Bewuchses)."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, ".."), os.path.join(HERE, "../umwelt")]
import bpy  # zuerst: bmesh und mathutils kommen mit bpy
import numpy as np
from scipy.spatial import cKDTree

import berg_boden as boden
import berg_grotte as grotte
import berg_fels as fels
import berg_form as F
import berg_weg as W
from felder import step, wobble, wobble3

OUT = os.path.abspath(os.path.join(HERE, "../../../assets/models/berg"))
SUN = np.array([0.4132, -0.4924, 0.766])                  # Richtung zur Sonne wie der Knoten „Sonne“ der Szene (in Blender-Achsen)
T0 = time.time()


def sag(*a):
    print(f"[{time.time() - T0:5.0f} s]", *a, flush=True)


def netz(name, v, f, farbe=None):
    """Netz anlegen; farbe = Punktfarbe (n, 3 oder 4), die Ausdünnen und Glätten übersteht."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist())
    o = bpy.data.objects.new(name, me)
    o["als"] = name
    bpy.context.collection.objects.link(o)
    if farbe is not None:
        faerbe(o, farbe)
    return o


def roh(name, data, at=(0, 0, 0), dreh=(0, 0, 0)):
    """Fertiges Netz (Punkte, Flächen mit drei oder vier Ecken, Farben RGBA – auch heller als 1) als Objekt mit eigener Lage."""
    v, f, c = data
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(v).tolist(), [], [tuple(int(i) for i in q) for q in f])
    o = bpy.data.objects.new(name, me)
    o["als"] = name
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = at, dreh
    me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(c, np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def faerbe(o, rgb):
    me = o.data
    at = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    c = np.ones((len(me.vertices), 4))
    c[:, :np.shape(rgb)[1]] = np.clip(rgb, 0, 1)
    at.data.foreach_set("color", c.ravel())
    return o


def farbe(o):
    c = np.empty(len(o.data.vertices) * 4)
    o.data.color_attributes["Col"].data.foreach_get("color", c)
    return c.reshape(-1, 4)


def punkte(o):
    p = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", p)
    n = np.empty_like(p)
    o.data.vertices.foreach_get("normal", n)
    return p.reshape(-1, 3), n.reshape(-1, 3)


def forme(o, glatt=0, anteil=1.0):
    """Treppchen der Skulptur glätten, ausdünnen, weich schattieren."""
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    if glatt:
        m = o.modifiers.new("glatt", "SMOOTH")
        m.factor, m.iterations = 0.5, glatt
        bpy.ops.object.modifier_apply(modifier=m.name)
    if anteil < 1.0:
        m = o.modifiers.new("duenn", "DECIMATE")
        m.ratio = anteil
        bpy.ops.object.modifier_apply(modifier=m.name)
        o.data.validate()
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


def kopie(o, name):
    c = o.copy()
    c.data = o.data.copy()
    c["als"] = name
    bpy.context.collection.objects.link(c)
    return c


def abtrennen(o, name, innen):
    """Flächen, deren Ecken alle innen(Punkte) erfüllen, als eigenes Objekt abtrennen. Beide Teile behalten an der Naht dieselben
    Punkte und dieselbe Schattierung – es entsteht weder Spalt noch Kante. Gibt das neue Objekt zurück oder None, wenn nichts
    abzutrennen ist."""
    import bmesh
    drin = innen(punkte(o)[0])
    wahl = np.array([all(drin[v] for v in poly.vertices) for poly in o.data.polygons])
    if not wahl.any():
        return None
    normal = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("normal", normal)
    normal = normal.reshape(-1, 3)
    teil = kopie(o, name)
    teil.name = name
    for obj, weg in ((o, wahl), (teil, ~wahl)):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        merk = bm.verts.layers.float_vector.new("normal_vorher")      # Schattierung von vor dem Trennen an jedem Punkt mitführen
        for v, n in zip(bm.verts, normal):
            v[merk] = n
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if weg[f.index]], context="FACES")
        alt = [tuple(v[merk]) for v in bm.verts]
        bm.verts.layers.float_vector.remove(merk)
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.normals_split_custom_set_from_vertices(alt)   # so bleibt an der Naht keine sichtbare Kante
    return teil


def dreiecke(objs):
    for o in objs:
        o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in objs)


def beschattet(baeume, p, n):
    """Liegt ein Punkt im Schlagschatten (1) oder in der Sonne (0)? Für die sparsame Fassung, die im Spiel keine Schatten rechnet."""
    from mathutils import Vector
    sun, out = Vector(SUN), np.zeros(len(p))
    for i in np.flatnonzero(n @ SUN > 0.05):
        start = Vector(p[i] + n[i] * 0.3 + SUN * 0.4)
        out[i] = float(any(t.ray_cast(start, sun, 420.0)[0] is not None for t in baeume))
    return out


def male_fels(o, schatten=None):
    """Fels: R = Helligkeit (Stellen unter der Grasdecke und Höhlungen dunkler), G = Moos, B = Nässe an der Wasserlinie."""
    p, n = punkte(o)
    unter = farbe(o)[:, 0]
    hohl = 0.5 + 0.5 * wobble3(p[:, 0], p[:, 1], p[:, 2], 0.33, 2.0)
    hell = np.clip(0.80 + 0.22 * n[:, 2] + 0.26 * (0.5 - hohl) - 0.30 * unter ** 2, 0, 1)
    sims = np.clip(n[:, 2] - 0.74, 0, 1) * (wobble3(p[:, 0], p[:, 1], p[:, 2], 0.5, 5.0) > 0.10)
    moos = np.clip(step(0.80, 1.0, unter) * 0.85 + 0.6 * sims, 0, 1)
    hoehle = grotte.dunkel(p)                                  # in der Gezeitengrotte: dunkel und feucht (ohne Schattenrechnung kräftiger)
    if schatten is not None:
        hell = hell * (1 - 0.40 * schatten(p, n) * (1 - hoehle))
    hell = hell * (1 - (0.52 if schatten is not None else 0.45) * hoehle)
    return faerbe(o, np.column_stack([hell, moos * (1 - hoehle), np.maximum(step(0.55, -0.15, p[:, 2]), 0.55 * hoehle)]))


def male_gras(o, weg, schatten=None):
    """Gras: R = Helligkeit (Unterseite und Lappen dunkler), G = Erde (der festgetretene Hauptweg), B = Farbwechsel in großen Flecken."""
    p, n = punkte(o)
    hell = np.clip(0.55 + 0.45 * n[:, 2], 0, 1)
    if schatten is not None:
        hell = hell * (1 - 0.42 * schatten(p, n))
    nah = weg.query(p)[0]
    return faerbe(o, np.column_stack([hell, step(2.1, 1.3, nah) * (n[:, 2] > 0.5), 0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.10, 31.0)]))


def export(name, objs):
    """Schreibt die Objekte unter ihrem Wunschnamen (o["als"]): Fassungen desselben Netzes tragen im Spiel denselben Namen."""
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for k, o in enumerate(bpy.data.objects):
        o.name = o.data.name = f"t{k:05d}"
    for o in objs:
        o.name = o.data.name = o["als"]
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_materials="NONE", export_animations=False)
    sag("geschrieben:", name, dreiecke(objs), "Dreiecke in", len(objs), "Netzen")


def gelaende(nur=None):
    """Alle Gruppen formen und in vier Fassungen ausgeben: PC, sparsam, Fernform, Lauffläche."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pc, leicht, fern, stoss = {}, {}, [], []
    for gruppe in fels.gruppen():
        name, i = gruppe[0], gruppe[1]
        if nur is not None and i not in nur:
            continue
        stueck = fels.skulptur(gruppe)
        for art, kurz in (("fels", "Fels"), ("gras", "Gras")):
            if stueck[art] is None:
                continue
            v, f, unter = stueck[art]
            voll = forme(netz(f"{kurz}_{name}", v, f, unter[:, None]), glatt=3, anteil=0.5)
            anteil = 0.14
            if kurz == "Fels":                                 # Höhlenwände sind glatt und bekommen weniger – außen bleibt die Dichte wie ohne Höhle
                drin = grotte.innen(punkte(voll)[0], 6.0)
                hohl = float(np.mean([all(drin[k] for k in poly.vertices) for poly in voll.data.polygons])) if drin.any() else 0.0
                anteil = 0.12 * (1 - hohl) + 0.05 * hohl
            sparsam = forme(kopie(voll, f"{kurz}_{name}"), anteil=anteil)
            pc.setdefault(i, []).append(voll)
            leicht.setdefault(i, []).append(sparsam)
            if kurz == "Fels":                                 # Wände der Gezeitengrotte: eigenes Netz, das nur gezeichnet wird, wenn die Kamera
                for liste, o in ((pc[i], voll), (leicht[i], sparsam)):      # in der Grotte oder dicht davor ist (InteriorCull); der Name passt
                    hoehle = abtrennen(o, f"FelsGrotte_innen_{name}", grotte.innen)      # absichtlich nicht ins Muster des Sektor-Umschalters
                    if hoehle is not None:
                        liste.append(hoehle)
        if stueck["stoss"] is not None:
            stoss.append(forme(netz(f"Stoss_{name}-colonly", *stueck["stoss"][:2]), anteil=0.09))
        grob = fels.fernform(gruppe)
        if grob is not None:
            fern.append(forme(netz(f"Fern_{name}", *grob), glatt=1, anteil=0.15))
        sag("Gruppe", name, {k: (0 if stueck[k] is None else len(stueck[k][1])) for k in stueck})
    weg = np.array([(p[0], -p[2], p[1]) for p in W.WEG])
    fein = np.vstack([weg[k] + (weg[k + 1] - weg[k]) * t for k in range(len(weg) - 1) for t in np.linspace(0, 1, 6)[:-1]])
    spur = cKDTree(fein + np.array([0, 0, 0.1]))
    # PC: Schatten rechnet das Spiel
    for objs in pc.values():
        for o in objs:
            male_fels(o) if o.name.startswith("Fels") else male_gras(o, spur)
    # sparsam: Schatten in die Punktfarbe malen (der Berg wirft sie auf sich selbst)
    from mathutils.bvhtree import BVHTree
    deps = bpy.context.evaluated_depsgraph_get()
    baeume = [BVHTree.FromObject(o, deps) for objs in leicht.values() for o in objs]
    schatten = lambda p, n: beschattet(baeume, p, n)
    for objs in leicht.values():
        for o in objs:
            male_fels(o, schatten) if o.name.startswith("Fels") else male_gras(o, spur, schatten)
    sag("gemalt")
    # Fernform je Gruppe: fertige Farbe wie die gemalten Materialien im Mittel, Schatten gemalt
    for o in fern:                                             # R = Helligkeit wie beim nahen Netz, G = Grasdecke, B = Farbwechsel
        p, n = punkte(o)
        gruen = fels.decke_bei(p) & (n[:, 2] > 0.35)
        hohl = 0.5 + 0.5 * wobble3(p[:, 0], p[:, 1], p[:, 2], 0.33, 2.0)
        hell = np.where(gruen, np.clip(0.55 + 0.45 * n[:, 2], 0, 1), np.clip(0.80 + 0.22 * n[:, 2] + 0.26 * (0.5 - hohl), 0, 1)) * (1 - 0.40 * schatten(p, n))
        faerbe(o, np.column_stack([hell, gruen.astype(float), 0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.10, 31.0)]))
    weit = fern
    extra_pc, extra_leicht = (grund(False), grund(True)) if nur is None or 0 in nur else ([], [])
    for i in sorted(pc):
        export(f"gelaende_{i}", pc[i] + (extra_pc if i == 0 else []))
        export(f"gelaende_{i}_leicht", leicht[i] + (extra_leicht if i == 0 else []))
    if nur is not None:                                        # nur einzelne Gürtel zum Ansehen: Fernform, Lauffläche und Bewuchs gelten für
        sag("Nur Gürtel", nur, "– fern, kollision und streuung bleiben unberührt; für einen gültigen Stand alles bauen")      # den ganzen Berg
        return
    export("fern", weit)
    v, f = boden.lauf()
    export("kollision", stoss + [netz("Grund-colonly", v, f)])
    import berg_streuung                                       # Bewuchs: auf den Grasdecken der PC-Fassung gewürfelt
    flaeche = berg_streuung.flaechen([o for objs in pc.values() for o in objs if o["als"].startswith("Gras")])
    for sparsam, endung in ((False, ""), (True, "_leicht")):
        export("streuung" + endung, berg_streuung.objekte(sparsam, roh, flaeche))


def grund(sparsam):
    """Strand und Meer. Sand: R = Nässe, G = Farbwechsel, B = Tiefe unter Wasser. Wasser: R = Tiefe, G = Ufernähe."""
    sand = netz("Sand", *boden.strand(5.5 if sparsam else 1.5))
    forme(sand)
    p, _n = punkte(sand)
    faerbe(sand, np.column_stack([step(0.32, -0.05, p[:, 2]), 0.5 + 0.5 * wobble(p[:, 0], p[:, 1], 0.25, 13.0), np.clip(-p[:, 2] / 2.6, 0, 1)]))
    v, f, tiefe, ufer = boden.meer(8.0 if sparsam else 2.5)
    return [sand, forme(netz("Wasser", v, f, np.column_stack([tiefe, ufer, np.zeros(len(tiefe))])))]


def main():
    teile = [a for a in sys.argv[1:] if a in ("gelaende", "bauten")] or ["gelaende", "bauten"]
    nur = [int(a) for a in sys.argv[1:] if a.isdigit()] or None
    if "gelaende" in teile:
        gelaende(nur)
    if "bauten" in teile:
        import berg_bauten
        for sparsam, endung in ((False, ""), (True, "_leicht")):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            objs = berg_bauten.objekte(sparsam, roh)
            export("bauten" + endung, objs)
            sag({o.name: dreiecke([o]) for o in objs})
        import berg_hafen                                      # der Schraubwichtel: eigenes kleines Modell für die Sammelszene
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("wichtel", [roh("Wichtel", berg_hafen.wichtel())])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("aufzug", [roh("Aufzug", berg_bauten.aufzug())])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("aufzug_leicht", [roh("Aufzug", berg_bauten.aufzug(True))])


if __name__ == "__main__":
    main()
