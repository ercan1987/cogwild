"""Volumen-Felsen (Klapperklippen XL, M0): Gelände als vorzeichenbehaftetes Distanzfeld (SDF) in
Godot-Koordinaten (x, y hoch, z nach Süden). Formen werden vereinigt/abgezogen (auch weich), mit
Rauschen aufgeraut und per Marching Cubes zu einem Modell. So entstehen echte Überhänge, Bögen,
Höhlen und hohle Berge. Danach: in Blender ausdünnen, Vertex-Farben je Fläche, flach schattiert."""
import math

import numpy as np
from skimage.measure import marching_cubes


class Volume:
    def __init__(self, lo, hi, voxel):
        self.lo, self.voxel = np.array(lo, float), voxel
        axes = [np.arange(lo[i], hi[i] + voxel * 0.5, voxel, dtype=np.float32) for i in range(3)]
        self.X, self.Y, self.Z = np.meshgrid(*axes, indexing="ij")
        self.d = np.full(self.X.shape, 50.0, np.float32)  # negativ = Fels

    # ---------------------------------------------------------------- Formen (liefern Distanzfelder)
    def sphere(self, c, r):
        return np.sqrt((self.X - c[0]) ** 2 + (self.Y - c[1]) ** 2 + (self.Z - c[2]) ** 2) - r

    def ellipsoid(self, c, rad):
        k = np.sqrt(((self.X - c[0]) / rad[0]) ** 2 + ((self.Y - c[1]) / rad[1]) ** 2 + ((self.Z - c[2]) / rad[2]) ** 2)
        return (k - 1.0) * min(rad)

    def box(self, lo, hi, round_=0.0):
        c = [(lo[i] + hi[i]) * 0.5 for i in range(3)]
        h = [(hi[i] - lo[i]) * 0.5 - round_ for i in range(3)]
        q = [np.abs(a - c[i]) - h[i] for i, a in enumerate((self.X, self.Y, self.Z))]
        out = np.sqrt(sum(np.maximum(qq, 0) ** 2 for qq in q))
        return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - round_

    def cylinder(self, cx, cz, r, y0, y1):
        """Senkrechter Zylinder; r darf ein Feld (vom Punkt abhängig) sein."""
        dr = np.sqrt((self.X - cx) ** 2 + (self.Z - cz) ** 2) - r
        dy = np.maximum(y0 - self.Y, self.Y - y1)
        return np.minimum(np.maximum(dr, dy), 0) + np.sqrt(np.maximum(dr, 0) ** 2 + np.maximum(dy, 0) ** 2)

    def capsule(self, a, b, r):
        a, b = np.array(a, float), np.array(b, float)
        ba = b - a
        px, py, pz = self.X - a[0], self.Y - a[1], self.Z - a[2]
        h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / ba.dot(ba), 0, 1)
        return np.sqrt((px - ba[0] * h) ** 2 + (py - ba[1] * h) ** 2 + (pz - ba[2] * h) ** 2) - r

    def sector(self, cx, cz, r0, r1, y0, y1, a0, a1):
        """Ringstück (Simse innen an Wänden): Radius r0..r1, Höhe y0..y1, Winkel a0..a1 in Grad (x=cos, z=sin)."""
        r = np.sqrt((self.X - cx) ** 2 + (self.Z - cz) ** 2)
        ang = np.degrees(np.arctan2(self.Z - cz, self.X - cx)) % 360.0
        mid, half = ((a0 + a1) * 0.5) % 360.0, (a1 - a0) * 0.5
        da = np.abs((ang - mid + 180.0) % 360.0 - 180.0) - half
        return np.maximum(np.maximum(np.abs(r - (r0 + r1) * 0.5) - (r1 - r0) * 0.5, np.abs(self.Y - (y0 + y1) * 0.5) - (y1 - y0) * 0.5),
                          np.radians(da) * np.maximum(r, 1.0))

    def heightfield(self, h):
        """Gelände unter der Höhe h(X, Z) (Feld)."""
        return (self.Y - h) * 0.7

    # ---------------------------------------------------------------- Verknüpfen
    def add(self, d, k=0.0):
        self.d = smin(self.d, d, k) if k > 0 else np.minimum(self.d, d)

    def cut(self, d, k=0.0):
        self.d = -smin(-self.d, d, k) if k > 0 else np.maximum(self.d, -d)

    def roughen(self, amp, freq, mask=None, seed=1.0):
        n = noise(self.X, self.Y, self.Z, freq, seed) * amp
        self.d += n if mask is None else n * mask

    def strata(self, amp, period, mask=None):
        """Waagerechte Gesteinsbänder: kleine Stufen in Felswänden."""
        s = amp * np.abs(np.sin(self.Y * math.pi / period))
        self.d += s if mask is None else s * mask

    # ---------------------------------------------------------------- Modell
    def mesh(self):
        v, f, _n, _vals = marching_cubes(self.d, level=0.0, spacing=(self.voxel,) * 3)
        v = v + self.lo
        # Marching Cubes liefert die Flächen bereits nach außen gerichtet (Fels innen negativ)
        return v.astype(np.float64), f.astype(np.int64)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def noise(X, Y, Z, freq, seed=1.0):
    """Billiges glattes 3D-Rauschen aus überlagerten Sinuswellen (deterministisch)."""
    out = np.zeros_like(X)
    amp, f = 1.0, freq
    for i in range(3):
        a, b, c = 1.7 * seed + i * 2.3, 0.9 * seed + i * 1.1, 2.9 * seed + i * 0.7
        out += amp * (np.sin(X * f + a + np.sin(Z * f * 0.7 + b)) * np.sin(Y * f * 1.3 + b) * np.sin(Z * f * 0.9 + c + np.sin(X * f * 0.6)))
        amp *= 0.5
        f *= 2.1
    return out


def to_blender(obj_name, verts, faces, color_fn, ratio, bpy, bmesh):
    """Godot-Koordinaten -> Blender (x, -z, y); ausdünnen; Farben je Fläche; flach schattiert."""
    mesh = bpy.data.meshes.new(obj_name)
    bv = [(x, -z, y) for (x, y, z) in verts]
    mesh.from_pydata(bv, [], [tuple(t) for t in faces])
    mesh.update()
    obj = bpy.data.objects.new(obj_name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bm.to_mesh(mesh)
    bm.free()
    if ratio < 1.0:
        mod = obj.modifiers.new("dec", "DECIMATE")
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        with bpy.context.temp_override(object=obj, active_object=obj):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    col = bm.loops.layers.color.new("Col")
    for f in bm.faces:
        f.smooth = False
        c = f.calc_center_median()
        n = f.normal
        rgb = color_fn((c.x, c.z, -c.y), (n.x, n.z, -n.y)) if color_fn else (1, 1, 1)
        for loop in f.loops:
            loop[col] = (rgb[0], rgb[1], rgb[2], 1.0)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.color_attributes.active_color = obj.data.color_attributes["Col"]
    obj.data.color_attributes.render_color_index = obj.data.color_attributes.active_color_index
    mat = bpy.data.materials.new(obj_name + "_mat")
    obj.data.materials.append(mat)
    return obj
