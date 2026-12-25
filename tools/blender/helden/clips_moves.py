"""Aktionen: Krallenhieb, Rolle, Ramm-Faust, Aufprall nach dem Stampfer, Jubel. Jede hat Ausholen, Schlag und Nachschwingen."""
from anims import clip
from motion import Keyed, P, add, both, bounce, mirrored, pulse, retimed, swing, wave
from parts import breath, crest, ears, foot, stretch, tail, tuck, wings

CLAW = Keyed([    # Krallenhieb (0,35 s): ausholen nach hinten rechts, quer durchziehen mit Ausfallschritt, überschwingen, fangen
    (0, P(ik=1, mouth=0.4)),
    (2, add(P(hips={"p": (0, -0.05, -0.07), "r": (4, 0, -8)}, spine=(4, 0, -14), chest=(4, 6, -24), neck=(0, 0, 16), head=(0, 0, 22), arm_r=(-56, -62, 0), fore_r=(74, 0, 0),
              hand_r=(-28, 0, 0), arm_l=(44, 12, 0), fore_l=(50, 0, 0), od_body={"p": (0, 0, -0.06), "r": (0, 10, 0)}, ik=1, mouth=0.2, lid=0.3),
            foot("r", -0.08, 0, -18), tail(lift=6, side=-26), ears(back=14), crest(24)), "out"),
    (5, add(P(hips={"p": (0, 0.11, -0.09), "r": (-10, 0, 8)}, spine=(-8, 0, 14), chest=(-8, -8, 26), neck=(0, 0, -16), head=(4, 0, -22), arm_r=(88, 22, 34), fore_r=(8, 0, 0),
              hand_r=(30, 0, 0), arm_l=(-54, 32, 0), fore_l=(24, 0, 0), od_body={"p": (0, 0, 0.03), "r": (-12, -14, 0)}, od_head=(-10, 0, 10), ik=1, mouth=1.0, beak=0.9),
            foot("r", 0.17, 0, 10), foot("l", -0.06, 0, -22), tail(lift=14, side=34), ears(back=-8), wings(0.4, 24, 10), crest(-24, -16)), "snap"),
    (7, add(P(hips={"p": (0, 0.12, -0.08), "r": (-8, 0, 10)}, spine=(-6, 0, 16), chest=(-6, -10, 32), neck=(0, 0, -20), head=(4, 0, -28), arm_r=(62, 44, 52), fore_r=(34, 0, 0),
              arm_l=(-48, 38, 0), fore_l=(30, 0, 0), od_body={"r": (-6, -8, 0)}, ik=1, mouth=0.9, beak=0.5),
            foot("r", 0.17, 0, 0), foot("l", -0.06, 0, -26), tail(lift=10, side=22), wings(0.3, 6), crest(8, 14)), "out"),
    (11, add(P(hips={"p": (0, 0.05, -0.03), "r": (-3, 0, 5)}, spine=(-2, 0, 6), chest=(-2, -3, 12), head=(0, 0, -6), arm_r=(22, 10, 12), fore_r=(30, 0, 0), arm_l=(-10, 10, 0),
               ik=1, mouth=0.5), foot("r", 0.08, 0, 0), foot("l", -0.02, 0, -6), tail(side=-8)), "io")], lag=0.7)


HIT_NEW = (0, 5, 8, 12, 17)      # Zeitleiste der Hiebe in der Schlagfolge (0,57 s): 5 Bilder ausholen, 3 zuschlagen, 4 nachhalten, 5 fangen


@clip("Claw", 17, loop=False)
def claw(f):
    return CLAW.at(retimed(f, HIT_NEW, (0, 2, 5, 7, 11)))


@clip("ClawL", 17, loop=False)
def claw_l(f):
    """Zweiter Hieb der Schlagfolge: derselbe Prankenhieb mit der linken Hand."""
    return mirrored(CLAW.at(retimed(f, HIT_NEW, (0, 2, 5, 7, 11))))


KICK = Keyed([    # Tritt (0,33 s, Treffer bei 0,13 s): Knie hoch, das Bein schnellt gestreckt nach vorn, Oberkörper lehnt zurück, absetzen
    (0, P(ik=0, mouth=0.3)),
    (2, add(P(ik=0, hips={"p": (0, -0.04, 0.0), "r": (6, 0, 6)}, spine=(8, 0, 4), chest=(6, 0, 6), head=(-6, 0, -6), thigh_r=(78, 0, -8), shin_r=(-100, 0, 0), thigh_l=(-4, 0, 4),
              shin_l=(-8, 0, 0), mouth=0.2, lid=0.5), both("arm", (20, -52, 0)), both("fore", (40, 0, 0)), tail(lift=-10), ears(back=16)), "out"),
    (4, add(P(ik=0, hips={"p": (0, 0.10, 0.02), "r": (14, 0, 8)}, spine=(14, 0, 4), chest=(10, 0, 6), neck=(-8, 0, 0), head=(-12, 0, -6), thigh_r=(96, 0, -4), shin_r=(-4, 0, 0),
              foot_r=(-24, 0, 0), thigh_l=(-12, 0, 4), shin_l=(-6, 0, 0), od_body={"p": (0, 0, 0.03), "r": (-10, 0, 0)}, mouth=1.0, beak=0.8),
            both("arm", (-30, -40, 0)), both("fore", (30, 0, 0)), tail(lift=24), ears(back=-8), crest(-20)), "snap"),
    (6, add(P(ik=0, hips={"p": (0, 0.10, 0.02), "r": (12, 0, 8)}, spine=(12, 0, 4), chest=(8, 0, 6), head=(-10, 0, -6), thigh_r=(90, 0, -4), shin_r=(-10, 0, 0), foot_r=(-16, 0, 0),
              thigh_l=(-10, 0, 4), mouth=0.8), both("arm", (-24, -36, 0)), both("fore", (34, 0, 0)), tail(lift=18)), "out"),
    (10, add(P(ik=0, thigh_r=(14, 0, 0), shin_r=(-18, 0, 0), mouth=0.4), tail(lift=4)), "io")], lag=0.7)


@clip("Kick", 17, loop=False)
def kick(f):
    return KICK.at(retimed(f, HIT_NEW, (0, 2, 4, 6, 10)))


@clip("Roll", 8)
def roll(f):
    k = swing(f, 8)
    body = P(spine=(-26, 0, 0), chest=(-26, 0, 0), neck=(-16, 0, 0), head=(-28, 0, 0), od_body={"p": (0, 0, -0.14), "r": (-30, 0, 0)}, od_head=(-28, 0, 8), hat={"p": (0, 0, -0.02)},
             mouth=0.12, lid=0.7)
    return add(body, tuck(1.05, 5, 120), stretch(0.88 + 0.025 * k), both("arm", (66, 24, 0)), both("fore", (86, 0, 30)), tail(lift=-36, curl=-30 - 3 * k), ears(back=22), crest(44))


RAM = Keyed([     # Ramm-Faust (0,45 s, Treffer bei 0,18 s): tief ausholen, mit dem ganzen Körper nach vorn in die Faust werfen, abfangen
    (0, P(ik=1, mouth=0.3)),
    (3, add(P(hips={"p": (0, -0.10, -0.15), "r": (8, 0, -8)}, spine=(8, 0, -14), chest=(8, 8, -26), neck=(-6, 0, 18), head=(-6, 0, 26), arm_r=(-70, -44, 0), fore_r=(96, 0, 0),
              hand_r=(40, 0, 0), arm_l=(50, 20, 0), fore_l=(40, 0, 0), od_body={"p": (0, 0, -0.08)}, ik=1, mouth=0.1, lid=0.45),
            stretch(0.88), foot("r", -0.12, 0, -24), foot("l", 0.06, 0, 0), tail(lift=-6, side=-22), ears(back=18), crest(30)), "out"),
    (6, add(P(hips={"p": (0, 0.16, -0.06), "r": (-24, 0, 10)}, spine=(-12, 0, 12), chest=(-10, -6, 22), neck=(10, 0, -18), head=(18, 0, -22), arm_r=(96, 26, 10), fore_r=(4, 0, 0),
              hand_r=(50, 0, 0), arm_l=(-64, 34, 0), fore_l=(30, 0, 0), od_body={"p": (0, 0, 0.05), "r": (-18, -10, 0)}, od_head=(-10, 0, 12), ik=1, mouth=1.0, beak=1.0),
            stretch(1.12), foot("r", 0.19, 0, 14), foot("l", -0.10, 0, -34), tail(lift=26, side=30, curl=4), ears(back=-12), wings(0.5, 30, 12), crest(-30, -20)), "snap"),
    (9, add(P(hips={"p": (0, 0.17, -0.08), "r": (-18, 0, 12)}, spine=(-8, 0, 14), chest=(-8, -8, 26), neck=(8, 0, -20), head=(14, 0, -26), arm_r=(84, 34, 22), fore_r=(14, 0, 0),
              hand_r=(40, 0, 0), arm_l=(-58, 38, 0), fore_l=(34, 0, 0), od_body={"r": (-8, -6, 0)}, ik=1, mouth=0.9, beak=0.5),
            stretch(1.02), foot("r", 0.19, 0, 0), foot("l", -0.10, 0, -30), tail(lift=16, side=18), wings(0.3, 4), crest(10, 14)), "out"),
    (14, add(P(hips={"p": (0, 0.06, -0.03), "r": (-4, 0, 6)}, spine=(-2, 0, 6), chest=(-2, -2, 10), head=(2, 0, -6), arm_r=(26, 8, 6), fore_r=(34, 0, 0), arm_l=(-12, 10, 0),
               ik=1, mouth=0.5), foot("r", 0.09, 0, 0), foot("l", -0.04, 0, -8)), "io")], lag=0.7)


@clip("Ram", 14, loop=False)
def ram(f):
    return RAM.at(f)


@clip("Punch", 24, loop=False)
def punch(f):
    """Vierter Hieb der Schlagfolge: die Ramm-Faust mit langem Ausholen (0,27 s) und langem Nachhalten – der schwere Schlussschlag."""
    return RAM.at(retimed(f, (0, 8, 12, 17, 24), (0, 3, 6, 9, 14)))


POUND_LAND = Keyed([   # Aufprall nach dem Stampfer: tief zusammengestaucht, Fäuste in den Boden gerammt, kurz so verharren (Wucht), Odette hüpft
    (0, add(P(hips={"p": (0, 0, -0.28), "r": (-12, 0, 0)}, spine=(-20, 0, 0), chest=(-14, 0, 0), neck=(12, 0, 0), head=(20, 0, 0), hat={"p": (0, 0, -0.08), "r": (-15, 0, 0)},
              od_body={"p": (0, 0, -0.14)}, ik=1, mouth=0.9, lid=0.7), stretch(0.68), both("arm", (30, -36, 0)), both("fore", (24, 0, 0)), foot("r", x=0.11, rz=-24),
            foot("l", x=-0.11, rz=24), tail(lift=-18, curl=-5), ears(up=-22), wings(0.6, 30), crest(-34, -14))),
    (4, add(P(hips={"p": (0, 0, -0.25), "r": (-11, 0, 0)}, spine=(-18, 0, 0), chest=(-13, 0, 0), neck=(11, 0, 0), head=(18, 0, 0), hat={"p": (0, 0, -0.05), "r": (-12, 0, 0)},
              od_body={"p": (0, 0, -0.10)}, ik=1, mouth=0.8, lid=0.6), stretch(0.74), both("arm", (30, -32, 0)), both("fore", (22, 0, 0)), foot("r", x=0.10, rz=-22),
            foot("l", x=-0.10, rz=22), tail(lift=-14, curl=-4), ears(up=-18), wings(0.6, 30), crest(-30, -14)), "io"),
    (7, add(P(hips={"p": (0, 0, -0.20), "r": (-8, 0, 0)}, spine=(-12, 0, 0), chest=(-8, 0, 0), neck=(8, 0, 0), head=(10, 0, 0), hat={"p": (0, 0, 0.05), "r": (6, 0, 0)},
              od_body={"p": (0, 0, 0.26), "r": (6, 0, 0)}, ik=1, mouth=0.6, beak=0.8, lid=0.2), stretch(0.86), both("arm", (24, -24, 0)), foot("r", x=0.06, rz=-14),
            foot("l", x=-0.06, rz=14), tail(lift=20, curl=6), ears(up=10), wings(0.9, 44, 10), crest(20, 14)), "out"),
    (10, add(P(hips={"p": (0, 0, -0.06)}, chest=(2, 0, 0), od_body={"p": (0, 0, 0.04)}, ik=1, mouth=0.4), stretch(1.05), both("arm", (4, -14, 0)), foot("r", x=0.03), foot("l", x=-0.03),
             tail(lift=6), wings(0.3, -8)), "io"),
    (13, P(ik=1), "io")])


@clip("PoundLand", 13, loop=False)
def pound_land(f):
    return POUND_LAND.at(f)


CHEER = Keyed([   # Jubel (2,4 s): in die Knie, Luftsprung mit hochgerissenen Armen, landen, Siegerpose mit gereckter Faust, ausklingen
    (0, P(ik=1, mouth=0.4)),
    (5, add(P(hips={"p": (0, 0, -0.18), "r": (-8, 0, 0)}, spine=(-12, 0, 0), chest=(-8, 0, 0), head=(14, 0, 0), od_body={"p": (0, 0, -0.07)}, ik=1, mouth=0.2, lid=0.2), stretch(0.86),
            both("arm", (-30, 6, 0)), both("fore", (40, 0, 0)), tail(lift=-10), ears(up=-10)), "out"),
    (10, add(P(hips={"p": (0, 0, 0.50)}, spine=(5, 0, 0), chest=(6, 0, 0), head=(4, 0, 0), hat={"p": (0, 0, 0.03)}, od_body={"p": (0, 0, 0.30)}, mouth=1.0, beak=0.9, lid=1.0),
             tuck(0.75, 22), stretch(1.14), both("arm", (10, -96, 0)), both("fore", (0, -20, 0)), both("hand", (30, 0, 0)), tail(lift=30, curl=8), ears(up=16), wings(1.0, 50, 20),
             crest(-20, -10)), "snap"),
    (15, add(P(hips={"p": (0, 0, 0.44)}, spine=(4, 0, 0), chest=(5, 0, 0), head=(0, 0, 0), hat={"p": (0, 0, 0.07)}, od_body={"p": (0, 0, 0.40)}, mouth=1.0, beak=0.9, lid=1.0),
             tuck(0.55, 24), stretch(1.06), both("arm", (0, -90, 0)), both("fore", (0, -30, 0)), tail(lift=44, curl=10), ears(up=18), wings(1.0, -20, -14), crest(10, 14)), "io"),
    (19, add(P(hips={"p": (0, 0, -0.17), "r": (-6, 0, 0)}, spine=(-10, 0, 0), chest=(-6, 0, 0), head=(8, 0, 0), hat={"p": (0, 0, -0.03)}, od_body={"p": (0, 0, 0.02)}, ik=1, mouth=0.7, lid=0.6),
             stretch(0.85), both("arm", (10, -40, 0)), tail(lift=-12), ears(up=-12), wings(0.6, 30)), "in"),
    (25, add(P(hips={"p": (0.05, 0, -0.02), "r": (0, -5, -8)}, spine=(4, 4, -8), chest=(6, 4, -10), neck=(0, 0, 8), head=(0, 5, 10), arm_r=(20, -98, 0), fore_r=(0, -34, 0), hand_r=(40, 0, 0),
               arm_l=(-10, 24, 0), fore_l=(96, 0, -30), hand_l=(30, 0, 0), od_body={"p": (0, 0, 0.26), "r": (0, 12, 0)}, od_head=(-6, -10, -20), ik=1, mouth=1.0, beak=0.6, lid=1.0),
             stretch(1.06), tail(lift=22, curl=6, side=14), ears(up=12), wings(1.0, 36, 16), crest(-10)), "back"),
    (52, add(P(hips={"p": (0.05, 0, -0.03), "r": (0, -5, -8)}, spine=(3, 4, -8), chest=(5, 4, -10), neck=(0, 0, 8), head=(-2, 5, 10), arm_r=(18, -96, 0), fore_r=(0, -30, 0), hand_r=(40, 0, 0),
               arm_l=(-10, 24, 0), fore_l=(94, 0, -30), hand_l=(30, 0, 0), od_body={"p": (0, 0, 0.24), "r": (0, 12, 0)}, od_head=(-6, -10, -20), ik=1, mouth=0.95, beak=0.5, lid=1.0),
             stretch(1.04), tail(lift=20, curl=6, side=14), ears(up=10), wings(1.0, 30, 12), crest(-6)), "io"),
    (64, add(P(hips={"p": (0.02, 0, -0.01)}, chest=(2, 0, -2), head=(2, 0, 2), arm_r=(4, -20, 0), od_body={"p": (0, 0, 0.04)}, ik=1, mouth=0.5), tail(lift=6), wings(0.2)), "io"),
    (72, P(ik=1, mouth=0.4), "io")], lag=0.9)


@clip("Cheer", 72)
def cheer(f):
    pose = 0.0 if f < 24 or f > 56 else 1.0                 # in der Siegerpose: Faust pumpt, Schweif wedelt, Odette schlägt mit den Flügeln
    pump = pose * swing(f, 8)
    extra = add(P(arm_r=(0, -6 * pump, 0), fore_r=(0, -14 * pump, 0), hips={"p": (0, 0, 0.02 * pose * bounce(f, 8))}, od_body={"p": (0, 0, 0.03 * pump)}),
                wave("tail", 6, f, 8, 9.0 * pose, grow=1.25, step=0.14), breath(f, 24, 1.5 * pose),
                P(od_wing_r=(0, -22 * pose * swing(f, 6), 0), od_wing_l=(0, 22 * pose * swing(f, 6), 0), ear_r=(0, 0, -12 * pulse(f, 40, 2)), ear_l=(0, 0, 12 * pulse(f, 46, 2))))
    return add(CHEER.at(f), extra)
