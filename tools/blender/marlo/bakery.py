"""Gemeinsame Bauschritte der Figuren: Skulptur zu Quads, zusammenfügen, Texturen backen, exportieren."""
import sys

import bpy
import numpy as np

import kit

SIZE = 1024 if "--schnell" in sys.argv else 2048


def sculpt(name, data, faces):
    o = kit.quads(kit.mesh(name, *data), faces)
    edges = {}
    for p in o.data.polygons:
        for k in p.edge_keys:
            edges[k] = edges.get(k, 0) + 1
    print(f"{name}: {len(o.data.polygons)} Flächen, davon Quads {sum(len(p.vertices) == 4 for p in o.data.polygons)}, offene Kanten {sum(v != 2 for v in edges.values())}")
    return o


def join(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = o.data.name = name
    return o


def image(name, data, float_buffer=False, path=None, linear=False):
    im = bpy.data.images.new(name, data.shape[1], data.shape[0], alpha=False, float_buffer=float_buffer)
    if float_buffer or linear:
        im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([data, np.ones(data.shape[:2])]).astype(np.float32).ravel())
    if path:
        im.filepath_raw, im.file_format = path, "PNG"
        im.save()
    return im


def bake(o, kind, samples=1):
    im = image("bake_" + kind, np.zeros((SIZE, SIZE, 3)), True)
    m = kit.material("backen", "#808080")
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = im
    nt.nodes.active = n
    kit.paint(o, m)
    s = bpy.context.scene
    s.render.engine, s.cycles.samples = "CYCLES", samples
    s.render.bake.margin = 4
    s.render.bake.normal_space = "OBJECT"
    kit.active(o)
    bpy.ops.object.bake(type=kind)
    a = np.empty(SIZE * SIZE * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(SIZE, SIZE, 4)[..., :3]


def srgb(c):
    return np.where(c > 0.0031308, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - 0.055, 12.92 * c)


def tag(o, labels):
    """Flächen eines Netzes nummerieren (Flächenmerkmal „teil“, bleibt beim Zusammenfügen erhalten): Gruppen für unwrap()."""
    a = o.data.attributes.get("teil") or o.data.attributes.new("teil", "INT", "FACE")
    a.data.foreach_set("value", np.broadcast_to(np.asarray(labels, np.int32), (len(o.data.polygons),)).copy())
    return o


def unwrap(fell, angle):
    """UV abwickeln. Trägt das Netz Nummern (tag), wird jede Gruppe für sich abgewickelt, damit Teile, die voreinander liegen
    (ein Arm vor der Brust, die Hand am Gurt), nicht auf dieselbe Stelle der Textur fallen."""
    kit.active(fell)
    me = fell.data
    labels = np.zeros(len(me.polygons), np.int32)
    if me.attributes.get("teil"):
        me.attributes["teil"].data.foreach_get("value", labels)
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    for k in np.unique(labels):
        for item, n in ((me.vertices, len(me.vertices)), (me.edges, len(me.edges))):
            item.foreach_set("select", np.zeros(n, bool))
        me.polygons.foreach_set("select", labels == k)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.smart_project(angle_limit=angle, island_margin=0.006)
        bpy.ops.object.mode_set(mode="OBJECT")
    if len(np.unique(labels)) > 1:
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(margin=0.006)
        bpy.ops.object.mode_set(mode="OBJECT")


def fur_textures(fell, gear, maps, path, angle=1.25):
    """UV abwickeln, Position/Normale/Verdeckung backen, daraus <path>_fell.png und <path>_fellkarte.png malen."""
    unwrap(fell, angle)
    uv = fell.data.uv_layers.active.data
    ua = sum(abs(sum(uv[a].uv.x * uv[b].uv.y - uv[b].uv.x * uv[a].uv.y for a, b in zip(q.loop_indices, list(q.loop_indices)[1:] + [q.loop_indices[0]]))) / 2 for q in fell.data.polygons)
    print("UV je Einheit:", round((ua / sum(q.area for q in fell.data.polygons)) ** 0.5, 4))
    pos, nor = bake(fell, "POSITION"), bake(fell, "NORMAL") * 2 - 1
    ao = bake(fell, "AO", 48)[..., 0]
    bad = []                                                      # Kontrolle: zeigt jede Fläche auf ihre eigene Stelle der Textur?
    for q in fell.data.polygons:
        c = np.mean([uv[i].uv[:] for i in q.loop_indices], 0)
        t = pos[min(SIZE - 1, int(c[1] * SIZE)), min(SIZE - 1, int(c[0] * SIZE))]
        if np.linalg.norm(t - np.array(q.center)) > 0.02:
            bad.append((np.round(q.center, 2).tolist(), round(q.area ** 0.5, 3), bool(np.abs(t).sum() < 1e-6)))
    print("Flächen mit falscher Texturstelle:", len(bad), "(Ort, Kantenlänge, Texel leer):", bad[:10])
    hit = np.abs(pos).sum(2) > 1e-6
    col, fur = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE, 3))
    c, ln, st = maps(pos[hit].astype(float), nor[hit].astype(float), gear)
    col[hit], fur[hit] = srgb(c), np.stack([ln, ao[hit], st], 1)
    image("fell", col, path=path + "_fell.png")
    image("fellkarte", fur, path=path + "_fellkarte.png", linear=True)


def export(path, groups, apply=True):
    """groups: (Objekt, Materialname oder None = Material behalten). apply=False, wenn Formschlüssel mit sollen: der Exporter lässt
    sie sonst weg (alle Modifikatoren sind hier ohnehin schon angewendet)."""
    for o, m in groups:
        if m:
            kit.paint(o, kit.material(m, "#ffffff"))
        o.data.calc_loop_triangles()
        print(o.name, "Dreiecke:", len(o.data.loop_triangles))
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=apply, export_try_sparse_sk=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_materials="EXPORT", export_animations=False)
