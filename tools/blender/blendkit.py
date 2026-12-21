"""Gemeinsame Helfer für die Blender-Skripte von Cogwild (läuft mit dem Python-Modul `bpy`).

Formen werden aus Grundkörpern zusammengesetzt, leicht "handgemacht" verformt, mit Vertex-Farben
eingefärbt und optional starr an Knochen gebunden (N64-typisches Rigid-Skinning).
Blender-Koordinaten: Z oben, Figuren schauen nach +Y (wird im glTF/Godot zu -Z = vorne).
"""
import math
import random
import bmesh
import bpy
from mathutils import Euler, Matrix, Vector


def reset_scene(fps: int = 30) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = fps


def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


class Builder:
    """Sammelt Teile in einem bmesh mit Vertex-Farben und Knochen-Gewichten."""

    def __init__(self, seed: int = 7):
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.color.new("Col")
        self.deform = self.bm.verts.layers.deform.verify()
        self.groups: list[str] = []
        self.rng = random.Random(seed)
        self.parts = 0

    def _group(self, bone: str | None) -> int | None:
        if bone is None:
            return None
        if bone not in self.groups:
            self.groups.append(bone)
        return self.groups.index(bone)

    def _finish(self, verts, faces, matrix: Matrix, color, bone: str | None, smooth: bool, jitter: float) -> None:
        bmesh.ops.transform(self.bm, matrix=matrix, verts=verts)
        self.parts += 1
        color = color or (1.0, 1.0, 1.0)
        if jitter > 0.0:
            for v in verts:
                v.co += Vector((self.rng.uniform(-1, 1), self.rng.uniform(-1, 1), self.rng.uniform(-1, 1))) * jitter
        gi = self._group(bone)
        for v in verts:
            if gi is not None:
                v[self.deform][gi] = 1.0
        for f in faces:
            f.smooth = smooth
            # Farbverläufe pro Fläche auswerten: klare, kantige Farbgrenzen wie bei N64-Modellen.
            c = color(f.calc_center_median()) if callable(color) else color
            for loop in f.loops:
                # Byte-Farbschicht speichert sRGB – Werte direkt eintragen (keine Doppel-Umrechnung).
                loop[self.col] = (c[0], c[1], c[2], 1.0)

    @staticmethod
    def _faces_of(verts):
        fs = set()
        for v in verts:
            fs.update(v.link_faces)
        return list(fs)

    def sphere(self, pos, radius, color, bone=None, scale=(1, 1, 1), rot=(0, 0, 0), seg=10, rings=7, smooth=True, jitter=0.0):
        r = bmesh.ops.create_uvsphere(self.bm, u_segments=seg, v_segments=rings, radius=radius)
        m = Matrix.Translation(pos) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))
        self._finish(r["verts"], self._faces_of(r["verts"]), m, color, bone, smooth, jitter)

    def cone(self, pos, r1, r2, depth, color, bone=None, rot=(0, 0, 0), seg=10, smooth=True, scale=(1, 1, 1), jitter=0.0):
        r = bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=depth)
        m = Matrix.Translation(pos) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1))
        self._finish(r["verts"], self._faces_of(r["verts"]), m, color, bone, smooth, jitter)

    def box(self, pos, size, color, bone=None, rot=(0, 0, 0), bevel=0.0, smooth=False, jitter=0.0):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        verts = r["verts"]
        if bevel > 0.0:
            edges = list({e for v in verts for e in v.link_edges})
            res = bmesh.ops.bevel(self.bm, geom=verts + edges, offset=bevel / max(min(size), 0.001), segments=1, affect="EDGES", clamp_overlap=True)
            verts = list({v for v in verts if v.is_valid} | set(res.get("verts", [])))
            verts = [v for v in verts if v.is_valid]
        m = Matrix.Translation(pos) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*size, 1))
        self._finish(verts, self._faces_of(verts), m, color, bone, smooth, jitter)

    def to_object(self, name: str) -> bpy.types.Object:
        mesh = bpy.data.meshes.new(name)
        self.bm.normal_update()
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        for g in self.groups:
            obj.vertex_groups.new(name=g)
        mat = bpy.data.materials.new(name + "_mat")
        mesh.materials.append(mat)
        mesh.color_attributes.active_color = mesh.color_attributes["Col"]
        mesh.color_attributes.render_color_index = 0
        return obj


def triangles(obj: bpy.types.Object) -> int:
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def export_glb(path: str, animations: bool = False) -> None:
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=True, export_apply=False,
        export_animations=animations, export_animation_mode="ACTIONS", export_skins=animations,
        export_yup=True, export_materials="EXPORT")
