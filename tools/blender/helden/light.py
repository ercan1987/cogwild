"""Ausgedünnte Fassung des Duos für Browser und Handy (helden_leicht.glb): dieselben Knochen, Gewichte, Formschlüssel und Animationen,
aber nur ein Bruchteil der Dreiecke. Ausgedünnt wird im Bearbeitungsmodus, weil dabei Formschlüssel, Gewichte, UV und Farben mitgehen
(der Modifikator „Dezimieren“ lässt sich auf Netze mit Formschlüsseln nicht anwenden)."""
import bpy

# Anteil der Dreiecke, der bleibt. Feines (Schnurrhaare, Brillenringe, Augen, Zähne) wird geschont, Flächiges (Fell, Korb, Hut) stark gekürzt.
RATIO = {"Marlo_Fell": 0.26, "Marlo_Zeug": 0.20, "Marlo_Hut": 0.15, "Marlo_Haut": 0.6, "Marlo_Augen": 0.5, "Marlo_Lider": 1.0,
         "Odette_Fell": 0.22, "Odette_Federn": 0.30, "Odette_Fliegt": 0.20, "Odette_Fliegt_Arm": 0.4, "Odette_Haut": 0.6, "Odette_Augen": 0.5, "Odette_Lider": 1.0, "Odette_Zeug": 0.20}


# Odettes Unterleib, Schwanz und Beine sieht man nur im Flug und dann aus einigem Abstand: dort bleibt noch weniger.
HIDDEN = {"Odette_Federn": 0.10, "Odette_Fell": 0.12, "Odette_Haut": 0.15}
HIDDEN_GROUPS = ("od_low", "od_leg_r", "od_leg_l")


def select_hidden(o):
    bpy.ops.mesh.select_all(action="DESELECT")
    for g in HIDDEN_GROUPS:
        if g in o.vertex_groups:
            o.vertex_groups.active_index = o.vertex_groups[g].index
            bpy.ops.object.vertex_group_select()


def triangles(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def thin(o):
    """Ein Netz ausdünnen; gibt (Dreiecke vorher, nachher) zurück."""
    before, ratio = triangles(o), RATIO.get(o.name, 1.0)
    if ratio < 1.0:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT")
        if o.name in HIDDEN:
            select_hidden(o)
            bpy.ops.mesh.decimate(ratio=HIDDEN[o.name])
            select_hidden(o)
            bpy.ops.mesh.select_all(action="INVERT")
        else:
            bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.decimate(ratio=ratio)
        bpy.ops.object.mode_set(mode="OBJECT")
    return before, triangles(o)


def thin_all():
    total = [0, 0]
    for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
        a, b = thin(o)
        total[0], total[1] = total[0] + a, total[1] + b
        print(f"leicht: {o.name} {a} -> {b} Dreiecke, Formschlüssel {len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0}")
    print(f"leicht: gesamt {total[0]} -> {total[1]} Dreiecke")
