"""Hilfsfunktionen für den Klapperklippen-2.0-Generator."""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "blender"))
import island_shape as S  # noqa: E402

H = S.height
ext, subs, nodes, ids = [], [], [], {}


def res(path, kind="PackedScene"):
    if path not in ids:
        ids[path] = f"r{len(ids) + 1}"
        ext.append(f'[ext_resource type="{kind}" path="{path}" id="{ids[path]}"]')
    return ids[path]


def xf(x, y, z, yaw=0.0, scale=1.0):
    c, s = math.cos(math.radians(yaw)) * scale, math.sin(math.radians(yaw)) * scale
    return f"Transform3D({c:.4f}, 0, {s:.4f}, 0, {scale}, 0, {-s:.4f}, 0, {c:.4f}, {x:.2f}, {y:.2f}, {z:.2f})"


def group(name, parent="."):
    nodes.append(f'[node name="{name}" type="Node3D" parent="{parent}"]\n')


def inst(name, path, parent, x, y, z, yaw=0.0, extra="", scale=1.0):
    nodes.append(f'[node name="{name}" parent="{parent}" instance=ExtResource("{res(path)}")]\ntransform = {xf(x, y, z, yaw, scale)}\n{extra}')


def on_ground(name, path, parent, x, z, yaw=0.0, extra="", dy=0.0, scale=1.0, below=999.0):
    inst(name, path, parent, x, H(x, z, below=below) + dy, z, yaw, extra, scale)


def script_node(name, script, parent, extra="", x=0.0, y=0.0, z=0.0, kind="Node3D"):
    nodes.append(f'[node name="{name}" type="{kind}" parent="{parent}"]\ntransform = {xf(x, y, z)}\nscript = ExtResource("{res(script, "Script")}")\n{extra}')


def paths(*names):
    return "Array[NodePath]([" + ", ".join(f'NodePath("{n}")' for n in names) + "])"


CHECK = []


def screw_path(name, parent, pts, count, height=0.7, air=False):
    """ScrewPath durch Weltpunkte (Bodenhöhe wird ergänzt, wenn y None ist)."""
    if len(pts) == 1:  # einzelne Schraube direkt setzen
        (x, y, z) = pts[0]
        yy = H(x, z) if y is None else y
        CHECK.append((name, [(x, yy, z), (x, yy, z)], 1, height, air))
        inst(name, "res://scenes/gameplay/collectibles/screw.tscn", parent, x, yy + height, z)
        return 1
    sid = f"curve_{name}"
    pts = _follow_ground(pts)
    CHECK.append((name, [(x, H(x, z) if y is None else y, z) for (x, y, z) in pts], count, height, air))
    flat = []
    for (x, y, z) in pts:
        yy = H(x, z) if y is None else y
        flat += [0, 0, 0, 0, 0, 0, round(x, 2), round(yy, 2), round(z, 2)]
    subs.append(f'[sub_resource type="Curve3D" id="{sid}"]\n_data = {{"points": PackedVector3Array({", ".join(str(v) for v in flat)}), '
                f'"tilts": PackedFloat32Array({", ".join("0" for _ in pts)})}}\npoint_count = {len(pts)}\n')
    nodes.append(f'[node name="{name}" type="Path3D" parent="{parent}"]\nscript = ExtResource("{res("res://src/puzzles/screw_path.gd", "Script")}")\n'
                 f'curve = SubResource("{sid}")\ncount = {count}\nheight = {height}\n')
    return count


def _follow_ground(pts, step=3.0):
    """Zwischenpunkte auf Bodenhöhe einfügen, wo beide Enden am Boden liegen – die Schrauben folgen dem Gelände."""
    out = []
    for i, (x, y, z) in enumerate(pts):
        out.append((x, y, z))
        if i + 1 < len(pts) and y is None and pts[i + 1][1] is None:
            x2, _, z2 = pts[i + 1]
            n = int(math.dist((x, z), (x2, z2)) / step)
            for k in range(1, n):
                t = k / n
                out.append((x + (x2 - x) * t, None, z + (z2 - z) * t))
    return out


def write(path, root_header):
    out = "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(subs) + "\n" + root_header + "\n".join(nodes)
    open(path, "w").write(out)


def check_screws():
    """Prüft jede Schraube (gleichmäßig entlang der Strecke): nicht im Boden, nicht hoch in der Luft."""
    bad = []
    for name, pts, count, height, air in CHECK:
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        lens = [math.dist(a, b) for a, b in segs]
        total = sum(lens)
        for k in range(count):
            d = total * (k / (count - 1) if count > 1 else 0.5)
            if total < 1e-6:
                x, y, z = pts[0][0], pts[0][1] + height, pts[0][2]
                g = H(x, z, below=y + 0.5)
                if (y < g + 0.3 or y > g + 3.0) and not air:
                    bad.append(f"{name}#{k}: y {y:.1f}, Boden {g:.1f} bei ({x:.0f}, {z:.0f})")
                break
            for (a, b), l in zip(segs, lens):
                if d <= l + 1e-6:
                    t = d / l if l > 0 else 0
                    x, y, z = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + height, a[2] + (b[2] - a[2]) * t)
                    g = H(x, z, below=y + 0.5)
                    if (y < g + 0.3 and not air) or (y > g + 3.0 and not air):
                        bad.append(f"{name}#{k}: y {y:.1f}, Boden {g:.1f} bei ({x:.0f}, {z:.0f})")
                    break
                d -= l
    return bad
