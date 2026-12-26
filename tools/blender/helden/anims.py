"""Animationen des Spiel-Duos backen. Jede Animation ist eine Funktion Bild -> Pose (motion.py); sie stehen in clips_*.py und melden
sich mit @clip an. Gebacken wird Bild für Bild (30 je Sekunde): Pose setzen, Füße per IK auf ihr Ziel stellen lassen, das Ergebnis
aller Knochen ablesen und als Schlüssel schreiben. So bleiben Füße am Boden, wenn das Becken federt, und es gibt keine eckigen
Übergänge zwischen wenigen Schlüsselbildern."""
import math

import bpy
import numpy as np
from mathutils import Euler, Vector

import rig
from motion import base

FPS = 30
CLIPS = {}                                            # Name -> (Länge in Bildern, Schleife, Funktion Bild -> Pose)
CTL_PATH = 0.1                                        # Weg eines Steuerknochens bei Wert 1


def clip(name, frames, loop=True):
    def register(fn):
        CLIPS[name] = (frames, loop, fn)
        return fn
    return register


def setup_ik(arm):
    """Füße folgen beim Backen den Hilfsknochen ik_foot_*: Unterschenkel per IK über zwei Glieder, Fuß übernimmt die Drehung.
    Hände können genauso einem Ziel folgen (ik_hand_*, Kanal "ik_arm"): zum Greifen an Stange oder Stamm."""
    for n in ("r", "l"):
        c = arm.pose.bones[f"shin_{n}"].constraints.new("IK")
        c.target, c.subtarget, c.chain_count, c.use_stretch = arm, f"ik_foot_{n}", 2, False
        c = arm.pose.bones[f"foot_{n}"].constraints.new("COPY_ROTATION")
        c.target, c.subtarget = arm, f"ik_foot_{n}"
        c = arm.pose.bones[f"fore_{n}"].constraints.new("IK")
        c.target, c.subtarget, c.chain_count, c.use_stretch = arm, f"ik_hand_{n}", 2, False


def strip_ik(arm):
    for pb in arm.pose.bones:
        for c in list(pb.constraints):
            pb.constraints.remove(c)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n in rig.IK:
        arm.data.edit_bones.remove(arm.data.edit_bones[n])
    bpy.ops.object.mode_set(mode="OBJECT")


def apply(arm, pose):
    ik, ik_arm = (float(np.clip(pose.get(k, base(k))[0], 0, 1)) for k in ("ik", "ik_arm"))
    for pb in arm.pose.bones:
        n = pb.name
        pb.rotation_mode = "QUATERNION"
        if n in rig.CONTROLS:                         # Odettes Lider folgen Marlos, solange die Animation für sie nichts Eigenes vorgibt
            key = n[4:] if n[4:] in pose or n != "ctl_olid" else "lid"
            pb.location = (0, float(np.clip(pose.get(key, base(key))[0], 0, 1)) * CTL_PATH, 0)
            continue
        b = pb.bone.matrix_local.to_3x3()
        r, p, s = (pose.get(f"{n}.{k}", base(f"{n}.{k}")) for k in "rps")
        pb.rotation_quaternion = (b.inverted() @ Euler([math.radians(a) for a in r], "XYZ").to_matrix() @ b).to_quaternion()
        pb.location = b.inverted() @ Vector(p)
        pb.scale = (s[1], s[0], s[1])
        for c in pb.constraints:
            c.influence = ik_arm if n.startswith("fore_") else ik


def capture(arm, names):
    """Ergebnis nach IK: je Knochen Versatz, Drehung, Größe gegenüber seiner Grundhaltung."""
    bpy.context.view_layer.update()
    ev = arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = {}
    for n in names:
        pb = ev.pose.bones[n]
        rest = pb.bone.matrix_local
        if pb.parent:
            rest = pb.parent.matrix @ pb.parent.bone.matrix_local.inverted() @ rest
        loc, rot, size = (rest.inverted() @ pb.matrix).decompose()
        out[n] = np.array([*loc, *rot, *size])
    return out


def record(arm, name, names):
    frames, loop, fn = CLIPS[name]
    rows = {n: [] for n in names}
    for f in range(frames + 1):
        apply(arm, fn(0 if loop and f == frames else f))
        for n, v in capture(arm, names).items():
            if rows[n] and np.dot(rows[n][-1][3:7], v[3:7]) < 0:      # Drehung auf dem kurzen Weg halten
                v[3:7] = -v[3:7]
            rows[n].append(v)
    return {n: np.array(v) for n, v in rows.items()}


def write(arm, name, data):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    for n, rows in data.items():
        t = np.arange(len(rows), dtype=float)
        for path, cols in (("location", (0, 1, 2)), ("rotation_quaternion", (3, 4, 5, 6)), ("scale", (7, 8, 9))):
            for i, col in enumerate(cols):
                fc = act.fcurve_ensure_for_datablock(arm, f'pose.bones["{n}"].{path}', index=i)
                fc.keyframe_points.add(len(t))
                fc.keyframe_points.foreach_set("co", np.column_stack([t, rows[:, col]]).ravel())
                fc.keyframe_points.foreach_set("interpolation", np.full(len(t), 1, dtype=np.int32))      # linear zwischen den Bildern
                fc.update()
    arm.animation_data.action = None


def build(arm, only=None):
    import clips_air, clips_extra, clips_fly, clips_ground, clips_moves, clips_talk, clips_water  # noqa: F401  (melden ihre Animationen an)
    bpy.context.scene.render.fps = FPS
    names = [b.name for b in arm.data.bones if b.name not in rig.IK]
    setup_ik(arm)
    data = {name: record(arm, name, names) for name in CLIPS if not only or name in only}
    strip_ik(arm)
    for pb in arm.pose.bones:
        pb.location, pb.rotation_quaternion, pb.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
    for name, rows in data.items():
        write(arm, name, rows)
    print("Animationen:", {n: CLIPS[n][0] for n in data})
