"""Die 10 Kernanimationen von Rusty & Pip (Posen als Welt-Achsen-Drehungen in Grad, siehe build_characters.py)."""
import math

import bpy  # noqa: F401
from mathutils import Euler, Vector


def _local_rot(pb, rot_deg):
    b = pb.bone.matrix_local.to_3x3()
    r = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix()
    return (b.inverted() @ r @ b).to_quaternion()


def _local_loc(pb, offset):
    return pb.bone.matrix_local.to_3x3().inverted() @ Vector(offset)


def make_action(arm, name: str, keys: dict) -> None:
    """keys: {frame: {bone: (rx, ry, rz) | ("loc", (x, y, z), (rx, ry, rz))}}"""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    for frame, pose in sorted(keys.items()):
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"
            spec = pose.get(pb.name, (0, 0, 0))
            loc = (0, 0, 0)
            if spec and spec[0] == "loc":
                loc, spec = spec[1], spec[2]
            pb.rotation_quaternion = _local_rot(pb, spec)
            pb.location = _local_loc(pb, loc)
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    arm.animation_data.action = None


def build_actions(arm) -> None:
    make_action(arm, "Idle", {
        0: {"chest": (-2, 0, 0), "head": (0, 0, 6), "arm_r": (0, -4, 0), "arm_l": (0, 4, 0), "pip_head": (0, 0, 25), "tail": (0, 0, 10)},
        30: {"chest": (1, 0, 0), "head": (2, 0, -6), "arm_r": (0, -8, 0), "arm_l": (0, 8, 0), "pip_head": (-5, 0, -25), "tail": (0, 0, -10)},
        60: {"chest": (-2, 0, 0), "head": (0, 0, 6), "arm_r": (0, -4, 0), "arm_l": (0, 4, 0), "pip_head": (0, 0, 25), "tail": (0, 0, 10)},
    })
    run_a = {"leg_r": (45, 0, 0), "leg_l": (-45, 0, 0), "arm_r": (-40, -8, 0), "arm_l": (40, 8, 0), "chest": (-10, 0, 6), "head": (6, 0, -5), "pip_head": (12, 0, 0), "tail": (0, 0, 15)}
    run_b = {"leg_r": (-45, 0, 0), "leg_l": (45, 0, 0), "arm_r": (40, -8, 0), "arm_l": (-40, 8, 0), "chest": (-10, 0, -6), "head": (6, 0, 5), "pip_head": (-8, 0, 0), "tail": (0, 0, -15)}
    make_action(arm, "Run", {0: run_a, 9: run_b, 18: run_a})
    jump = {"leg_r": (35, 0, 0), "leg_l": (8, 0, 0), "arm_r": (0, -60, 0), "arm_l": (0, 60, 0), "chest": (-5, 0, 0), "head": (8, 0, 0), "pip_head": (15, 0, 0)}
    make_action(arm, "Jump", {0: {"leg_r": (10, 0, 0), "arm_r": (0, -20, 0), "arm_l": (0, 20, 0)}, 6: jump, 10: jump})
    fall_a = {"arm_r": (0, -110, 0), "arm_l": (0, 110, 0), "leg_r": (-15, 0, 0), "leg_l": (15, 0, 0), "pip_head": (-20, 0, 0)}
    fall_b = {"arm_r": (0, -95, 0), "arm_l": (0, 95, 0), "leg_r": (15, 0, 0), "leg_l": (-15, 0, 0), "pip_head": (-20, 0, 0)}
    make_action(arm, "Fall", {0: fall_a, 10: fall_b, 20: fall_a})
    up = ("loc", (0, 0, 0.32), (0, 0, 0))
    fl_a = {"pip_body": up, "pip_wing_r": (0, -60, 0), "pip_wing_l": (0, 60, 0), "pip_head": (-10, 0, 0),
            "arm_r": (0, -40, 0), "arm_l": (0, 40, 0), "leg_r": (10, 0, 0), "leg_l": (-5, 0, 0)}
    fl_b = dict(fl_a, pip_wing_r=(0, 40, 0), pip_wing_l=(0, -40, 0))
    make_action(arm, "Flutter", {0: fl_a, 4: fl_b, 8: fl_a})
    tuck = {"leg_r": (80, 0, 0), "leg_l": (80, 0, 0), "arm_r": (50, 0, 20), "arm_l": (50, 0, -20), "head": (-25, 0, 0), "chest": (-20, 0, 0)}
    make_action(arm, "Salto", {0: {"leg_r": (20, 0, 0), "leg_l": (20, 0, 0)}, 5: tuck, 10: tuck})
    make_action(arm, "Claw", {
        0: {"arm_r": (-60, -60, 0), "chest": (0, 0, 25), "arm_l": (0, 20, 0)},
        3: {"arm_r": (90, 0, 40), "chest": (0, 0, -25), "arm_l": (-20, 20, 0), "head": (0, 0, -10)},
        10: {"arm_r": (20, -10, 0), "chest": (0, 0, -5)},
    })
    ball = {"leg_r": (90, 0, 0), "leg_l": (90, 0, 0), "arm_r": (80, 0, 25), "arm_l": (80, 0, -25), "head": (-40, 0, 0), "chest": (-30, 0, 0), "pip_body": (-30, 0, 0)}
    make_action(arm, "Roll", {0: ball, 5: dict(ball, head=(-45, 0, 0)), 10: ball})
    lean = ("loc", (0, 0.15, 0.2), (-45, 0, 0))
    pk_a = {"pip_body": lean, "pip_head": (-10, 0, 0), "leg_r": (40, 0, 0), "leg_l": (30, 0, 0), "arm_r": (0, -50, 0), "arm_l": (0, 50, 0)}
    make_action(arm, "Peck", {0: pk_a, 3: dict(pk_a, pip_head=(-55, 0, 0)), 6: pk_a})
    pound = {"arm_r": (0, -160, 0), "arm_l": (0, 160, 0), "pip_body": ("loc", (0, 0, 0.1), (0, 0, 0)), "pip_head": (20, 0, 0),
             "pip_wing_r": (0, -50, 0), "pip_wing_l": (0, 50, 0)}
    make_action(arm, "Pound", {0: {"arm_r": (0, -60, 0), "arm_l": (0, 60, 0)}, 4: pound, 8: pound})
    # Jubel beim Zahnrad: beide Arme hoch, Pip flattert über Rustys Kopf.
    ch_a = {"arm_r": (0, -150, -20), "arm_l": (0, 150, 20), "head": (-15, 0, 0), "chest": (8, 0, 0),
            "pip_body": ("loc", (0, 0, 0.45), (0, 0, 0)), "pip_wing_r": (0, -70, 0), "pip_wing_l": (0, 70, 0), "tail": (0, 0, 25)}
    ch_b = dict(ch_a, arm_r=(0, -170, 10), arm_l=(0, 170, -10), pip_wing_r=(0, 40, 0), pip_wing_l=(0, -40, 0), tail=(0, 0, -25))
    make_action(arm, "Cheer", {0: ch_a, 6: ch_b, 12: ch_a})
    # Treffer: nach hinten geworfen, Arme vorn, Pip verdreht die Augen.
    hurt = {"chest": (25, 0, 0), "head": (20, 0, 0), "arm_r": (-70, -30, 0), "arm_l": (-70, 30, 0),
            "leg_r": (-30, 0, 0), "leg_l": (20, 0, 0), "pip_body": (30, 0, 0), "pip_head": (25, 0, 30)}
    make_action(arm, "Hurt", {0: {}, 3: hurt, 12: hurt})
    # Oberflächen-Schwimmen: Hundepaddeln, Pip hält den Kopf hoch.
    sw_a = {"arm_r": (60, -20, 0), "arm_l": (-20, 20, 0), "leg_r": (-30, 0, 0), "leg_l": (30, 0, 0), "head": (-15, 0, 0), "pip_head": (-15, 0, 0)}
    sw_b = dict(sw_a, arm_r=(-20, -20, 0), arm_l=(60, 20, 0), leg_r=(30, 0, 0), leg_l=(-30, 0, 0))
    make_action(arm, "Swim", {0: sw_a, 10: sw_b, 20: sw_a})
    # Tauchen: Brustschwimm-Züge (der Körper wird im Spiel waagerecht gekippt).
    dv_a = {"arm_r": (0, -150, 0), "arm_l": (0, 150, 0), "leg_r": (20, 0, 0), "leg_l": (20, 0, 0), "head": (-30, 0, 0), "pip_wing_r": (0, -30, 0), "pip_wing_l": (0, 30, 0)}
    dv_b = dict(dv_a, arm_r=(0, -40, 0), arm_l=(0, 40, 0), leg_r=(-25, 0, 0), leg_l=(-25, 0, 0))
    make_action(arm, "Dive", {0: dv_a, 12: dv_b, 24: dv_a})
    # Ramm-Faust: ausholen, dann beide Fäuste nach vorn stoßen.
    make_action(arm, "Ram", {
        0: {"arm_r": (-80, -30, 0), "arm_l": (-80, 30, 0), "chest": (20, 0, 0), "head": (10, 0, 0)},
        5: {"arm_r": (95, 0, 0), "arm_l": (95, 0, 0), "chest": (-25, 0, 0), "head": (-10, 0, 0), "leg_r": (30, 0, 0), "leg_l": (-20, 0, 0)},
        13: {"arm_r": (70, 0, 0), "arm_l": (70, 0, 0), "chest": (-10, 0, 0)},
    })
    # Klettern: abwechselnd greifen, Beine schieben nach (Körper hängt am Stamm).
    cl_a = {"arm_r": (0, -150, -20), "arm_l": (0, 100, 30), "leg_r": (60, 0, 0), "leg_l": (15, 0, 0), "head": (-15, 0, 0), "chest": (10, 0, 0)}
    cl_b = dict(cl_a, arm_r=(0, -100, -30), arm_l=(0, 150, 20), leg_r=(15, 0, 0), leg_l=(60, 0, 0))
    make_action(arm, "Climb", {0: cl_a, 10: cl_b, 20: cl_a})
    # Rutschen: auf dem Hosenboden, Arme seitlich zum Balancieren, Pip jubelt.
    sl = {"leg_r": (80, 0, 10), "leg_l": (80, 0, -10), "arm_r": (0, -80, 0), "arm_l": (0, 80, 0), "chest": (-20, 0, 0),
          "head": (10, 0, 0), "pip_wing_r": (0, -60, 0), "pip_wing_l": (0, 60, 0), "pip_head": (-20, 0, 0)}
    make_action(arm, "Slide", {0: sl, 8: dict(sl, arm_r=(0, -95, 0), arm_l=(0, 65, 0)), 16: sl})
    # Hängen (Seilrutsche): beide Arme hoch, Beine baumeln.
    hg = {"arm_r": (0, -170, 0), "arm_l": (0, 170, 0), "leg_r": (25, 0, 0), "leg_l": (-10, 0, 0), "head": (-10, 0, 0), "pip_head": (15, 0, 0)}
    make_action(arm, "Hang", {0: hg, 12: dict(hg, leg_r=(-10, 0, 0), leg_l=(25, 0, 0)), 24: hg})
