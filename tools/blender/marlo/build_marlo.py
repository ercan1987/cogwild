"""Marlo, der Otter – Spielmodell ohne Skelett. Aufruf: python3 tools/blender/marlo/build_marlo.py [--schnell]
Ergebnis: assets/models/marlo/marlo.glb (Fell, Haut, Augen, Zeug) + Texturen marlo_fell.png, marlo_fellkarte.png, marlo_auge.png."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np

import body
import cloth
import details
import kit
import pack
import paint

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OUT = os.path.join(ROOT, "assets/models/marlo")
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
    s.render.bake.margin = 12
    s.render.bake.normal_space = "OBJECT"
    kit.active(o)
    bpy.ops.object.bake(type=kind)
    a = np.empty(SIZE * SIZE * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(SIZE, SIZE, 4)[..., :3]


def srgb(c):
    return np.where(c > 0.0031308, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - 0.055, 12.92 * c)


def fur_textures(fell, gear):
    kit.active(fell)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = fell.data.uv_layers.active.data
    ua = sum(abs(sum(uv[a].uv.x * uv[b].uv.y - uv[b].uv.x * uv[a].uv.y for a, b in zip(q.loop_indices, list(q.loop_indices)[1:] + [q.loop_indices[0]]))) / 2 for q in fell.data.polygons)
    print("UV je Einheit:", round((ua / sum(q.area for q in fell.data.polygons)) ** 0.5, 4))
    pos, nor = bake(fell, "POSITION"), bake(fell, "NORMAL") * 2 - 1
    ao = bake(fell, "AO", 48)[..., 0]
    hit = np.abs(pos).sum(2) > 1e-6
    col, fur = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE, 3))
    c, ln, st = paint.body_maps(pos[hit].astype(float), nor[hit].astype(float), gear)
    col[hit], fur[hit] = srgb(c), np.stack([ln, ao[hit], st], 1)
    image("marlo_fell", col, path=f"{OUT}/marlo_fell.png")
    image("marlo_fellkarte", fur, path=f"{OUT}/marlo_fellkarte.png", linear=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fell = sculpt("Marlo_Fell", body.fur_body(), 13000)
    skin = details.Skin(fell)
    dark = lambda p, n: kit.speckle(p, "#5B2F1E", 0.05) * (0.80 + 0.35 * np.clip(n[:, 2:3], 0, 1))
    haut = []
    for name, data, faces, fn, gloss, mir in (("Pfote", body.paws(), 1500, dark, 0.25, True), ("Fuss", body.foot(), 1200, dark, 0.25, True),
                                              ("Ohr", body.ear(), 600, ear_color, 0.12, True), ("Nase", body.nose(), 700, lambda p, n: kit.flat(p, "#47241C"), 0.72, False),
                                              ("Zunge", body.tongue(), 400, lambda p, n: kit.flat(p, "#D8655F"), 0.7, False)):
        o = kit.color(sculpt(name, data, faces), fn, gloss)
        haut += [o, kit.mirrored(o)] if mir else [o]
    worn = cloth.hat() + details.harness(skin)
    zeug = worn + pack.backpack()
    press = np.vstack([kit.coords(o)[0] for o in worn] + [kit.coords(o)[0] for o in zeug if o.name.startswith("Korb_Kern")])
    haut += details.mouth() + details.hairs(skin) + details.lid(-1) + details.lid(1)
    fur_textures(fell, press)
    image("marlo_auge", details.eye_image(), path=f"{OUT}/marlo_auge.png")
    groups = [(fell, "marlo_fell"), (join("Marlo_Haut", haut), "marlo_zeug"), (join("Marlo_Augen", [details.eyeball(-1), details.eyeball(1)]), "marlo_auge"),
              (join("Marlo_Zeug", zeug), "marlo_zeug")]
    for o, m in groups:
        kit.paint(o, kit.material(m, "#ffffff"))
        o.data.calc_loop_triangles()
        print(o.name, "Dreiecke:", len(o.data.loop_triangles))
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/marlo.glb", export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_materials="EXPORT", export_animations=False)
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/ot/marlo.blend")


def ear_color(p, n):
    inner = np.clip(1 - np.linalg.norm((np.abs(p) - np.array((0.500, 0.045, 1.985))) / np.array((0.052, 0.050, 0.062)), axis=1), 0, 1)
    return kit.mix("#9A4C24", "#4E2416", np.clip(inner * 5, 0, 1))


main()
