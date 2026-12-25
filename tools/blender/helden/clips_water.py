"""Schwimmen, Tauchen, Klettern, Rutschen, Seilbahn: lange, fließende Bewegungen. Der Otter schwimmt mit dem ganzen Körper, der Schweif treibt an."""
from anims import clip
from motion import P, add, both, bounce, swing, wave
from parts import crest, ears, stretch, tail, tuck, wings


@clip("Swim", 24)
def swim(f):
    a, q = swing(f, 24), swing(f, 12)                       # Paddeln an der Oberfläche: Körper schräg nach vorn, Kopf über Wasser, Odette will trocken bleiben
    body = P(ik=0, hips={"p": (0, 0, 0.03 * q), "r": (-38, 0, 8 * a)}, spine=(-6, 0, -6 * a), chest=(-4, 5 * a, -8 * a), neck=(22, 0, 0), head=(30 + 3 * q, -4 * a, 4 * a),
             arm_r=(62 + 40 * a, -18, 0), arm_l=(62 - 40 * a, 18, 0), fore_r=(34 - 30 * a, 0, 10), fore_l=(34 + 30 * a, 0, -10), hand_r=(-30 * swing(f, 24, 0.2), 0, 0),
             hand_l=(30 * swing(f, 24, 0.2), 0, 0), thigh_r=(-14 - 30 * a, -8, 0), thigh_l=(-14 + 30 * a, 8, 0), shin_r=(-34 + 22 * swing(f, 24, 0.15), 0, 0),
             shin_l=(-34 - 22 * swing(f, 24, 0.15), 0, 0), foot_r=(-30 - 22 * a, 0, 0), foot_l=(-30 + 22 * a, 0, 0), hat=(-4, 0, 0),
             od_body={"p": (0, 0, 0.13), "r": (30, -4 * a, 0)}, od_neck=(6, 0, 0), od_head=(-4, 5 * a, 28 - 16 * swing(f, 24, 0.3)), mouth=0.5 + 0.2 * q, beak=0.25)
    return add(body, tail(lift=34), wave("tail", 6, f, 24, 13.0, grow=1.22, step=0.13), ears(back=8), wings(0.42, 26 + 12 * q, 10 * swing(f, 12, -0.2)), crest(-10 + 5 * q))


@clip("Dive", 24)
def dive(f):
    k = lambda shift: swing(f, 24, -shift)                  # eine Welle läuft vom Kopf durch Rumpf und Beine bis in den Schweif (Delfinschlag)
    body = P(ik=0, hips=(9 * k(0.16), 0, 0), spine=(11 * k(0.08), 0, 0), chest=(-9 * k(0), 0, 0), neck=(-6 * k(-0.05) + 8, 0, 0), head=(8 * k(-0.1) + 12, 0, 0),
             hat={"p": (0, 0, -0.02), "r": (6, 0, 0)}, pack=(3 * k(0.1), 0, 0), od_body={"p": (0, 0, -0.07), "r": (-14 + 4 * k(0.1), 0, 0)}, od_neck=(-10, 0, 0),
             od_head=(-14, 0, 10), mouth=0.04, beak=0.0, lid=0.3)
    legs = add(both("thigh", (-34 + 16 * k(0.24), -4, 0)), both("shin", (-16 - 16 * k(0.34), 0, 0)), both("foot", (-56 + 14 * k(0.42), 0, 0)))
    arms = add(both("arm", (-38 + 8 * k(0.1), 22, 0)), both("fore", (6, 0, 0)), both("hand", (-10 + 14 * k(0.2), 0, 0)))
    return add(body, legs, arms, stretch(1.04 + 0.03 * k(0.05)), tail(lift=30), wave("tail", 6, f, 24, 11.0, axis=0, grow=1.22, step=0.1, phase=-0.42), ears(back=26), crest(40 + 8 * k(0.3)))


@clip("Climb", 20)
def climb(f):
    a = swing(f, 20)                                        # +1: rechter Arm greift nach oben, linkes Bein schiebt nach
    body = P(ik=0, hips={"p": (0.03 * a, 0, 0.03 * bounce(f, 10)), "r": (0, -7 * a, 9 * a)}, spine=(4, 7 * a, -6 * a), chest=(6, 6 * a, -8 * a), neck=(8, 0, 0),
             head=(14, -5 * a, 8 * swing(f, 20, 0.1)), arm_r=(86 + 26 * a, -34 - 10 * a, 0), arm_l=(86 - 26 * a, 34 - 10 * a, 0), fore_r=(34 - 26 * a, 0, 14), fore_l=(34 + 26 * a, 0, -14),
             hand_r=(30 - 20 * a, 0, 0), hand_l=(30 + 20 * a, 0, 0), thigh_r=(70 - 26 * a, -34, 0), thigh_l=(70 + 26 * a, 34, 0), shin_r=(-92 + 24 * a, 0, 0), shin_l=(-92 - 24 * a, 0, 0),
             foot_r=(20, 0, -20), foot_l=(20, 0, 20), od_body={"p": (0, 0, 0.05), "r": (4, -5 * a, 0)}, od_head=(14, 6 * a, 28 - 12 * a), mouth=0.35, beak=0.1)
    return add(body, tail(lift=-34, curl=-3), wave("tail", 6, f, 20, 8.0, grow=1.25, step=0.13, phase=0.5), ears(up=6), crest(10, 6 * a))


@clip("Slide", 16)
def slide(f):
    a, q = swing(f, 16), swing(f, 8)                        # auf dem Hosenboden: Beine voraus, Arme rudern, alles flattert im Fahrtwind
    body = P(ik=0, hips={"p": (0, 0, -0.10 + 0.012 * q), "r": (30, 0, 4 * a)}, spine=(-8, 0, -4 * a), chest=(-10, 0, -6 * a), neck=(-10, 0, 0), head=(-12 + 3 * q, 0, 5 * a),
             arm_r=(14 * a, -84 + 14 * a, 0), arm_l=(-14 * a, 84 + 14 * a, 0), fore_r=(24, 0, 0), fore_l=(24, 0, 0), hand_r=(26 * swing(f, 8, 0.2), 0, 0), hand_l=(-26 * swing(f, 8, 0.2), 0, 0),
             thigh_r=(76 + 8 * a, -12, 0), thigh_l=(76 - 8 * a, 12, 0), shin_r=(-16 - 10 * a, 0, 0), shin_l=(-16 + 10 * a, 0, 0), foot_r=(24 + 14 * q, 0, 0), foot_l=(24 - 14 * q, 0, 0),
             hat={"p": (0, 0, 0.03 + 0.012 * q), "r": (10 + 5 * q, 0, 0)}, od_body={"p": (0, 0, 0.08), "r": (-22, 6 * a, 0)}, od_head=(6, 0, 12), mouth=1.0, beak=0.7)
    return add(body, tail(lift=18, curl=4), wave("tail", 6, f, 8, 6.0, grow=1.3, step=0.15), ears(back=24 + 8 * q), wings(0.9, 14 + 12 * q, 10 * swing(f, 8, -0.2), 16), crest(30 + 8 * q, 10 * swing(f, 8, -0.3)))


@clip("Hang", 24)
def hang(f):
    k = lambda shift: swing(f, 24, -shift)                  # an der Seilbahn: an den Händen hängen, der Körper pendelt nach, die Beine strampeln
    body = P(ik=0, hips=(-13 * k(0.08), 0, 5 * k(0.3)), spine=(-7 * k(0.03), 0, 0), chest=(5 * k(0), 0, 0), neck=(4, 0, 0), head=(8 + 4 * k(-0.05), 0, 0),
             arm_r=(14 - 6 * k(0), -97, 0), arm_l=(14 - 6 * k(0), 97, 0), fore_r=(0, -24, 0), fore_l=(0, 24, 0), hand_r=(40, 0, 0), hand_l=(40, 0, 0),
             hat={"p": (0, 0, 0.02), "r": (8 + 4 * k(0.2), 0, 0)}, od_body={"p": (0, 0, 0.12), "r": (-10 + 6 * k(0.15), 0, 0)}, od_head=(4, 0, 12), mouth=0.95, beak=0.6)
    return add(body, tuck(0.3, 10, kick=24 * swing(f, 12)), stretch(1.08), tail(lift=-8 + 16 * k(0.2), curl=2), wave("tail", 6, f, 12, 6.0, grow=1.3, step=0.14),
               ears(back=20 + 6 * swing(f, 12)), wings(0.8, 18 + 22 * swing(f, 8), 12 * swing(f, 8, -0.2), 14), crest(24 + 8 * swing(f, 12, -0.2)))
