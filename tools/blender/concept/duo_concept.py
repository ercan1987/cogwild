"""Konzeptbild des neuen Heldenpaars (Otter + Libelle) in weicher Spielzeug-Optik.
Aufruf: python3 tools/blender/concept/duo_concept.py <ausgabe.png> [ansicht] [samples]
Ansichten: hero (beide, 3/4), front, side, back, otter_face, libelle
Nur Konzept: grobe Formen aus Metaballs, damit Proportionen, Farben und Ausdruck beurteilt werden können."""
import math
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/concept/hero.png"
VIEW = sys.argv[2] if len(sys.argv) > 2 else "hero"
MOOD = sys.argv[4] if len(sys.argv) > 4 else "froh"   # froh, staunend, entschlossen, traurig
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 48

# Farbwelt (sRGB-Hex -> linear im Shader)
FUR = "#B8743F"      # Karamell
FUR_DARK = "#8A5130"  # Rücken, Schwanzspitze, Pfoten
CREAM = "#F6DFB8"     # Gesicht, Bauch
NOSE = "#3B2724"
SCARF = "#2BB3A3"     # Türkis-Halstuch
BRASS = "#E0A848"
GLASS = "#9FE3F0"
BLUSH = "#F49A86"
IRIS = "#E59A2C"      # Bernstein
WING = "#C9F2FF"
DF_HEAD = "#3FC6B8"   # Libelle: Türkis -> Violett
DF_BODY = "#7B5BD6"
DF_EYE = "#29D3A6"


def lin(hex_color):
    h = hex_color.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


MATS = {}


def mat(name, color, rough=0.55, sheen=0.4, metal=0.0, emit=0.0, alpha=1.0, trans=0.0, coat=0.0):
    key = (name,)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Tint"].default_value = (1, 1, 1, 1)
    b.inputs["Coat Weight"].default_value = coat
    if emit > 0:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    if trans > 0:
        b.inputs["Transmission Weight"].default_value = trans
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    MATS[key] = m
    return m


def blob(family, parts, material, resolution=0.03, smooth=6):
    """Weiche Form aus Teilen: Ellipsoide (Halbachsen) bzw. Kugeln, vereint per Voxel-Remesh und geglättet,
    damit die Übergänge wie modelliert wirken. parts = [(art, pos, radius|halbachsen, rot_deg?)]"""
    objs = []
    for kind, pos, size, *rot in parts:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=pos)
        o = bpy.context.active_object
        o.scale = (size, size, size) if kind == "ball" else size
        if rot:
            o.rotation_euler = [math.radians(a) for a in rot[0]]
        objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = family
    rm = obj.modifiers.new("remesh", "REMESH")
    rm.mode, rm.voxel_size = "VOXEL", resolution
    sm = obj.modifiers.new("glatt", "LAPLACIANSMOOTH")
    sm.iterations, sm.lambda_factor = smooth, 0.6
    bpy.ops.object.modifier_apply(modifier="remesh")
    bpy.ops.object.modifier_apply(modifier="glatt")
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def sphere(pos, scale, material, rot=(0, 0, 0), seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=pos)
    o = bpy.context.active_object
    o.scale = scale
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def torus(pos, major, minor, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=pos, major_radius=major, minor_radius=minor, major_segments=48, minor_segments=16)
    o = bpy.context.active_object
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def curve(points, bevel, material):
    cu = bpy.data.curves.new("kurve", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 4
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("kurve", cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def group(objs, loc, rot_z=0.0):
    root = bpy.data.objects.new("gruppe", None)
    bpy.context.collection.objects.link(root)
    for o in objs:
        o.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z))
    return root


def eye(pos, size, iris_col, look=(0, -1, 0), tilt=0.0):
    """Großes Spielzeug-Auge: weißer Augapfel, große Iris, schwarze Pupille, zwei Lichtpunkte."""
    white = mat("augenweiss", "#FFFFFF", rough=0.15, sheen=0.0, coat=1.0)
    iris = mat("iris_" + iris_col, iris_col, rough=0.2, sheen=0.0, coat=1.0)
    pupil = mat("pupille", "#140C10", rough=0.1, sheen=0.0, coat=1.0)
    shine = mat("glanz", "#FFFFFF", emit=6.0)
    x, y, z = pos
    sx, sz = size
    objs = [sphere(pos, (sx, sx * 0.55, sz), white, rot=(0, tilt, 0))]
    d = Vector(look).normalized()
    front = Vector((x, y, z)) + Vector((0, -sx * 0.42, 0))
    objs.append(sphere(front + Vector((d.x * sx * 0.15, 0, -sz * 0.05)), (sx * 0.72, sx * 0.2, sz * 0.74), iris))
    objs.append(sphere(front + Vector((d.x * sx * 0.15, -sx * 0.08, -sz * 0.05)), (sx * 0.42, sx * 0.14, sz * 0.46), pupil))
    objs.append(sphere(front + Vector((sx * 0.22, -sx * 0.2, sz * 0.28)), (sx * 0.17, sx * 0.08, sz * 0.17), shine, seg=16))
    objs.append(sphere(front + Vector((-sx * 0.18, -sx * 0.19, -sz * 0.28)), (sx * 0.08, sx * 0.05, sz * 0.08), shine, seg=12))
    return objs


def otter():
    fur, fur_d, cream = mat("fell", FUR, rough=0.6, sheen=0.6), mat("fell_dunkel", FUR_DARK, rough=0.6, sheen=0.6), mat("creme", CREAM, rough=0.65, sheen=0.6)
    o = []
    # Körper (birnenförmig), Kopf (breit, flacher Scheitel), Arme, Beine, dicker Ruderschwanz
    o.append(blob("Fell", [
        ("ell", (0, 0, 0.78), (0.6, 0.52, 0.66)),
        ("ell", (0, 0.04, 1.22), (0.46, 0.42, 0.36)),
        ("ell", (0, 0, 1.78), (0.74, 0.62, 0.58)),           # Kopf
        ("ball", (-0.66, 0.02, 2.14), 0.15), ("ball", (0.66, 0.02, 2.14), 0.15),   # Ohren
        ("ell", (-0.62, -0.12, 1.02), (0.17, 0.17, 0.34), (0, -28, 0)), ("ell", (0.62, -0.12, 1.02), (0.17, 0.17, 0.34), (0, 28, 0)),  # Arme
        ("ball", (-0.74, -0.24, 0.72), 0.2), ("ball", (0.74, -0.24, 0.72), 0.2),     # Hände
        ("ell", (-0.3, -0.04, 0.2), (0.22, 0.24, 0.24)), ("ell", (0.3, -0.04, 0.2), (0.22, 0.24, 0.24)),  # Beine
    ], fur))
    o.append(blob("Fuss", [("ell", (-0.33, -0.2, 0.06), (0.24, 0.34, 0.1)), ("ell", (0.33, -0.2, 0.06), (0.24, 0.34, 0.1))], fur_d))
    o.append(blob("Schwanz", [("ell", (0, 0.46, 0.38), (0.4, 0.34, 0.32)), ("ell", (0, 0.8, 0.3), (0.34, 0.3, 0.24)),
                              ("ell", (0, 1.08, 0.32), (0.26, 0.24, 0.18)), ("ell", (0, 1.3, 0.42), (0.18, 0.18, 0.13)),
                              ("ell", (0, 1.44, 0.56), (0.11, 0.12, 0.1))], fur_d))
    # Creme: Schnauzenpolster, Wangen, Bauch
    o.append(blob("Creme", [
        ("ell", (0, -0.5, 1.56), (0.5, 0.3, 0.3)),
        ("ell", (0, -0.36, 0.84), (0.42, 0.24, 0.52)),
    ], cream))
    o.append(sphere((0, -0.82, 1.66), (0.17, 0.12, 0.11), mat("nase", NOSE, rough=0.25, sheen=0.0, coat=1.0)))
    o.append(sphere((0.06, -0.92, 1.7), (0.05, 0.02, 0.03), mat("glanz", "#FFFFFF", emit=6.0), seg=12))
    # Lächeln + Schnurrhaare
    mouth = mat("mund", "#4A2A24", rough=0.4, sheen=0.0)
    if MOOD == "staunend":
        o.append(sphere((0, -0.8, 1.44), (0.08, 0.04, 0.1), mouth))
    elif MOOD == "entschlossen":
        o.append(curve([(-0.18, -0.8, 1.46), (0, -0.84, 1.44), (0.2, -0.78, 1.5)], 0.018, mouth))
    elif MOOD == "traurig":
        o.append(curve([(-0.16, -0.8, 1.42), (0, -0.84, 1.47), (0.16, -0.8, 1.42)], 0.018, mouth))
    else:
        o.append(curve([(-0.2, -0.78, 1.5), (-0.08, -0.84, 1.42), (0, -0.83, 1.47), (0.08, -0.84, 1.42), (0.2, -0.78, 1.5)], 0.018, mouth))
    wh = mat("schnurrhaar", "#FFF6E6", rough=0.4, sheen=0.0)
    for s in (-1, 1):
        for k, dz in enumerate((0.06, -0.02, -0.1)):
            o.append(curve([(s * 0.34, -0.72, 1.6 + dz), (s * 0.58, -0.7, 1.62 + dz * 1.6), (s * 0.8, -0.6, 1.6 + dz * 2.4)], 0.008, wh))
        o.append(sphere((s * 0.46, -0.6, 1.58), (0.13, 0.05, 0.08), mat("wange", BLUSH, rough=0.7, sheen=0.3)))
    # Augen + schwebende Augenbrauen
    for s in (-1, 1):
        o += eye((s * 0.27, -0.5, 1.9), (0.17, 0.21), IRIS, look=(s * -0.2, -1, 0), tilt=s * -6)
        bz = {"staunend": (0.1, 0.12, 0.08), "entschlossen": (-0.06, 0.0, 0.06), "traurig": (0.06, 0.0, -0.06)}.get(MOOD, (0.0, 0.05, 0.01))
        o.append(curve([(s * 0.14, -0.58, 2.16 + bz[0]), (s * 0.27, -0.6, 2.16 + bz[1]), (s * 0.4, -0.55, 2.16 + bz[2])], 0.03, mat("braue", FUR_DARK, rough=0.6, sheen=0.4)))
    # Messing-Taucherbrille auf der Stirn, Halstuch mit Knoten, Kieseltasche
    brass, glass = mat("messing", BRASS, rough=0.25, sheen=0.0, metal=1.0), mat("glas", GLASS, rough=0.05, sheen=0.0, trans=0.6, coat=1.0)
    for s in (-1, 1):
        o.append(torus((s * 0.21, -0.3, 2.3), 0.15, 0.045, brass, rot=(48, 0, 0)))
        o.append(sphere((s * 0.21, -0.32, 2.3), (0.14, 0.04, 0.14), glass, rot=(-42, 0, 0)))
    strap = torus((0, 0.0, 2.22), 0.52, 0.035, mat("riemen", "#6B3E2A", rough=0.7, sheen=0.2), rot=(6, 0, 0))
    strap.scale = (1.0, 0.86, 1.0)
    o.append(strap)
    scarf = mat("halstuch", SCARF, rough=0.7, sheen=0.5)
    o.append(torus((0, -0.02, 1.36), 0.47, 0.1, scarf, rot=(-6, 0, 0)))
    o.append(blob("Knoten", [("ell", (0.24, -0.46, 1.3), (0.12, 0.08, 0.1)), ("ell", (0.36, -0.46, 1.12), (0.1, 0.06, 0.2), (0, -20, 0))], scarf))
    o.append(blob("Tasche", [("ell", (-0.46, -0.32, 0.7), (0.17, 0.1, 0.18))], mat("leder", "#7E4A2E", rough=0.6, sheen=0.2)))
    o.append(torus((-0.46, -0.42, 0.74), 0.05, 0.018, brass, rot=(90, 0, 0)))
    return o


def libelle():
    head = mat("df_kopf", DF_HEAD, rough=0.3, sheen=0.3, coat=0.8)
    body = mat("df_koerper", DF_BODY, rough=0.3, sheen=0.3, coat=0.8)
    o = []
    o.append(blob("Brust", [("ell", (0, 0.05, 0.0), (0.2, 0.22, 0.2)), ("ell", (0, 0.24, 0.04), (0.16, 0.16, 0.16))], head))
    seg = [(0, 0.42, 0.06, 0.12), (0, 0.6, 0.07, 0.105), (0, 0.78, 0.08, 0.09), (0, 0.95, 0.09, 0.078), (0, 1.1, 0.11, 0.068), (0, 1.24, 0.14, 0.06)]
    o.append(blob("Hinterleib", [("ball", (x, y, z), r * 1.15) for (x, y, z, r) in seg], body, resolution=0.02))
    o.append(blob("Kopf", [("ell", (0, -0.28, 0.06), (0.26, 0.24, 0.24))], head))
    for s in (-1, 1):   # riesige Facettenaugen-Kugeln mit Pupillen
        o += eye((s * 0.16, -0.36, 0.16), (0.15, 0.17), DF_EYE, look=(s * -0.1, -1, 0), tilt=s * -10)
    o.append(curve([(-0.08, -0.5, -0.04), (0, -0.53, -0.08), (0.08, -0.5, -0.04)], 0.012, mat("mund", "#4A2A24", rough=0.4, sheen=0.0)))
    o.append(sphere((-0.15, -0.46, 0.0), (0.06, 0.02, 0.035), mat("wange", BLUSH, rough=0.7, sheen=0.3)))
    o.append(sphere((0.15, -0.46, 0.0), (0.06, 0.02, 0.035), mat("wange", BLUSH, rough=0.7, sheen=0.3)))
    wing = mat("fluegel", WING, rough=0.1, sheen=0.0, trans=0.45, coat=1.0, emit=0.15)
    vein = mat("ader", "#5B7FD6", rough=0.3, sheen=0.0)
    for s in (-1, 1):
        for k, (dy, ang, ln) in enumerate(((-0.02, 12, 0.62), (0.18, -14, 0.56))):
            w = sphere((s * (ln * 0.6), dy, 0.2), (ln * 0.62, 0.15, 0.018), wing, rot=(0, s * -8, s * ang))
            o.append(w)
            o.append(curve([(s * 0.1, dy, 0.2), (s * ln * 0.6, dy - 0.02, 0.24), (s * ln * 1.05, dy, 0.21)], 0.007, vein))
    # Aufzieh-Spirale (Messing) auf dem Rücken
    brass = mat("messing", BRASS, rough=0.25, sheen=0.0, metal=1.0)
    o.append(torus((0, 0.12, 0.34), 0.08, 0.022, brass, rot=(90, 0, 90)))
    o.append(curve([(0, 0.12, 0.2), (0, 0.12, 0.28)], 0.02, brass))
    for s in (-1, 1):   # kleine Beinchen, eingezogen
        for k in range(3):
            o.append(curve([(s * 0.08, -0.02 + k * 0.1, -0.14), (s * 0.18, -0.06 + k * 0.1, -0.22), (s * 0.2, -0.1 + k * 0.1, -0.32)], 0.014, body))
    # Fühlerchen
    for s in (-1, 1):
        o.append(curve([(s * 0.06, -0.38, 0.28), (s * 0.14, -0.44, 0.42), (s * 0.2, -0.4, 0.5)], 0.01, body))
        o.append(sphere((s * 0.2, -0.4, 0.5), (0.035, 0.035, 0.035), head, seg=16))
    return o


def stage(views):
    w = bpy.data.worlds.new("himmel")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = lin("#8FD3FF")
    bg.inputs[1].default_value = 1.15
    bpy.context.scene.world = w
    # Sockel (Spielzeug-Diorama)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2.4, depth=0.4, location=(0, 0, -0.2))
    base = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    bev = base.modifiers.new("kante", "BEVEL")
    bev.width, bev.segments = 0.12, 4
    base.data.materials.append(mat("gras", "#7CCB5E", rough=0.8, sheen=0.3))
    # Licht: warme Sonne, kühles Fülllicht, Randlicht von hinten
    def light(kind, loc, energy, color, rot=None, size=1.0):
        ld = bpy.data.lights.new(kind + str(loc), kind)
        ld.energy = energy
        ld.color = lin(color)[:3]
        if kind == "AREA":
            ld.size = size
        if kind == "SUN":
            ld.angle = math.radians(8)
        lo = bpy.data.objects.new(ld.name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = [math.radians(a) for a in (rot or (0, 0, 0))]
        return lo
    light("SUN", (0, 0, 10), 3.4, "#FFE9C8", rot=(50, 10, -35))
    light("AREA", (-4, -4, 3), 260, "#BFD8FF", rot=(65, 0, -45), size=5)
    light("AREA", (2.5, 4, 3.5), 520, "#FFF1D8", rot=(-60, 0, 150), size=3)


def camera(loc, target, lens=55):
    cd = bpy.data.cameras.new("kam")
    cd.lens = lens
    co = bpy.data.objects.new("kam", cd)
    bpy.context.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co


def render(res=(1200, 900)):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.film_transparent = False
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Punchy"
    s.render.filepath = OUT
    bpy.ops.render.render(write_still=True)


reset()
stage(VIEW)
if VIEW in ("hero", "front", "side", "back"):
    group(otter(), (-0.2, 0, 0), {"hero": -24, "front": 0, "side": -90, "back": 180}[VIEW])
    df = group(libelle(), (1.3, -0.4, 2.4) if VIEW == "hero" else (1.3, 0, 2.5), {"hero": 55, "front": 0, "side": -90, "back": 180}[VIEW])
    df.scale = (0.9, 0.9, 0.9)
    df.rotation_euler[0] = math.radians(-8)
    camera((2.4, -7.6, 2.6) if VIEW == "hero" else (0, -8.2, 1.7), (0.2, 0, 1.3), lens=50)
    render()
elif VIEW == "otter_face":
    group(otter(), (0, 0, 0), -18)
    camera((0.9, -3.4, 2.0), (0, 0, 1.75), lens=70)
    render((900, 900))
elif VIEW == "libelle":
    df = group(libelle(), (0, 0, 1.4), 30)
    camera((1.2, -2.6, 2.0), (0, 0.3, 1.45), lens=70)
    render((900, 900))
