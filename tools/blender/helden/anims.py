"""Animationen des Spiel-Duos: dieselben 18 Namen wie bei Rusty & Pip (src/player/player_animator.gd). Posen als Drehungen um die
Welt-Achsen in Grad (Figur blickt nach +y, rechts = +x); nicht genannte Knochen stehen in der Grundhaltung REST: Odette sitzt mit
angelegten Flügeln im Rucksack und schaut an Marlos Kopf vorbei.
Marlos Arme hängen in der Grundhaltung schon 41° nach außen und sind kurz: Rund -50° um y hebt sie waagrecht, über -100° verschwinden
sie im großen Kopf. Über den Kopf greifen kann er nicht."""
import math

import bpy
from mathutils import Euler, Vector

FOLD = {"od_wing_r": ("size", 0.3, (90, 80, 0)), "od_wing_l": ("size", 0.3, (90, -80, 0))}                      # Flügel klein und nach unten: stecken im Rucksack
REST = dict(FOLD, od_head=(0, 0, 28), fore_r=(-12, 0, 0), fore_l=(-12, 0, 0))
OPEN = {"od_wing_r": (0, 0, 0), "od_wing_l": (0, 0, 0)}                                                          # Flügel ausgebreitet (wie gebaut)
UP = 0.70                                             # so weit steigt Odette aus dem Rucksack, wenn sie die Flügel braucht


def local_rot(pb, rot_deg):
    b = pb.bone.matrix_local.to_3x3()
    r = Euler([math.radians(a) for a in rot_deg], "XYZ").to_matrix()
    return (b.inverted() @ r @ b).to_quaternion()


def make(arm, name, keys):
    """keys: {Bild: {Knochen: (rx, ry, rz) oder ("loc", (x, y, z), (rx, ry, rz)) oder ("size", Faktor, (rx, ry, rz))}}"""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    for frame, pose in sorted(keys.items()):
        pose = {**REST, **pose}
        for pb in arm.pose.bones:
            pb.rotation_mode = "QUATERNION"
            spec, loc, size = pose.get(pb.name, (0, 0, 0)), (0, 0, 0), 1.0
            if spec and spec[0] == "loc":
                loc, spec = spec[1], spec[2]
            elif spec and spec[0] == "size":
                size, spec = spec[1], spec[2]
            pb.rotation_quaternion = local_rot(pb, spec)
            pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector(loc)
            pb.scale = (size, size, size)
            for what in ("rotation_quaternion", "location", "scale"):
                pb.keyframe_insert(what, frame=frame)
    arm.animation_data.action = None


def rise(h=UP, rot=(0, 0, 0)):
    return ("loc", (0, 0, h), rot)


def build(arm):
    idle = {"chest": (-2, 0, 0), "head": (0, 0, 6), "arm_r": (0, -4, 0), "arm_l": (0, 4, 0), "tail": (0, 0, 8), "tail2": (0, 0, 10), "tail3": (0, 0, 12)}
    make(arm, "Idle", {0: idle, 30: {"chest": (1, 0, 0), "head": (2, 0, -6), "arm_r": (0, -8, 0), "arm_l": (0, 8, 0), "od_head": (-6, 0, -30), "tail": (0, 0, -8),
                                     "tail2": (0, 0, -10), "tail3": (0, 0, -12)}, 60: idle})
    run_a = {"leg_r": (45, 0, 0), "leg_l": (-45, 0, 0), "foot_r": (-20, 0, 0), "arm_r": (-40, -8, 0), "arm_l": (40, 8, 0), "fore_r": (-25, 0, 0), "fore_l": (-55, 0, 0),
             "chest": (-10, 0, 6), "head": (6, 0, -5), "od_head": (10, 0, 20), "tail": (-8, 0, 14), "tail2": (-6, 0, 14)}
    run_b = {"leg_r": (-45, 0, 0), "leg_l": (45, 0, 0), "foot_l": (-20, 0, 0), "arm_r": (40, -8, 0), "arm_l": (-40, 8, 0), "fore_r": (-55, 0, 0), "fore_l": (-25, 0, 0),
             "chest": (-10, 0, -6), "head": (6, 0, 5), "od_head": (-6, 0, 34), "tail": (-8, 0, -14), "tail2": (-6, 0, -14)}
    make(arm, "Run", {0: run_a, 9: run_b, 18: run_a})
    jump = {"leg_r": (35, 0, 0), "leg_l": (8, 0, 0), "arm_r": (0, -60, 0), "arm_l": (0, 60, 0), "chest": (-5, 0, 0), "head": (8, 0, 0), "od_head": (15, 0, 20), "tail": (25, 0, 0)}
    make(arm, "Jump", {0: {"leg_r": (10, 0, 0), "arm_r": (0, -20, 0), "arm_l": (0, 20, 0)}, 6: jump, 10: jump})
    fall_a = {"arm_r": (0, -80, 0), "arm_l": (0, 80, 0), "leg_r": (-15, 0, 0), "leg_l": (15, 0, 0), "od_head": (-20, 0, 20), "tail": (-30, 0, 0), "tail2": (-15, 0, 0)}
    make(arm, "Fall", {0: fall_a, 10: dict(fall_a, arm_r=(0, -62, 0), arm_l=(0, 62, 0), leg_r=(15, 0, 0), leg_l=(-15, 0, 0)), 20: fall_a})
    fl_a = {"od_body": rise(), "od_wing_r": (0, -55, 0), "od_wing_l": (0, 55, 0), "od_tip_r": (0, -15, 0), "od_tip_l": (0, 15, 0), "od_head": (-10, 0, 0),
            "arm_r": (0, -40, 0), "arm_l": (0, 40, 0), "leg_r": (10, 0, 0), "leg_l": (-5, 0, 0), "tail": (-20, 0, 0)}
    make(arm, "Flutter", {0: fl_a, 4: dict(fl_a, od_wing_r=(0, 35, 0), od_wing_l=(0, -35, 0), od_tip_r=(0, 20, 0), od_tip_l=(0, -20, 0)), 8: fl_a})
    tuck = {"leg_r": (80, 0, 0), "leg_l": (80, 0, 0), "arm_r": (50, 0, 20), "arm_l": (50, 0, -20), "fore_r": (-60, 0, 0), "fore_l": (-60, 0, 0), "head": (-25, 0, 0),
            "chest": (-20, 0, 0), "tail": (40, 0, 0), "tail2": (30, 0, 0)}
    make(arm, "Salto", {0: {"leg_r": (20, 0, 0), "leg_l": (20, 0, 0)}, 5: tuck, 10: tuck})
    make(arm, "Claw", {0: {"arm_r": (-60, -60, 0), "chest": (0, 0, 25), "arm_l": (0, 20, 0)},
                       3: {"arm_r": (90, 0, 40), "fore_r": (0, 0, 0), "chest": (0, 0, -25), "arm_l": (-20, 20, 0), "head": (0, 0, -10), "tail": (0, 0, 25)},
                       10: {"arm_r": (20, -10, 0), "chest": (0, 0, -5)}})
    ball = {"leg_r": (90, 0, 0), "leg_l": (90, 0, 0), "arm_r": (80, 0, 25), "arm_l": (80, 0, -25), "fore_r": (-70, 0, 0), "fore_l": (-70, 0, 0), "head": (-40, 0, 0),
            "chest": (-30, 0, 0), "od_body": (-25, 0, 0), "tail": (50, 0, 0), "tail2": (40, 0, 0), "tail3": (30, 0, 0)}
    make(arm, "Roll", {0: ball, 5: dict(ball, head=(-45, 0, 0)), 10: ball})
    # Picken: Odette beugt sich rechts an Marlos Kopf vorbei nach vorn (über den Hut käme sie nicht)
    pk = {"od_body": ("loc", (0.62, 0.50, 0.30), (-50, 0, -12)), "od_head": (-10, 0, 0), "leg_r": (40, 0, 0), "leg_l": (30, 0, 0), "arm_r": (0, -35, 0), "arm_l": (0, 50, 0),
          "od_wing_r": ("size", 0.7, (0, -35, 0)), "od_wing_l": ("size", 0.7, (0, 35, 0)), "head": (0, 0, 10)}
    make(arm, "Peck", {0: pk, 3: dict(pk, od_head=(-55, 0, 0)), 6: pk})
    pound = {"arm_r": (0, -95, 0), "arm_l": (0, 95, 0), "od_body": rise(0.55), "od_head": (20, 0, 0), "od_wing_r": (0, -50, 0), "od_wing_l": (0, 50, 0), "tail": (30, 0, 0)}
    make(arm, "Pound", {0: {"arm_r": (0, -60, 0), "arm_l": (0, 60, 0)}, 4: pound, 8: pound})
    # Jubel: Arme schräg nach oben (über den großen Kopf reichen sie nicht), Odette flattert über dem Hut
    ch = {"arm_r": (0, -86, 0), "arm_l": (0, 86, 0), "fore_r": (0, -20, 0), "fore_l": (0, 20, 0), "head": (-15, 0, 0), "chest": (8, 0, 0), "od_body": rise(0.9), "od_wing_r": (0, -60, 0), "od_wing_l": (0, 60, 0),
          "od_head": (0, 0, 0), "tail": (0, 0, 25)}
    make(arm, "Cheer", {0: ch, 6: dict(ch, arm_r=(0, -98, 0), arm_l=(0, 98, 0), od_wing_r=(0, 35, 0), od_wing_l=(0, -35, 0), tail=(0, 0, -25)), 12: ch})
    hurt = {"chest": (15, 0, 0), "head": (6, 0, 0), "arm_r": (-70, -30, 0), "arm_l": (-70, 30, 0), "leg_r": (-30, 0, 0), "leg_l": (20, 0, 0), "od_body": (28, 0, 0),
            "od_head": (25, 0, 30), "tail": (-25, 0, 0)}
    make(arm, "Hurt", {0: {}, 3: hurt, 12: hurt})
    sw = {"arm_r": (60, -20, 0), "arm_l": (-20, 20, 0), "leg_r": (-30, 0, 0), "leg_l": (30, 0, 0), "head": (-15, 0, 0), "od_head": (-15, 0, 20), "tail": (0, 0, 20), "tail2": (0, 0, 20)}
    make(arm, "Swim", {0: sw, 10: dict(sw, arm_r=(-20, -20, 0), arm_l=(60, 20, 0), leg_r=(30, 0, 0), leg_l=(-30, 0, 0), tail=(0, 0, -20), tail2=(0, 0, -20)), 20: sw})
    dv = {"arm_r": (0, -95, 0), "arm_l": (0, 95, 0), "leg_r": (20, 0, 0), "leg_l": (20, 0, 0), "head": (-30, 0, 0), "tail": (-15, 0, 18), "tail2": (0, 0, 18)}
    make(arm, "Dive", {0: dv, 12: dict(dv, arm_r=(0, -25, 0), arm_l=(0, 25, 0), leg_r=(-25, 0, 0), leg_l=(-25, 0, 0), tail=(-15, 0, -18), tail2=(0, 0, -18)), 24: dv})
    make(arm, "Ram", {0: {"arm_r": (-80, -30, 0), "arm_l": (-80, 30, 0), "chest": (20, 0, 0), "head": (10, 0, 0)},
                      5: {"arm_r": (95, 0, 0), "arm_l": (95, 0, 0), "fore_r": (0, 0, 0), "fore_l": (0, 0, 0), "chest": (-25, 0, 0), "head": (-10, 0, 0), "leg_r": (30, 0, 0), "leg_l": (-20, 0, 0)},
                      13: {"arm_r": (70, 0, 0), "arm_l": (70, 0, 0), "chest": (-10, 0, 0)}})
    # Klettern: Arme greifen abwechselnd schräg nach vorn oben, Beine schieben nach
    cl = {"arm_r": (95, -55, 0), "arm_l": (60, 40, 0), "fore_r": (-10, 0, 0), "fore_l": (-40, 0, 0), "leg_r": (60, 0, 0), "leg_l": (15, 0, 0), "head": (-15, 0, 0), "chest": (10, 0, 0)}
    make(arm, "Climb", {0: cl, 10: dict(cl, arm_r=(60, -40, 0), arm_l=(95, 55, 0), fore_r=(-40, 0, 0), fore_l=(-10, 0, 0), leg_r=(15, 0, 0), leg_l=(60, 0, 0)), 20: cl})
    sl = {"leg_r": (80, 0, 10), "leg_l": (80, 0, -10), "arm_r": (0, -50, 0), "arm_l": (0, 50, 0), "chest": (-20, 0, 0), "head": (10, 0, 0), "od_head": (-20, 0, 0), "tail": (35, 0, 0)}
    make(arm, "Slide", {0: sl, 8: dict(sl, arm_r=(0, -62, 0), arm_l=(0, 38, 0)), 16: sl})
    hg = {"arm_r": (0, -95, 0), "arm_l": (0, 95, 0), "fore_r": (0, -25, 0), "fore_l": (0, 25, 0), "leg_r": (25, 0, 0), "leg_l": (-10, 0, 0), "head": (-10, 0, 0), "od_head": (15, 0, 20), "tail": (-20, 0, 0)}
    make(arm, "Hang", {0: hg, 12: dict(hg, leg_r=(-10, 0, 0), leg_l=(25, 0, 0)), 24: hg})
