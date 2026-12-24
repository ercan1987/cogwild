"""Blender-Helfer für den Figurenbau: Netze anlegen, sauber in Quads umwandeln, Materialien, Kamera."""
import bpy
import numpy as np


def lin(h):
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def active(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    return o


def mesh(name, v, f, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f])
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o


def apply(o, kind, **kw):
    active(o)
    m = o.modifiers.new("m", kind)
    for k, val in kw.items():
        setattr(m, k, val)
    bpy.ops.object.modifier_apply(modifier=m.name)
    return o


def quads(o, faces, symmetric=False):
    """Marching-Cubes-Netz glätten und in gleichmäßige Quads umwandeln (QuadriFlow), danach auf die Skulptur ziehen."""
    apply(o, "SMOOTH", factor=0.5, iterations=6)
    high = o.copy()
    high.data = o.data.copy()
    bpy.context.collection.objects.link(high)
    active(o)
    bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=faces, use_mesh_symmetry=symmetric, use_preserve_sharp=False, smooth_normals=True)
    if len(o.data.polygons) > faces * 3:      # QuadriFlow gescheitert (Netz unverändert): gleichmäßiges Gitternetz als Ersatz
        area = sum(p.area for p in high.data.polygons)
        apply(o, "REMESH", mode="VOXEL", voxel_size=(area / faces) ** 0.5, use_smooth_shade=True)
    apply(o, "SHRINKWRAP", target=high, wrap_method="NEAREST_SURFACEPOINT")
    bpy.data.objects.remove(high)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


def mirrored(o):
    c = o.copy()
    c.data = o.data.copy()
    bpy.context.collection.objects.link(c)
    c.data.transform(__import__("mathutils").Matrix.Scale(-1, 4, (1, 0, 0)))
    c.data.flip_normals()
    return c


def material(name, color, rough=0.6, metal=0.0, coat=0.0, sheen=0.0, sss=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(color), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Scale"].default_value = 0.04
    m.diffuse_color = (*lin(color), 1)
    return m


def paint(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


# ---------------------------------------------------------------- Formen aus Kurven, Vertex-Farben
def ball(name, pos, r, seg=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=pos, radius=r)
    o = bpy.context.object
    o.name, o.scale = name, scale
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.shade_smooth()
    return o


def frames(p, closed=False):
    """Verdrehungsarme Begleitrahmen (Tangente, Normale, Binormale) entlang eines Linienzugs."""
    p = np.array([tuple(q) for q in p], float)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    n = np.cross(t[0], (0.31, 0.17, 0.93))
    out = []
    for q in t:
        n = n - q * (n @ q)
        n = n / np.linalg.norm(n)
        out.append((n.copy(), np.cross(q, n)))
    return p, t, out


def tube(name, pts, r, closed=False, sides=8, flat=1.0, normals=None):
    """Schlauch oder (mit normals und flat) flaches Band entlang von Punkten; r Zahl oder Liste."""
    p, t, fr = frames(pts, closed)
    n = len(p)
    rr = np.broadcast_to(np.array(r, float), (n,))
    v = []
    for i in range(n):
        a, b = fr[i]
        if normals is not None:
            a = np.array(normals[i], float)
            a = a - t[i] * (a @ t[i])
            a /= np.linalg.norm(a)
            b = np.cross(t[i], a)
        for k in range(sides):
            w = (k + 0.5) / sides * np.pi * 2
            c, s = np.cos(w), np.sin(w)
            if normals is not None:   # Bandquerschnitt: abgerundetes Rechteck
                c, s = np.sign(c) * abs(c) ** 0.45, np.sign(s) * abs(s) ** 0.45
            v.append(p[i] + a * c * rr[i] * flat + b * s * rr[i])
    f = [(i * sides + k, i * sides + (k + 1) % sides, ((i + 1) % n) * sides + (k + 1) % sides, ((i + 1) % n) * sides + k)
         for i in range(n if closed else n - 1) for k in range(sides)]
    if not closed:
        f += [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))]
    return mesh(name, v, f)


def coords(o):
    a = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", a)
    b = np.empty_like(a)
    o.data.vertices.foreach_get("normal", b)
    return a.reshape(-1, 3), b.reshape(-1, 3)


def color(o, fn, gloss=0.12):
    """Vertex-Farbe (linear) aus fn(Positionen, Normalen) -> (n, 3); Alpha trägt den Glanz (0 matt .. 1 spiegelnd)."""
    p, n = coords(o)
    c = np.full((len(p), 4), float(gloss))
    c[:, :3] = fn(p, n)
    at = o.data.color_attributes.get("Col") or o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", c.ravel())
    o.data.color_attributes.active_color = at
    o.data.color_attributes.render_color_index = 0
    return o


def flat(p, h):
    return np.tile(lin(h), (len(p), 1))


def mix(a, b, t):
    t = np.asarray(t)[:, None]
    return lin(a) * (1 - t) + lin(b) * t


def speckle(p, h, amount):
    r = np.sin(p @ np.array([127.1, 311.7, 74.7]) * 43.7) * 43758.5453
    return flat(p, h) * (1 + (r - np.floor(r) - 0.5)[:, None] * amount * 2)
