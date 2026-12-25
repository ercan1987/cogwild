"""Schwimmen, Tauchen, Klettern, Rutschen, Seilbahn: lange, fließende Bewegungen. Der Otter schwimmt mit dem ganzen Körper, der Schweif treibt an."""
from anims import clip
from motion import P, add, both, bounce, swing, wave
from parts import crest, ears, grip, stretch, tail, tuck, wings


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


@clip("SwimIdle", 48)
def swim_idle(f):
    a, q = swing(f, 48), swing(f, 24)                       # Wasser treten: fast aufrecht, Arme rudern seitlich, Beine schlagen wie ein Frosch
    body = P(ik=0, hips={"p": (0, 0, 0.035 * q), "r": (-12, 0, 5 * a)}, spine=(-3, 0, -4 * a), chest=(-2, 3 * a, -4 * a), neck=(6, 0, 0), head=(9 + 2 * q, -3 * a, 16 * swing(f, 48, 0.15)),
             arm_r=(24 * q, -52 + 10 * swing(f, 24, 0.25), 0), arm_l=(24 * q, 52 - 10 * swing(f, 24, 0.25), 0), fore_r=(30 - 18 * q, 0, 0), fore_l=(30 - 18 * q, 0, 0),
             hand_r=(-22 * swing(f, 24, 0.2), 0, 0), hand_l=(-22 * swing(f, 24, 0.2), 0, 0), od_body={"p": (0, 0, 0.08), "r": (10, -4 * a, 0)},
             od_head=(-4, 5 * a, 28 - 26 * swing(f, 48, 0.4)), mouth=0.4 + 0.12 * q, beak=0.15)
    return add(body, tuck(0.42 + 0.14 * q, 34, 60), tail(lift=-24), wave("tail", 6, f, 48, 9.0, grow=1.22, step=0.13), ears(up=4), wings(0.3, 10 + 8 * q), crest(-4 + 4 * q))


@clip("DiveIdle", 48)
def dive_idle(f):
    a, q = swing(f, 48), swing(f, 24)                       # schweben unter Wasser: alles treibt langsam, Arme und Beine pendeln aus
    body = P(ik=0, hips={"p": (0, 0, 0.03 * a), "r": (4 * a, 0, 3 * swing(f, 48, 0.2))}, spine=(4 * swing(f, 48, -0.08), 0, 0), chest=(-3 * a, 0, 0), neck=(4, 0, 0),
             head=(8 + 3 * swing(f, 48, -0.2), 0, 12 * swing(f, 48, 0.3)), arm_r=(12 + 8 * q, -34 + 8 * a, 0), arm_l=(12 + 8 * q, 34 - 8 * a, 0), fore_r=(22, 0, 0), fore_l=(22, 0, 0),
             hand_r=(14 * swing(f, 24, 0.3), 0, 0), hand_l=(14 * swing(f, 24, 0.3), 0, 0), hat={"p": (0, 0, 0.03 + 0.01 * q), "r": (4 * a, 0, 0)},
             od_body={"p": (0, 0, -0.04), "r": (-8, 0, 0)}, od_head=(-8, 0, 16), mouth=0.04, lid=0.2)
    return add(body, tuck(0.24, 20, 40, kick=8 * q), stretch(1.03), tail(lift=6), wave("tail", 6, f, 48, 7.0, axis=0, grow=1.22, step=0.1), wave("tail", 6, f, 48, 4.0, grow=1.2, phase=0.3),
               ears(back=10), crest(26 + 6 * swing(f, 24, 0.3), 8 * swing(f, 24)))


def cling(f, reach, look):
    """Am Stamm hängen: Bauch dicht dran, Knie nach außen wie ein Frosch, Hände greifen den Stamm (reach = +1: rechte Hand oben)."""
    body = P(ik=0, ik_arm=1, hips={"p": (0.03 * reach, 0.24, 0), "r": (-4, -6 * reach, 8 * reach)}, spine=(8, 6 * reach, -5 * reach), chest=(8, 5 * reach, -6 * reach),
             neck=(6, 0, 0), head=(12, -4 * reach, look), thigh_r=(72 - 24 * reach, -10, -34), thigh_l=(72 + 24 * reach, 10, 34), shin_r=(-96 + 22 * reach, 0, 0),
             shin_l=(-96 - 22 * reach, 0, 0), foot_r=(22, 0, -24), foot_l=(22, 0, 24), hand_r=(46, 0, 0), hand_l=(46, 0, 0))
    return add(body, grip("r", 0.13, 0.66, 1.42 + 0.20 * reach), grip("l", 0.13, 0.66, 1.42 - 0.20 * reach))


@clip("Climb", 20)
def climb(f):
    a = swing(f, 20)                                        # +1: rechte Hand greift oben, linkes Bein schiebt nach
    lift = abs(swing(f, 20, 0.25))                          # zwischen zwei Griffen löst sich die wandernde Hand kurz vom Stamm
    free = P(ik_hand_r={"p": (0, -0.10 * lift * (a < 0), 0)}, ik_hand_l={"p": (0, -0.10 * lift * (a > 0), 0)}, hips={"p": (0, 0, 0.035 * bounce(f, 10))},
             od_body={"p": (0, 0, 0.05), "r": (4, -5 * a, 0)}, od_head=(14, 6 * a, 28 - 12 * a), mouth=0.35, beak=0.1)
    return add(cling(f, a, 8 * swing(f, 20, 0.1)), free, tail(lift=-34, curl=-3), wave("tail", 6, f, 20, 8.0, grow=1.25, step=0.13, phase=0.5), ears(up=6), crest(10, 6 * a))


@clip("ClimbIdle", 60)
def climb_idle(f):
    look = 26 * swing(f, 60) + 0 * f                        # festhalten und sich umsehen; Odette schaut besorgt nach unten
    extra = P(hips={"p": (0.015 * swing(f, 60), 0, 0.012 * swing(f, 30))}, head=(-6 * swing(f, 60, 0.25), 0, 0), od_body={"p": (0, 0, 0.06), "r": (-8, 6 * swing(f, 60, 0.3), 0)},
              od_neck=(-12, 0, 0), od_head=(-16 + 5 * swing(f, 30), 0, 28 - 30 * swing(f, 60, 0.4)), mouth=0.3, beak=0.15)
    return add(cling(f, 0.35, look), extra, tail(lift=-36, curl=-3), wave("tail", 6, f, 60, 6.0, grow=1.25, step=0.13), ears(up=8 + 4 * swing(f, 30)), crest(6, 5 * swing(f, 30)))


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
    k = lambda shift: swing(f, 24, -shift)                  # Seilbahn: Marlos Arme reichen nicht über den Kopf, also packt Odette das Seil mit beiden
    odette = add(P(od_body={"p": (0, 0.10, 0.78), "r": (-8 + 4 * k(0.1), 0, 0)}, od_neck=(10, 0, 0), od_head=(16, 0, 4), beak=0.8),    # Flügeln und trägt ihn am Rucksack
                 wings(1.0, 78 + 3 * swing(f, 8), 12, -6), crest(30 + 8 * swing(f, 12, -0.2), 10 * swing(f, 12, -0.4)))
    body = P(ik=0, hips=(-14 * k(0.08), 0, 6 * k(0.3)), spine=(-7 * k(0.03), 0, 0), chest=(6 * k(0) + 6, 0, 0), neck=(-4, 0, 0), head=(-6 + 4 * k(-0.05), 0, 6 * k(0.2)),
             arm_r=(18 * k(0.15), -46 + 10 * swing(f, 12), 0), arm_l=(-18 * k(0.15), 46 + 10 * swing(f, 12, 0.5), 0), fore_r=(24 + 14 * k(0.25), 0, 0), fore_l=(24 - 14 * k(0.25), 0, 0),
             hand_r=(20 * k(0.35), 0, 0), hand_l=(-20 * k(0.35), 0, 0), pack={"p": (0, 0, 0.04)}, hat={"p": (0, 0, 0.02), "r": (8 + 4 * k(0.2), 0, 0)}, mouth=0.95)
    return add(body, odette, tuck(0.3, 12, kick=26 * swing(f, 12)), stretch(1.10), tail(lift=-10 + 18 * k(0.2), curl=2), wave("tail", 6, f, 12, 6.0, grow=1.3, step=0.14),
               ears(back=20 + 6 * swing(f, 12)))
