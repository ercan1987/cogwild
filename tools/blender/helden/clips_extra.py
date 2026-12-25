"""Sonderbewegungen: Torpedo, Flug aus der Kanone, Niederlage und Aufrappeln, Tragen. Bildangaben bei 30 Bildern je Sekunde."""
import numpy as np

from anims import clip
from clips_ground import run, walk
from motion import Keyed, P, add, both, pulse, swing, wave
from parts import crest, ears, foot, stretch, tail, wings


@clip("Torpedo", 8)
def torpedo(f):
    k, q = swing(f, 8), swing(f, 4)                         # das Spiel dreht die Figur um ihre Längsachse: lang gestreckt, Arme angelegt, Beine
    body = P(ik=0, hips=(3, 0, 0), spine=(3, 0, 0), chest=(-3, 0, 0), neck=(9, 0, 0), head=(18, 0, 0), hat={"p": (0, 0, -0.03), "r": (9, 0, 0)},     # schlagen schnell,
             pack=(2, 0, 0), od_body={"p": (0, 0, -0.07), "r": (-12, 0, 0)}, od_neck=(-8, 0, 0), od_head=(-8, 0, 0), mouth=0.03, beak=0.0, lid=0.65, olid=0.5)   # Odettes Flügel
    legs = add(both("thigh", (-36, 3, 0)), both("shin", (-8, 0, 0)), both("foot", (-62, 0, 0)),                                                    # stehen wie Flossen ab
               P(thigh_r=(11 * q, 0, 0), thigh_l=(-11 * q, 0, 0), shin_r=(-9 * swing(f, 4, -0.2), 0, 0), shin_l=(9 * swing(f, 4, -0.2), 0, 0)))
    return add(body, legs, both("arm", (-34, 18, 0)), both("fore", (4, 0, 0)), both("hand", (-8, 0, 0)), stretch(1.12), tail(lift=30),
               wave("tail", 6, f, 8, 4.0, axis=0, grow=1.25, step=0.12), wave("tail", 6, f, 8, 4.0, grow=1.25, step=0.12, phase=0.25), ears(back=30),
               wings(0.72, -6 + 5 * k, -12, 40), crest(44, 8 * k))


@clip("Launch", 10)
def launch(f):
    a, q = swing(f, 10), swing(f, 5)                        # aus der Kanone geschossen: Arme rudern, Beine strampeln, Odette segelt gelassen
    body = P(ik=0, hips=(10 + 3 * q, 0, 6 * a), spine=(8, 0, -4 * a), chest=(6, 0, -6 * a), neck=(-6, 0, 0), head=(-10 + 3 * q, 0, 5 * a),
             arm_r=(58 * a + 10, -72, 0), arm_l=(-58 * a + 10, 72, 0), fore_r=(30 + 20 * a, 0, 0), fore_l=(30 - 20 * a, 0, 0), hand_r=(-30 * swing(f, 10, 0.2), 0, 0),
             hand_l=(30 * swing(f, 10, 0.2), 0, 0), hat={"p": (0, -0.03, 0.10 + 0.02 * q), "r": (-16 + 5 * q, 0, 0)}, pack={"p": (0, 0, 0.03)},
             od_body={"p": (0, 0, 0.20 + 0.03 * q), "r": (12, 0, 0)}, od_neck=(8, 0, 0), od_head=(6, 0, 10 * a), mouth=1.0, beak=0.6, lid=0.0, olid=0.35)
    legs = add(both("thigh", (46, -10, -14)), both("foot", (20, 0, 0)), P(thigh_r=(34 * a, 0, 0), thigh_l=(-34 * a, 0, 0), shin_r=(-50 + 30 * swing(f, 10, 0.2), 0, 0),
                                                                          shin_l=(-50 - 30 * swing(f, 10, 0.2), 0, 0)))
    return add(body, legs, stretch(1.06), tail(lift=40, curl=4), wave("tail", 6, f, 5, 8.0, grow=1.3, step=0.14), ears(back=24 + 6 * q),
               wings(1.0, 28 + 8 * q, 12 * swing(f, 5, -0.2), 10), crest(34 + 8 * q, 12 * swing(f, 5, -0.3)))


SIT = add(P(hips={"p": (0, -0.10, -0.27), "r": (8, 0, 0)}, ik=1), foot("r", 0.24, 0, 46, 0.06, -22), foot("l", 0.22, 0, 40, -0.06, 22))     # auf dem Hosenboden, Beine von sich gestreckt
DEFEAT = Keyed([  # Niederlage (1,6 s): Der Schlag reißt ihn zurück, er taumelt, die Knie geben nach, er plumpst hin und sackt zusammen; Odette kippt über seinen Hut
    (0, P(ik=1, mouth=0.6)),
    (4, add(P(hips={"p": (0, -0.10, -0.04), "r": (16, 0, 0)}, spine=(10, 0, 0), chest=(8, 0, 0), neck=(6, 0, 0), head=(14, 0, 0), hat={"p": (0, -0.04, 0.22), "r": (-30, 0, 16)},
              od_body={"p": (0, 0, 0.22), "r": (14, 0, 10)}, od_head=(20, 0, 30), ik=1, mouth=1.0, beak=1.0, lid=0.0, olid=0.0), both("arm", (60, -52, 0)), both("fore", (20, 0, 0)),
            foot("r", 0.10, 0, 26), foot("l", 0.04, 0, 20), tail(lift=-20, curl=-8), ears(back=-20, up=10), wings(0.9, 40, 20), crest(-30, -20)), "snap"),
    (13, add(P(hips={"p": (-0.09, 0.06, -0.07), "r": (-10, 7, 10)}, spine=(-8, 6, 6), chest=(-6, 5, 4), neck=(4, 6, 0), head=(-8, 14, -14), arm_r=(24, -34, 0), arm_l=(-18, 58, 0),
               hat={"p": (0, 0, 0.04), "r": (6, 10, 0)}, od_body={"p": (0, 0, 0.05), "r": (-10, 10, 0)}, od_head=(-12, 12, 6), ik=1, mouth=0.7, beak=0.5, lid=0.55, olid=0.4),
             both("fore", (34, 0, 0)), foot("r", 0.02, 0, 0, -0.03), foot("l", 0.10, 0, 0, -0.05), tail(lift=10, side=-22), ears(up=-8), wings(0.5, 14), crest(10, 12)), "io"),
    (22, add(P(hips={"p": (0.10, -0.06, -0.08), "r": (9, -8, -12)}, spine=(7, -6, -6), chest=(5, -5, -4), neck=(-4, -6, 0), head=(10, -15, 16), arm_r=(-14, -60, 0), arm_l=(30, 30, 0),
               hat={"p": (0, 0, 0.03), "r": (-8, -10, 0)}, od_body={"p": (0, 0, 0.04), "r": (8, -12, 0)}, od_head=(10, -12, 44), ik=1, mouth=0.6, beak=0.4, lid=0.75, olid=0.6),
             both("fore", (30, 0, 0)), foot("r", -0.06, 0, 0, 0.05), foot("l", -0.01, 0, 0, 0.03), tail(lift=6, side=24), ears(up=-12), wings(0.5, 10), crest(-12, -10)), "io"),
    (29, add(P(hips={"p": (0.03, -0.04, -0.14), "r": (-4, 0, -4)}, spine=(-6, 0, 0), chest=(-4, 0, 0), head=(-4, 4, 0), hat={"p": (0, 0, 0.05)}, od_body={"p": (0, 0, 0.08)},
               ik=1, mouth=0.5, lid=0.85, olid=0.8), both("arm", (30, -40, 0)), both("fore", (20, 0, 0)), tail(lift=14), ears(up=-14), wings(0.6, 24)), "in"),
    (33, add(SIT, P(spine=(-8, 0, 0), chest=(-6, 0, 0), head=(8, 0, 0), hat={"p": (0, 0, -0.04), "r": (-8, 0, 0)}, od_body={"p": (0, 0, -0.08), "r": (-8, 0, 0)},
                    mouth=0.9, beak=0.8, lid=1.0), stretch(0.82), both("arm", (40, -46, 0)), both("fore", (10, 0, 0)), tail(lift=-6, curl=-6), ears(up=-18), wings(0.8, 34, 14),
             crest(-24, -16)), "in"),
    (37, add(SIT, P(hips={"p": (0, 0, 0.03)}, chest=(2, 0, 0), head=(-4, 0, 0), hat={"p": (0, 0, 0.04), "r": (6, 0, 0)}, od_body={"p": (0, 0, 0.05)}, mouth=0.6, lid=1.0),
             stretch(1.04), both("arm", (20, -24, 0)), tail(lift=12, curl=3), wings(0.5, 6), crest(12, 10)), "out"),
    (45, add(SIT, P(spine=(-13, 3, 0), chest=(-11, 3, 0), neck=(-10, 0, 0), head=(-22, 8, 6), hat={"r": (-5, 4, 0)}, od_body={"p": (0, 0, 0.02), "r": (-34, 0, 6)}, od_neck=(-20, 0, 0),
                    od_head=(-28, 0, 4), mouth=0.45, beak=0.35, lid=1.0), stretch(0.95), both("arm", (16, -10, 0)), both("fore", (18, 0, 0)), both("hand", (-24, 0, 0)),
             tail(lift=10, side=14), ears(up=-20, back=6), wings(0.55, -34, -22, -10), crest(-14, -10)), "io"),
    (52, add(SIT, P(spine=(-14, 3, 0), chest=(-12, 3, 0), neck=(-10, 0, 0), head=(-24, 8, 6), hat={"r": (-6, 4, 0)}, od_body={"p": (0, 0, 0.02), "r": (-36, 0, 6)}, od_neck=(-20, 0, 0),
                    od_head=(-30, 0, 4), mouth=0.4, beak=0.3, lid=1.0), stretch(0.95), both("arm", (16, -10, 0)), both("fore", (18, 0, 0)), both("hand", (-24, 0, 0)),
             tail(lift=10, side=14), ears(up=-20, back=6), wings(0.55, -36, -24, -10), crest(-16, -10)), "io")], lag=1.0)


@clip("Defeat", 52, loop=False)
def defeat(f):
    return DEFEAT.at(f)


RECOVER = Keyed([  # Aufrappeln nach dem Zurücksetzen (1,2 s): hockt benommen, schüttelt Kopf und Fell aus, hüpft auf die Füße
    (0, add(P(hips={"p": (0, -0.02, -0.20), "r": (-8, 0, 0)}, spine=(-14, 0, 0), chest=(-10, 0, 0), neck=(-4, 0, 0), head=(-10, 0, 0), od_body={"p": (0, 0, -0.05), "r": (-10, 0, 0)},
              od_head=(-10, 0, 10), ik=1, mouth=0.3, lid=1.0), stretch(0.9), both("arm", (24, -6, 0)), both("fore", (30, 0, 0)), tail(lift=-4), ears(up=-14), crest(-8))),
    (8, add(P(hips={"p": (0, -0.02, -0.17), "r": (-6, 0, 6)}, spine=(-10, 0, 8), chest=(-8, 0, 10), neck=(0, 0, 14), head=(-4, 8, 34), od_body={"r": (-6, 0, 12)}, od_head=(-4, 0, 52),
              ik=1, mouth=0.4, lid=0.8), stretch(0.93), both("arm", (20, -24, 0)), both("fore", (30, 0, 0)), tail(lift=6, side=-20), ears(up=-6), wings(0.4, 20), crest(6, 12)), "io"),
    (12, add(P(hips={"p": (0, -0.02, -0.16), "r": (-6, 0, -6)}, spine=(-9, 0, -8), chest=(-7, 0, -10), neck=(0, 0, -14), head=(-4, -8, -34), od_body={"r": (-6, 0, -12)},
               od_head=(-4, 0, -24), ik=1, mouth=0.4, lid=0.8), stretch(0.94), both("arm", (20, -30, 0)), both("fore", (30, 0, 0)), tail(lift=8, side=22), ears(up=-2), wings(0.4, 26),
             crest(-6, -12)), "io"),
    (16, add(P(hips={"p": (0, -0.01, -0.14), "r": (-4, 0, 5)}, spine=(-7, 0, 6), chest=(-5, 0, 8), neck=(0, 0, 10), head=(-2, 6, 26), od_body={"r": (-4, 0, 8)}, od_head=(0, 0, 44),
               ik=1, mouth=0.35, lid=0.5), stretch(0.96), both("arm", (16, -22, 0)), both("fore", (26, 0, 0)), tail(lift=8, side=-16), wings(0.3, 14), crest(4, 8)), "io"),
    (21, add(P(hips={"p": (0, 0, -0.16), "r": (-6, 0, 0)}, spine=(-8, 0, 0), chest=(-4, 0, 0), head=(6, 0, 0), ik=1, mouth=0.3, lid=0.0), stretch(0.9), both("arm", (-16, -14, 0)),
             both("fore", (34, 0, 0)), tail(lift=-6), ears(up=4)), "io"),
    (26, add(P(hips={"p": (0, 0, 0.10)}, chest=(4, 0, 0), head=(2, 0, 0), hat={"p": (0, 0, 0.03)}, od_body={"p": (0, 0, 0.10)}, ik=0.0, mouth=0.8, beak=0.4), stretch(1.08),
             both("thigh", (20, -6, 0)), both("shin", (-34, 0, 0)), both("arm", (10, -60, 0)), tail(lift=24, curl=5), ears(up=12), wings(0.7, 30, 12), crest(-14, -8)), "out"),
    (31, add(P(hips={"p": (0, 0, -0.06)}, ik=1, mouth=0.5), stretch(0.95), both("arm", (6, -20, 0)), tail(lift=-4), wings(0.3, -6)), "in"),
    (36, P(ik=1, mouth=0.3), "io")], lag=0.9)


@clip("Recover", 36, loop=False)
def recover(f):
    shake = pulse(f, 11, 5.0) * swing(f, 4)                 # Ohren und Schweifspitze schlackern beim Kopfschütteln nach
    return add(RECOVER.at(f), P(ear_r=(0, 0, 26 * shake), ear_l=(0, 0, 26 * shake), tail6=(0, 0, 30 * shake), od_body={"r": (0, 0, 8 * shake)}))


LEGS = ("hips.p", "thigh", "shin", "foot", "ik", "tail", "spine.s", "neck.s", "pack.s")      # läuft beim Tragen unverändert weiter


def carried(pose, sway, wobble=0.0):
    """Oberkörper fürs Tragen über eine Bewegung legen: Marlo balanciert den Gegenstand auf dem Hut und stützt ihn mit beiden Händen; Rumpf
    und Kopf bleiben aufrecht und ruhig (sie gleichen die Neigung des Beckens aus), Odette hält von hinten mit den Flügeln dagegen."""
    lean = np.asarray(pose.get("hips.r", np.zeros(3)), float) * np.array((0.55, 1.0, 0.55))      # im Lauf nur halb so weit vorbeugen
    out = {c: v for c, v in pose.items() if c.startswith(LEGS)} | {"hips.r": lean}
    top = add(P(spine=-0.6 * lean, chest=-0.4 * lean + np.array((0, 3 * sway, 0)), neck=(0, -2 * sway, 0), head=(2, -2 * sway, 0), hat=(0, 0, 0),
                arm_r=(6, -100 + 7 * sway + 5 * wobble, 0), arm_l=(6, 100 + 7 * sway - 5 * wobble, 0), fore_r=(0, -34 - 6 * wobble, 0), fore_l=(0, 34 - 6 * wobble, 0),
                od_body={"p": (0, 0, 0.14), "r": (8, 4 * sway, 0)}, od_neck=(10, 0, 0), od_head=(16, 0, 10 * sway), mouth=0.5, beak=0.25), both("hand", (24, 0, 0)),
              wings(0.9, 62 + 5 * wobble, 18, -26), crest(-12, 6 * sway), ears(up=4))
    return out | top


@clip("CarryIdle", 120)
def carry_idle(f):
    slip = pulse(f, 70, 7.0) * swing(f, 10)                 # ab und zu rutscht die Last: schneller Ausgleichsschritt mit dem ganzen Körper
    sway = swing(f, 120) + 1.4 * slip
    base = add(P(hips={"p": (0.045 * sway, 0, -0.03 - 0.015 * abs(slip)), "r": (0, -4 * sway, 0)}, ik=1), tail(lift=6, side=-14 * sway),
               wave("tail", 6, f, 60, 4.0, grow=1.3, step=0.13))
    return carried(base, sway, slip)


@clip("CarryWalk", 24)
def carry_walk(f):
    return carried(walk(f), swing(f, 24, 0.06), swing(f, 12, 0.2))


@clip("CarryRun", 12)
def carry_run(f):
    return carried(run(f), swing(f, 12, 0.04), swing(f, 6, 0.2))
