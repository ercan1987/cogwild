"""Hilfsfunktionen für den Moorprobe-Generator (schreibt .tscn-Text)."""
import math

ext, subs, nodes, ids = [], [], [], {}
G = "res://scenes/gameplay/"
M = "res://scenes/moorprobe/"


def reset():
    ext.clear(), subs.clear(), nodes.clear(), ids.clear()


def res(path, kind="PackedScene"):
    if path not in ids:
        ids[path] = f"r{len(ids) + 1}"
        ext.append(f'[ext_resource type="{kind}" path="{path}" id="{ids[path]}"]')
    return ids[path]


def xf(x, y, z, ry=0.0, rx=0.0, rz=0.0, s=1.0):
    """Transform3D mit Euler-Winkeln in Grad (Godot-Reihenfolge YXZ) und Skalierung."""
    cy, sy = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    cx, sx = math.cos(math.radians(rx)), math.sin(math.radians(rx))
    cz, sz = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]  # noqa: E731
    R = mul(mul(Ry, Rx), Rz)
    cols = [R[0][0] * s, R[1][0] * s, R[2][0] * s, R[0][1] * s, R[1][1] * s, R[2][1] * s, R[0][2] * s, R[1][2] * s, R[2][2] * s]
    return "Transform3D(" + ", ".join(f"{v:.4f}" for v in cols) + f", {x:.3f}, {y:.3f}, {z:.3f})"


def group(name, parent=".", x=0.0, y=0.0, z=0.0, script=None, extra=""):
    sc = f'script = ExtResource("{res(script, "Script")}")\n' if script else ""
    nodes.append(f'[node name="{name}" type="Node3D" parent="{parent}"]\ntransform = {xf(x, y, z)}\n{sc}{extra}')


def inst(name, path, parent, x, y, z, ry=0.0, extra="", rx=0.0, rz=0.0, s=1.0):
    nodes.append(f'[node name="{name}" parent="{parent}" instance=ExtResource("{res(path)}")]\ntransform = {xf(x, y, z, ry, rx, rz, s)}\n{extra}')


def node(name, kind, parent, extra="", x=0.0, y=0.0, z=0.0, script=None, ry=0.0):
    sc = f'script = ExtResource("{res(script, "Script")}")\n' if script else ""
    tr = f"transform = {xf(x, y, z, ry)}\n" if kind not in ("Node",) else ""
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"]\n{tr}{sc}{extra}')


def paths(*names):
    return "Array[NodePath]([" + ", ".join(f'NodePath("{n}")' for n in names) + "])"


def floats(*v):
    return "PackedFloat32Array(" + ", ".join(f"{a}" for a in v) + ")"


def ints(*v):
    return "PackedInt32Array(" + ", ".join(str(a) for a in v) + ")"


def strs(*v):
    return "PackedStringArray(" + ", ".join(f'"{a}"' for a in v) + ")"


def write(path, root_header):
    out = "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(subs) + "\n" + root_header + "\n".join(nodes)
    open(path, "w").write(out)


SCREWS = []


def screw(parent, x, y, z):
    """Einzelne Schraube; y = Standhöhe (die Schraube schwebt 0.7 m darüber)."""
    SCREWS.append((parent, x, y, z))
    inst(f"Schraube{len(SCREWS)}", G + "collectibles/screw.tscn", parent, x, y + 0.7, z)


def screw_line(parent, a, b, n):
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0.5
        screw(parent, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
