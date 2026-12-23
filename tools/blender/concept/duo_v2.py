"""Konzeptbild v2: Otter (Marlo) und Libelle (Zippa) als hochwertiger Stil-Zielbild-Render.
Aufruf: python3 duo_v2.py <ausgabe.png> [ansicht=hero] [samples=96] [breite=1600] [hoehe=900]
Ansichten: hero, otter, libelle, front, side, back
Ziel: Zielbild für den Look (Fell, Augen, Material, Licht, Diorama) – keine Spiel-Assets."""
import math
import random
import sys

import bpy
from mathutils import Euler, Vector

ARGS = sys.argv[1:]
OUT = ARGS[0] if ARGS else "/tmp/concept/v2.png"
VIEW = ARGS[1] if len(ARGS) > 1 else "hero"
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 96
RES = (int(ARGS[3]) if len(ARGS) > 3 else 1600, int(ARGS[4]) if len(ARGS) > 4 else 900)
FUR_ON = "--ohnefell" not in ARGS
random.seed(7)


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)


# ---------------------------------------------------------------- Materialien
_M = {}


def principled(name, color, rough=0.5, sheen=0.0, metal=0.0, coat=0.0, trans=0.0, sss=0.0, film=0.0, emit=0.0,
               bump=0.0, bump_scale=40.0, var=0.0, var_color=None, alpha=1.0):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.3, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.05
    b.inputs["Thin Film Thickness"].default_value = film
    b.inputs["Thin Film IOR"].default_value = 1.45
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    if var:   # leichte Farbvariation (Fell, Holz, Stein)
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 6.0
        n.inputs["Detail"].default_value = 3.0
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = lin(color)
        mix.inputs["B"].default_value = lin(var_color or color)
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value = 0.35
        r.inputs["From Max"].default_value = 0.65
        nt.links.new(n.outputs["Fac"], r.inputs["Value"])
        m2 = nt.nodes.new("ShaderNodeMath")
        m2.operation = "MULTIPLY"
        m2.inputs[1].default_value = var
        nt.links.new(r.outputs["Result"], m2.inputs[0])
        nt.links.new(m2.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    if bump:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = bump_scale
        n2.inputs["Detail"].default_value = 4.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _M[name] = m
    return m


def hair_mat(name, color, tip=None):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "COLOR"
    info = nt.nodes.new("ShaderNodeHairInfo")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = lin(color)
    mix.inputs["B"].default_value = lin(tip or color)
    nt.links.new(info.outputs["Intercept"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], h.inputs["Color"])
    h.inputs["Roughness"].default_value = 0.45
    h.inputs["Radial Roughness"].default_value = 0.6
    h.inputs["Coat"].default_value = 0.15
    nt.links.new(h.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    _M[name] = m
    return m


# ---------------------------------------------------------------- Formen
def _active(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def blob(name, parts, material, voxel=0.022, smooth=8, lam=0.7):
    """Teile (Ellipsoide/Kegel) zu einer weichen, modellierten Form verschmelzen."""
    objs = []
    for p in parts:
        kind, pos, size = p[0], p[1], p[2]
        rot = p[3] if len(p) > 3 else (0, 0, 0)
        if kind == "box":
            bpy.ops.mesh.primitive_cube_add(location=pos, scale=size)
        elif kind == "cone":   # Fellbüschel/Spitze: size = (radius, länge)
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=size[0], radius2=size[0] * 0.15, depth=size[1], location=pos)
        else:
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=pos)
            bpy.context.active_object.scale = (size, size, size) if kind == "ball" else size
        o = bpy.context.active_object
        o.rotation_euler = [math.radians(a) for a in rot]
        objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if len(objs) > 1:
        bpy.ops.object.join()
    obj = bpy.context.active_object
    obj.name = name
    rm = obj.modifiers.new("remesh", "REMESH")
    rm.mode, rm.voxel_size = "VOXEL", voxel
    sm = obj.modifiers.new("glatt", "LAPLACIANSMOOTH")
    sm.iterations, sm.lambda_factor = smooth, lam
    bpy.ops.object.modifier_apply(modifier="remesh")
    bpy.ops.object.modifier_apply(modifier="glatt")
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def fur(obj, material, length=0.028, count=9000, children=6, clump=0.4, rough=0.02, thick=0.004):
    """Kurzes Plüschfell als Haarpartikel – gibt den weichen, flauschigen Rand."""
    if not FUR_ON:
        return
    obj.data.materials.append(material)
    mod = obj.modifiers.new("fell", "PARTICLE_SYSTEM")
    ps = mod.particle_system.settings
    ps.type = "HAIR"
    ps.count = count
    ps.hair_length = length
    ps.use_advanced_hair = False
    ps.material = len(obj.data.materials)
    ps.child_type = "INTERPOLATED"
    ps.child_percent = children
    ps.rendered_child_count = children
    ps.clump_factor = clump
    ps.roughness_1 = rough
    ps.root_radius = 1.0
    ps.tip_radius = 0.0
    ps.radius_scale = thick
    ps.display_step = 2
    ps.render_step = 3


def sphere(name, pos, scale, material, rot=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=pos)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def torus(name, pos, major, minor, material, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(location=pos, major_radius=major, minor_radius=minor, major_segments=64, minor_segments=18)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = [math.radians(a) for a in rot]
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def tube(name, pts, radius, material, taper=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = Vector(p)
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        if taper:
            bp.radius = taper[i]
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def rig(objs, loc, rz=0.0, rx=0.0, s=1.0):
    root = bpy.data.objects.new("wurzel", None)
    bpy.context.collection.objects.link(root)
    for o in objs:
        o.parent = root
    root.location = loc
    root.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    root.scale = (s, s, s)
    return root


def eye(prefix, pos, size, iris_hex, dark_hex, look=(0.0, 0.0), yaw=0.0, lid_mat=None, lid=0.28):
    """Spielzeug-Auge: Augapfel, Iris mit dunklem Rand, Pupille, zwei Glanzpunkte – zur Kopfrundung gedreht."""
    sx, sz = size
    white = principled("augenweiss", "#FBFBF7", rough=0.12, coat=1.0, sss=0.2)
    rim = principled("iris_rand_" + iris_hex, dark_hex, rough=0.15, coat=1.0)
    iris = principled("iris_" + iris_hex, iris_hex, rough=0.12, coat=1.0, emit=0.15)
    pupil = principled("pupille", "#0E0A12", rough=0.08, coat=1.0)
    shine = principled("glanz", "#FFFFFF", emit=8.0)
    pivot = bpy.data.objects.new(prefix, None)
    bpy.context.collection.objects.link(pivot)
    lx, lz = look
    f = Vector((lx * sx * 0.25, -sx * 0.5, lz * sz * 0.2 - sz * 0.04))
    parts = [sphere(prefix + "_weiss", (0, 0, 0), (sx, sx * 0.6, sz), white),
             sphere(prefix + "_rand", f + Vector((0, 0.02, 0)), (sx * 0.7, sx * 0.1, sz * 0.74), rim),
             sphere(prefix + "_iris", f + Vector((0, -0.005, 0.01)), (sx * 0.6, sx * 0.1, sz * 0.64), iris),
             sphere(prefix + "_pupille", f + Vector((0, -0.025, 0)), (sx * 0.38, sx * 0.08, sz * 0.42), pupil),
             sphere(prefix + "_glanz1", f + Vector((sx * 0.2, -0.05, sz * 0.28)), (sx * 0.16, sx * 0.05, sz * 0.17), shine, seg=16),
             sphere(prefix + "_glanz2", f + Vector((-sx * 0.18, -0.045, -sz * 0.28)), (sx * 0.08, sx * 0.04, sz * 0.08), shine, seg=12)]
    for o in parts:
        o.parent = pivot
    pivot.location = pos
    pivot.rotation_euler = (0, 0, math.radians(yaw))
    return [pivot]


# ---------------------------------------------------------------- Marlo (Otter)
FUR = "#B9733C"
FUR_TIP = "#D99A5E"
FUR_DARK = "#7E4626"
CREAM = "#F7E3C0"
SCARF = "#25B3A1"
BRASS = "#E2A743"


def otter(pose="wave"):
    skin = principled("fell_basis", FUR, rough=0.7, sheen=0.8, var=0.35, var_color=FUR_DARK, bump=0.25)
    skin_d = principled("fell_dunkel_basis", FUR_DARK, rough=0.7, sheen=0.8, bump=0.25)
    cream = principled("creme_basis", CREAM, rough=0.7, sheen=0.8, sss=0.15, bump=0.2)
    hair_b = hair_mat("haar_fell", FUR, FUR_TIP)
    hair_d = hair_mat("haar_dunkel", FUR_DARK, FUR)
    hair_c = hair_mat("haar_creme", CREAM, "#FFF6E4")
    o = []
    wave = pose == "wave"
    # Kopf mit Wangenbüscheln, Stirnlocke; Körper birnenförmig; Arme in Pose
    head = [("ell", (0, 0, 1.86), (0.78, 0.66, 0.62)), ("ell", (0, -0.08, 1.66), (0.72, 0.6, 0.42)),
            ("ball", (-0.68, 0.04, 2.2), 0.17), ("ball", (0.68, 0.04, 2.2), 0.17),
            ("cone", (-0.78, -0.08, 1.62), (0.14, 0.34), (0, -100, -10)), ("cone", (0.78, -0.08, 1.62), (0.14, 0.34), (0, 100, 10)),
            ("cone", (-0.74, -0.06, 1.48), (0.11, 0.28), (0, -125, -10)), ("cone", (0.74, -0.06, 1.48), (0.11, 0.28), (0, 125, 10)),
            ("cone", (0.06, -0.26, 2.5), (0.1, 0.3), (-20, 18, 0)), ("cone", (-0.08, -0.18, 2.5), (0.09, 0.24), (-12, -22, 0))]
    body = [("ell", (0, 0.02, 0.82), (0.62, 0.54, 0.7)), ("ell", (0, 0.04, 1.28), (0.48, 0.44, 0.36)),
            ("ell", (-0.3, -0.02, 0.22), (0.24, 0.26, 0.26)), ("ell", (0.3, -0.02, 0.22), (0.24, 0.26, 0.26))]
    if wave:   # rechter Arm winkt, linker in der Hüfte
        arms = [("ell", (0.78, -0.16, 1.36), (0.15, 0.15, 0.28), (0, -62, 0)), ("ell", (1.06, -0.26, 1.56), (0.13, 0.13, 0.22), (0, -25, 0)),
                ("ell", (-0.62, -0.02, 0.98), (0.16, 0.16, 0.34), (0, 40, 0))]
    else:
        arms = [("ell", (-0.62, -0.12, 1.02), (0.16, 0.16, 0.34), (0, -28, 0)), ("ell", (0.62, -0.12, 1.02), (0.16, 0.16, 0.34), (0, 28, 0))]
    b = blob("Marlo_Koerper", head + body + arms, skin)
    fur(b, hair_b, count=14000)
    o.append(b)
    # Hände (mit Fingern) und Füße (mit Zehen), dunkler
    hands = []
    for (hx, hy, hz, rx) in ([(1.16, -0.3, 1.78, 10), (-0.74, -0.1, 0.72, 0)] if wave else [(-0.76, -0.24, 0.7, 0), (0.76, -0.24, 0.7, 0)]):
        hands += [("ell", (hx, hy, hz), (0.17, 0.12, 0.17)),
                  ("ell", (hx - 0.08, hy - 0.02, hz + 0.16), (0.05, 0.05, 0.09)), ("ell", (hx, hy - 0.02, hz + 0.19), (0.05, 0.05, 0.09)),
                  ("ell", (hx + 0.08, hy - 0.02, hz + 0.16), (0.05, 0.05, 0.09)), ("ell", (hx - 0.16, hy - 0.04, hz + 0.02), (0.05, 0.05, 0.07))]
    feet = []
    for fx in (-0.34, 0.34):
        feet += [("ell", (fx, -0.18, 0.07), (0.25, 0.34, 0.11)),
                 ("ball", (fx - 0.12, -0.46, 0.07), 0.08), ("ball", (fx, -0.5, 0.07), 0.085), ("ball", (fx + 0.12, -0.46, 0.07), 0.08)]
    hf = blob("Marlo_Pfoten", hands + feet, skin_d)
    fur(hf, hair_d, count=2500, length=0.02)
    o.append(hf)
    # Ruderschwanz: dick, abgeflacht, S-Kurve nach oben
    t = blob("Marlo_Schwanz", [("ell", (0, 0.5, 0.36), (0.38, 0.34, 0.3)), ("ell", (0, 0.86, 0.3), (0.32, 0.3, 0.22)),
                               ("ell", (0, 1.16, 0.38), (0.25, 0.24, 0.17)), ("ell", (0, 1.36, 0.58), (0.18, 0.17, 0.14), (-30, 0, 0)),
                               ("ell", (0, 1.46, 0.78), (0.13, 0.13, 0.14), (-50, 0, 0)), ("ell", (0, 1.47, 0.95), (0.09, 0.09, 0.11))], skin_d)
    fur(t, hair_d, count=3500, length=0.03)
    o.append(t)
    # Creme: Schnauzenpolster (zwei Backen + Kinn), Bauch mit Brustbüschel
    c = blob("Marlo_Creme", [("ell", (-0.17, -0.58, 1.6), (0.26, 0.22, 0.2)), ("ell", (0.17, -0.58, 1.6), (0.26, 0.22, 0.2)),
                             ("ell", (0, -0.52, 1.46), (0.26, 0.2, 0.16)),
                             ("ell", (0, -0.42, 0.86), (0.44, 0.22, 0.54)),
                             ("cone", (-0.1, -0.56, 1.22), (0.09, 0.22), (70, 0, 10)), ("cone", (0.1, -0.56, 1.22), (0.09, 0.22), (70, 0, -10)),
                             ("cone", (0, -0.58, 1.2), (0.08, 0.2), (80, 0, 0))], cream, voxel=0.018)
    fur(c, hair_c, count=6000, length=0.022)
    o.append(c)
    # Nase, offener Mund mit Zunge, Wangen, Schnurrhaare
    o.append(sphere("Nase", (0, -0.82, 1.72), (0.15, 0.11, 0.1), principled("nase", "#2E1F1E", rough=0.2, coat=1.0)))
    o.append(sphere("Nasenglanz", (0.05, -0.92, 1.76), (0.045, 0.02, 0.025), principled("glanz", "#FFFFFF", emit=8.0), seg=16))
    # Frohes, geschlossenes Lachen mit kleinem offenen Mundwinkel-Bogen und Zungenspitze
    mouth = principled("mund_innen", "#5A1E24", rough=0.5)
    o.append(tube("Lachen", [(-0.24, -0.72, 1.53), (-0.12, -0.79, 1.46), (0, -0.8, 1.45), (0.12, -0.79, 1.46), (0.24, -0.72, 1.53)],
                  0.022, mouth, taper=[0.5, 1, 1, 1, 0.5]))
    o.append(sphere("Mundbogen", (0, -0.765, 1.44), (0.11, 0.05, 0.045), mouth))
    o.append(sphere("Zunge", (0, -0.79, 1.425), (0.065, 0.035, 0.025), principled("zunge", "#F07C86", rough=0.35, sss=0.3)))
    for s in (-1, 1):
        o.append(sphere("Wange", (s * 0.44, -0.62, 1.6), (0.12, 0.05, 0.07), principled("wange", "#F29A8A", rough=0.8, alpha=0.75)))
        for k, dz in enumerate((0.05, -0.02, -0.09)):
            o.append(tube("Schnurrhaar", [(s * 0.3, -0.76, 1.62 + dz), (s * 0.5, -0.74, 1.64 + dz * 1.5), (s * 0.7, -0.66, 1.62 + dz * 2.4)],
                          0.007, principled("schnurrhaar", "#FFF7EA", rough=0.3), taper=[1.0, 0.7, 0.2]))
    # Augen mit Oberlid; Brauen
    lid = principled("lid", FUR, rough=0.7, sheen=0.8)
    for s in (-1, 1):
        o += eye("auge" + str(s), (s * 0.29, -0.5, 1.98), (0.19, 0.24), "#E89A2E", "#7A3B12", look=(0.0, 0.05), yaw=s * 16)
        o.append(tube("Braue", [(s * 0.16, -0.6, 2.27), (s * 0.29, -0.61, 2.33), (s * 0.42, -0.55, 2.28)], 0.032,
                      principled("braue", FUR_DARK, rough=0.6, sheen=0.5), taper=[0.6, 1.0, 0.6]))
    # Messing-Taucherbrille mit Nieten, Riemen um den Kopf
    brass = principled("messing", BRASS, rough=0.22, metal=1.0)
    glass = principled("brillenglas", "#9DE6F2", rough=0.03, trans=0.7, coat=1.0, film=380)
    for s in (-1, 1):
        o.append(torus("Brillenring", (s * 0.22, -0.24, 2.5), 0.16, 0.05, brass, rot=(40, 0, 0)))
        o.append(sphere("Brillenglas", (s * 0.22, -0.26, 2.5), (0.15, 0.035, 0.15), glass, rot=(-50, 0, 0)))
    o.append(tube("Brillensteg", [(-0.07, -0.28, 2.52), (0, -0.31, 2.54), (0.07, -0.28, 2.52)], 0.03, brass))
    for s in (-1, 1):   # kurze Riemenstücke zu den Seiten, verschwinden im Fell
        o.append(tube("Riemen", [(s * 0.37, -0.2, 2.48), (s * 0.52, -0.08, 2.38), (s * 0.62, 0.08, 2.24)], 0.035, principled("leder", "#5E3523", rough=0.55)))
    # Halstuch mit Punkten, Knoten und zwei Stoffzipfeln
    scarf = principled("halstuch", SCARF, rough=0.75, sheen=0.6, bump=0.1)
    o.append(torus("Halstuch", (0, 0.0, 1.4), 0.52, 0.15, scarf, rot=(-8, 0, 0), scale=(1.0, 0.92, 1.0)))
    o.append(blob("Knoten", [("ell", (0.26, -0.5, 1.34), (0.13, 0.09, 0.11)),
                             ("ell", (0.36, -0.5, 1.12), (0.12, 0.04, 0.22), (0, -24, 8)), ("ell", (0.2, -0.52, 1.1), (0.1, 0.04, 0.2), (0, 12, -6))], scarf, voxel=0.015))
    dots = principled("punkte", "#FFF6E0", rough=0.8)
    for k in range(9):
        a = k / 9 * math.tau + 0.3
        o.append(sphere("Punkt", (math.cos(a) * 0.5, math.sin(a) * 0.46 - 0.02, 1.4 + math.sin(a) * 0.06 + 0.07), (0.035, 0.035, 0.035), dots, seg=12))
    # Hüfttasche mit Klappe und Messingknopf
    leather = principled("tasche", "#7B4428", rough=0.6, bump=0.2)
    o.append(blob("Tasche", [("ell", (-0.5, -0.3, 0.68), (0.18, 0.12, 0.19))], leather, voxel=0.015))
    o.append(blob("Klappe", [("ell", (-0.52, -0.38, 0.78), (0.17, 0.06, 0.09))], principled("klappe", "#643620", rough=0.6), voxel=0.012))
    o.append(sphere("Knopf", (-0.53, -0.45, 0.76), (0.04, 0.025, 0.04), brass, seg=16))
    return o


# ---------------------------------------------------------------- Zippa (Libelle)
def libelle():
    shell = principled("panzer", "#35C7B6", rough=0.18, coat=1.0, film=320, sss=0.1)
    shell2 = principled("panzer2", "#7457D8", rough=0.18, coat=1.0, film=420, sss=0.1)
    o = []
    o.append(blob("Zippa_Kopf", [("ell", (0, -0.3, 0.08), (0.28, 0.25, 0.24)), ("ell", (0, -0.47, -0.02), (0.14, 0.1, 0.1))], shell, voxel=0.012))
    o.append(blob("Zippa_Brust", [("ell", (0, 0.04, 0.0), (0.2, 0.24, 0.21)), ("ell", (0, 0.24, 0.03), (0.15, 0.15, 0.15))], shell, voxel=0.012))
    seg = [(0.42, 0.05, 0.12), (0.6, 0.07, 0.106), (0.77, 0.09, 0.094), (0.93, 0.11, 0.082), (1.08, 0.14, 0.072), (1.21, 0.18, 0.064), (1.32, 0.23, 0.055)]
    for i, (y, z, r) in enumerate(seg):
        m = shell if i < 2 else shell2
        o.append(sphere("Segment", (0, y, z), (r * 1.05, r * 1.15, r), m))
        o.append(torus("Ring", (0, y + r * 0.95, z), r * 0.8, r * 0.16, principled("ring", "#2B2A6B", rough=0.3, coat=1.0), rot=(90, 0, 0)))
    for s in (-1, 1):
        o += eye("zauge" + str(s), (s * 0.17, -0.36, 0.17), (0.155, 0.18), "#2FD39E", "#0F6B55", look=(0.0, 0.1), yaw=s * 22)
        o.append(sphere("Wange", (s * 0.15, -0.5, 0.0), (0.06, 0.02, 0.035), principled("wange", "#F29A8A", rough=0.8, alpha=0.75)))
    o.append(tube("Mund", [(-0.07, -0.56, -0.02), (0, -0.585, -0.06), (0.07, -0.56, -0.02)], 0.012, principled("mund_innen", "#5A1E24", rough=0.5)))
    # Flügel: durchscheinend, Regenbogen-Dünnschicht, Adern
    wing = principled("fluegel", "#D7F6FF", rough=0.06, trans=0.9, coat=0.5, film=520, alpha=0.85)
    vein = principled("ader", "#4E6FD0", rough=0.3, coat=0.5)
    for s in (-1, 1):
        for dy, ang, ln, rx in ((-0.02, 14, 0.7, -6), (0.2, -12, 0.62, 6)):
            o.append(sphere("Fluegel", (s * ln * 0.62, dy, 0.22), (ln * 0.64, 0.16, 0.012), wing, rot=(rx, s * -10, s * ang)))
            o.append(tube("Ader", [(s * 0.1, dy, 0.22), (s * ln * 0.62, dy - 0.03, 0.27), (s * ln * 1.15, dy + 0.02, 0.24)], 0.006, vein, taper=[1, 0.8, 0.3]))
            o.append(tube("Ader", [(s * 0.2, dy + 0.05, 0.21), (s * ln * 0.7, dy + 0.1, 0.23), (s * ln * 1.1, dy + 0.07, 0.22)], 0.004, vein, taper=[1, 0.8, 0.3]))
    # Aufzieh-Schlüssel (Messing): Schaft + zwei Flügelösen
    brass = principled("messing", BRASS, rough=0.22, metal=1.0)
    o.append(tube("Schaft", [(0, 0.12, 0.2), (0, 0.12, 0.34)], 0.022, brass))
    for s in (-1, 1):
        o.append(torus("Oese", (s * 0.075, 0.12, 0.4), 0.07, 0.022, brass, rot=(90, 0, 90)))
    for s in (-1, 1):   # Fühler und Beinchen
        o.append(tube("Fuehler", [(s * 0.07, -0.38, 0.3), (s * 0.15, -0.46, 0.44), (s * 0.22, -0.42, 0.52)], 0.011, shell2))
        o.append(sphere("Fuehlerkugel", (s * 0.22, -0.42, 0.52), (0.04, 0.04, 0.04), shell, seg=16))
        for k in range(3):
            o.append(tube("Bein", [(s * 0.08, -0.02 + k * 0.1, -0.14), (s * 0.19, -0.08 + k * 0.1, -0.2), (s * 0.2, -0.16 + k * 0.1, -0.3)],
                          0.016, principled("bein", "#2B2A6B", rough=0.3), taper=[1, 0.8, 0.5]))
    return o


# ---------------------------------------------------------------- Diorama
def world():
    w = bpy.data.worlds.new("himmel")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = lin("#FFE9C9")
    ramp.color_ramp.elements[1].position = 0.38
    ramp.color_ramp.elements[1].color = lin("#3F9FEA")
    e = ramp.color_ramp.elements.new(0.08)
    e.color = lin("#BDE6FF")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    bpy.context.scene.world = w


def diorama():
    grass = principled("gras", "#6DC24E", rough=0.85, sheen=0.4, var=0.5, var_color="#A9DB5A")
    # Insel als weicher Hügel
    island = blob("Insel", [("ell", (0, 0, -0.5), (3.6, 3.0, 0.62)), ("ell", (1.8, 1.2, -0.4), (1.6, 1.4, 0.6)),
                            ("ell", (-1.9, 0.8, -0.45), (1.5, 1.3, 0.55))], grass, voxel=0.06, smooth=12)
    if FUR_ON:   # Gras als dicke, stilisierte Halme
        gh = hair_mat("haar_gras", "#4FAE3E", "#B9E86A")
        fur(island, gh, length=0.16, count=9000, children=3, clump=0.0, rough=0.05, thick=0.012)
    dirt = principled("erde", "#8C5A36", rough=0.9, var=0.4, var_color="#6B4127")
    blob("Inselrand", [("ell", (0, 0, -0.75), (3.75, 3.15, 0.5)), ("ell", (1.8, 1.2, -0.7), (1.7, 1.5, 0.5)),
                       ("ell", (-1.9, 0.8, -0.72), (1.6, 1.4, 0.48))], dirt, voxel=0.07, smooth=10)
    # Wasser rundherum
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.55))
    water = bpy.context.active_object
    water.data.materials.append(principled("wasser", "#3FB8B0", rough=0.04, coat=0.6, trans=0.4, bump=0.35, bump_scale=3.0))
    # Steg aus dicken, gerundeten Brettern
    wood = principled("holz", "#B07440", rough=0.6, var=0.5, var_color="#8A5530", bump=0.2, bump_scale=12)
    for k in range(6):
        bpy.ops.mesh.primitive_cube_add(location=(2.6 + k * 0.62, -1.9, -0.12 - k * 0.04), scale=(0.28, 0.95, 0.07))
        p = bpy.context.active_object
        p.rotation_euler = (0, 0, math.radians(random.uniform(-4, 4)))
        bv = p.modifiers.new("kante", "BEVEL")
        bv.width, bv.segments = 0.05, 4
        bpy.ops.object.shade_smooth()
        p.data.materials.append(wood)
    for x in (2.4, 5.6):
        for y in (-2.8, -1.0):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.12, depth=1.2, location=(x, y, -0.4))
            bpy.ops.object.shade_smooth()
            bpy.context.active_object.data.materials.append(wood)
    # Seerosen, Rohrkolben, Blumen, Steine, halb vergrabenes Messing-Zahnrad
    pad = principled("seerose", "#4DAF5A", rough=0.4, coat=0.3)
    pink = principled("bluete", "#FF8FB3", rough=0.5, sss=0.3)
    for (x, y, r) in ((-3.9, -1.6, 0.45), (-3.2, -2.6, 0.35), (4.2, 0.8, 0.5), (-4.6, 0.2, 0.3)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=0.03, location=(x, y, -0.53))
        bpy.ops.object.shade_smooth()
        bpy.context.active_object.data.materials.append(pad)
        sphere("Bluete", (x + r * 0.3, y, -0.46), (0.12, 0.12, 0.08), pink)
    reed = principled("rohr", "#5DA34A", rough=0.6)
    cob = principled("kolben", "#7A4A2C", rough=0.7, sheen=0.5)
    for (x, y, h) in ((-2.9, 1.9, 1.8), (-2.6, 2.2, 1.5), (-3.2, 1.6, 1.3), (3.2, 2.1, 1.7), (2.9, 2.5, 1.4)):
        tube("Halm", [(x, y, -0.5), (x + 0.05, y, -0.5 + h * 0.5), (x + 0.12, y, -0.5 + h)], 0.035, reed, taper=[1, 0.8, 0.5])
        sphere("Kolben", (x + 0.1, y, -0.5 + h * 0.86), (0.08, 0.08, 0.24), cob)
    flower_c = ["#FFD94A", "#FF8FB3", "#FFFFFF", "#B48CFF"]
    for k in range(26):
        a = random.uniform(0, math.tau)
        r = random.uniform(1.2, 3.0)
        x, y = math.cos(a) * r * 1.1, math.sin(a) * r * 0.85 + 0.3
        if abs(x) < 1.3 and y < 0.6:
            continue
        sphere("Blume", (x, y, 0.08), (0.07, 0.07, 0.04), principled("blume" + str(k % 4), flower_c[k % 4], rough=0.5, sss=0.2), seg=16)
    stone = principled("stein", "#A7A0B8", rough=0.75, var=0.4, var_color="#8B83A0", bump=0.3, bump_scale=8)
    for (x, y, s) in ((-1.7, -1.3, 0.32), (-2.1, -0.9, 0.22), (1.9, 0.9, 0.4), (2.4, 0.4, 0.24)):
        sphere("Stein", (x, y, 0.02), (s * 1.2, s, s * 0.7), stone, rot=(0, 0, random.uniform(0, 90)))
    brass = principled("messing", BRASS, rough=0.22, metal=1.0)
    gear = [("ell", (0, 0, 0), (0.62, 0.62, 0.1))] + [("box", (math.cos(k / 10 * math.tau) * 0.68, math.sin(k / 10 * math.tau) * 0.68, 0), (0.1, 0.1, 0.09),
                                                     (0, 0, math.degrees(k / 10 * math.tau))) for k in range(10)]
    g = blob("Zahnrad", gear, brass, voxel=0.015, smooth=3)
    g.location = (-2.0, 1.9, 0.05)
    g.rotation_euler = (math.radians(62), 0, math.radians(25))
    sphere("Nabe", (-2.0, 1.9, 0.05), (0.18, 0.18, 0.18), principled("nabe", "#6B4A2A", rough=0.4, metal=0.6))
    # Hintergrund in Ebenen: grüne Hügel, runde Bäume, Wolken, ein großes Uhrwerk-Zahnrad als Weltidee
    hill = principled("huegel", "#6FC35A", rough=0.85, var=0.5, var_color="#A6DB5C")
    for (x, y, sx, sy, sz) in ((-14, 26, 9, 5, 2.8), (2, 30, 12, 6, 3.6), (17, 24, 8, 5, 2.6), (-30, 32, 10, 6, 3.2), (32, 34, 11, 6, 3.0)):
        sphere("Huegel", (x, y, -1.2), (sx, sy, sz), hill)
    trunk = principled("stamm", "#7A4A2C", rough=0.8)
    leaf = principled("laub", "#4FB246", rough=0.7, sheen=0.5, var=0.6, var_color="#9ED65A", bump=0.4, bump_scale=6)
    for (x, y, z, r) in ((-9.5, 13, -0.6, 1.2), (-7.6, 15, -0.6, 0.9), (9.5, 14, -0.6, 1.3), (11.6, 16.5, -0.6, 1.0),
                         (-14, 24, 1.0, 1.4), (13, 23, 1.2, 1.3), (21, 25, 1.0, 1.1), (-22, 30, 1.6, 1.3)):
        tube("Stamm", [(x, y, z), (x + 0.1, y, z + r * 1.4)], r * 0.16, trunk, taper=[1.2, 0.8])
        blob("Krone", [("ball", (x, y, z + r * 2.1), r), ("ball", (x + r * 0.7, y, z + r * 1.7), r * 0.75),
                        ("ball", (x - r * 0.7, y + 0.2, z + r * 1.75), r * 0.72), ("ball", (x + 0.1, y - 0.3, z + r * 2.7), r * 0.62)],
             leaf, voxel=max(0.05, r * 0.05), smooth=6)
    cloud = principled("wolke", "#FFFFFF", rough=0.9, sss=0.5, emit=0.6)
    for (x, y, z, k) in ((-16, 44, 15, 1.0), (6, 50, 18, 1.3), (26, 42, 13, 0.9)):
        blob("Wolke", [("ball", (x, y, z), 2.0 * k), ("ball", (x + 2.4 * k, y, z - 0.5), 1.5 * k), ("ball", (x - 2.3 * k, y, z - 0.6), 1.4 * k),
                       ("ball", (x + 0.9 * k, y, z + 1.1 * k), 1.4 * k), ("ell", (x, y, z - 1.2 * k), (4.2 * k, 1.6 * k, 0.5 * k))], cloud, voxel=0.2, smooth=6)
    big = principled("fern_messing", "#E9B85C", rough=0.4, metal=0.6)
    gear = [("ell", (0, 0, 0), (4.0, 4.0, 0.5))] + [("box", (math.cos(k / 14 * math.tau) * 4.3, math.sin(k / 14 * math.tau) * 4.3, 0), (0.6, 0.55, 0.45),
                                                    (0, 0, math.degrees(k / 14 * math.tau))) for k in range(14)]
    g = blob("FernZahnrad", gear, big, voxel=0.12, smooth=3)
    g.location = (24, 36, 3.5)
    g.rotation_euler = (math.radians(90), 0, math.radians(-25))


def lights():
    def light(kind, loc, energy, color, rot, size=1.0):
        ld = bpy.data.lights.new(kind + str(loc), kind)
        ld.energy = energy
        ld.color = lin(color)[:3]
        if kind == "AREA":
            ld.size = size
        else:
            ld.angle = math.radians(6)
        lo = bpy.data.objects.new(ld.name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = [math.radians(a) for a in rot]
    light("SUN", (0, 0, 10), 4.2, "#FFE4BA", (48, 8, -40))
    light("AREA", (-5, -5, 4), 380, "#B9D6FF", (60, 0, -45), size=6)        # kühles Fülllicht
    light("AREA", (3.5, 4.5, 4.2), 900, "#FFE9C4", (-62, 0, 145), size=3.0)  # Randlicht
    light("AREA", (-3.5, 3.5, 3.5), 600, "#CDE6FF", (-60, 0, -140), size=3.0)


def camera(loc, target, lens=50, focus=None, fstop=2.8):
    cd = bpy.data.cameras.new("kam")
    cd.lens = lens
    co = bpy.data.objects.new("kam", cd)
    bpy.context.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if focus:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(focus) - Vector(loc)).length
        cd.dof.aperture_fstop = fstop
    bpy.context.scene.camera = co


def render():
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.transparent_max_bounces = 12
    s.render.resolution_x, s.render.resolution_y = RES
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Punchy"
    s.render.filepath = OUT
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
world()
lights()
if VIEW == "hero":
    diorama()
    rig(otter("wave"), (0.1, -0.4, 0.02), rz=-20)
    rig(libelle(), (1.55, -0.9, 2.55), rz=40, rx=-8, s=0.95)
    camera((3.4, -10.8, 3.0), (0.7, -0.2, 1.3), lens=50, focus=(0.1, -0.9, 1.7), fstop=4.0)
elif VIEW in ("front", "side", "back"):
    rz = {"front": 0, "side": -90, "back": 180}[VIEW]
    rig(otter("neutral"), (0, 0, 0), rz=rz)
    camera((0, -8.0, 1.5), (0, 0, 1.25), lens=50)
elif VIEW == "otter":
    diorama()
    rig(otter("wave"), (0.1, -0.4, 0.02), rz=-20)
    camera((1.6, -4.6, 2.3), (0.15, -0.4, 1.7), lens=70, focus=(0.1, -0.9, 1.9), fstop=2.8)
elif VIEW == "libelle":
    rig(libelle(), (0, 0, 1.4), rz=35, rx=-6)
    camera((1.3, -2.8, 2.1), (0, 0.2, 1.45), lens=70, focus=(0, -0.3, 1.5), fstop=4)
render()
