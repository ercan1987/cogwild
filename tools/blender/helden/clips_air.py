"""Bewegungen in der Luft: Sprung, Fallen, Flattern, Salto, Picken, Stampfer, Treffer. Die Füße hängen frei (ik = 0).
Drehungen des ganzen Körpers (Salto, Stampfer-Wirbel) macht das Spiel selbst; hier stehen die Posen dazu."""
from anims import clip
from motion import Keyed, P, add, both, swing, wave
from parts import crest, ears, stretch, tail, tuck, wings

DANGLE = add(P(ik=0), both("thigh", (-10, 0, 0)), both("shin", (-6, 0, 0)), both("foot", (-48, 0, 0)))      # Beine gestreckt, Zehen spitz nach unten

JUMP = Keyed([    # Absprung: sofort lang gestreckt nach oben schießen, Arme reißen zum V hoch; zum Gipfel hin Froschbeine, alles Lose fliegt nach
    (0, add(DANGLE, stretch(1.13), P(chest=(2, 0, 0), head=(10, 0, 0), hat={"p": (0, 0, -0.02)}, od_body={"p": (0, 0, -0.05)}, mouth=0.7),
            both("arm", (-14, -58, 0)), both("fore", (6, 0, 0)), tail(lift=-28, curl=-5), ears(up=-18), wings(0.1), crest(34, 12))),
    (2, add(DANGLE, stretch(1.19), P(chest=(5, 0, 0), head=(15, 0, 0), hat={"p": (0, 0, -0.01), "r": (5, 0, 0)}, od_body={"p": (0, 0, -0.03)}, mouth=0.9),
            both("arm", (-8, -99, 0)), both("fore", (0, -32, 0)), both("hand", (20, 0, 0)), tail(lift=-36, curl=-6), ears(up=-22), wings(0.25, -10), crest(40, 14)), "snap"),
    (7, add(tuck(0.55, kick=16), stretch(1.05), P(chest=(2, 0, 0), head=(4, 0, 0), hat={"p": (0, 0, 0.02)}, od_body={"p": (0, 0, 0.04)}, mouth=1.0, beak=0.4),
            both("arm", (6, -94, 0)), both("fore", (10, -16, 0)), tail(lift=-4, curl=2), ears(up=2), wings(0.55, 14, 6), crest(14, 4)), "io"),
    (12, add(tuck(1.0, 30, kick=-6), stretch(0.96), P(spine=(-5, 0, 0), chest=(-5, 0, 0), head=(-8, 0, 0), hat={"p": (0, 0, 0.065), "r": (-8, 0, 0)}, od_body={"p": (0, 0, 0.12)},
                                                     mouth=1.0, beak=0.6), both("arm", (18, -84, 0)), both("fore", (26, 0, 0)), both("hand", (-20, 0, 0)), tail(lift=38, curl=9),
             ears(up=15), wings(0.75, 30, 16), crest(-14, -10)), "out")], lag=0.6)


@clip("Jump", 12, loop=False)
def jump(f):
    return JUMP.at(f)


@clip("Fall", 20)
def fall(f):
    a, q = swing(f, 20), swing(f, 10)
    body = P(spine=(4, 0, 4 * a), chest=(6, 0, -6 * a), head=(-15 + 3 * q, 0, 5 * a), arm_r=(30 * a, -86 + 8 * q, 0), arm_l=(-30 * a, 86 - 8 * swing(f, 10, 0.3), 0),
             fore_r=(28 + 18 * swing(f, 20, 0.2), 0, 0), fore_l=(28 - 18 * swing(f, 20, 0.2), 0, 0), hand_r=(24 * swing(f, 10, 0.2), 0, 0), hand_l=(-24 * swing(f, 10, 0.2), 0, 0),
             hat={"p": (0, 0, 0.075 + 0.02 * q), "r": (-11 + 5 * swing(f, 10, 0.2), 0, 4 * a)}, pack={"p": (0, 0, 0.03 + 0.008 * q)},
             od_body={"p": (0, 0, 0.14 + 0.03 * q), "r": (6, 5 * a, 0)}, od_head=(-18, 0, 20), mouth=0.95, beak=0.65)
    return add(body, tuck(0.36, 12, kick=26 * a), stretch(1.06), tail(lift=46, curl=7), wave("tail", 6, f, 10, 5.0, grow=1.3, step=0.15), wave("tail", 6, f, 20, 4.0, axis=0, grow=1.2),
               ears(up=16 + 6 * q), wings(0.85, 22 + 14 * q, 10 * swing(f, 10, -0.2)), crest(-22 + 8 * q, 10 * swing(f, 10, -0.25)))


@clip("Flutter", 12)
def flutter(f):
    w, a = swing(f, 6), swing(f, 12)                        # w: Flügelschlag (fünf je Sekunde), a: Marlo strampelt halb so schnell
    odette = add(P(od_body={"p": (0, 0.03, 0.64 - 0.05 * w), "r": (-16 + 6 * w, 0, 0)}, od_neck=(12, 0, 0), od_head=(14 - 5 * w, 0, 6), beak=0.7 + 0.25 * w),
                 wings(1.0, 4 + 52 * w, 30 * swing(f, 6, -0.18), 6), crest(8 - 16 * w, 14 * swing(f, 6, -0.2)))
    marlo = P(spine=(3, 0, 5 * a), chest=(7, 0, -7 * a), neck=(-6, 0, 0), head=(-14 + 3 * w, 0, 0), arm_r=(10 * a, -62 - 24 * w, 0), arm_l=(-10 * a, 62 + 24 * w, 0),
              fore_r=(20, 0, -14 * w), fore_l=(20, 0, 14 * w), hand_r=(0, 14 * w, 0), hand_l=(0, -14 * w, 0), pack={"p": (0, 0, 0.03 + 0.012 * w)},
              hat={"p": (0, 0, 0.02 - 0.012 * w), "r": (4 * w, 0, 0)}, mouth=0.55 + 0.15 * a)
    return add(odette, marlo, tuck(0.34, 10, kick=34 * a), stretch(1.07 + 0.02 * w), tail(lift=-30, curl=-6), wave("tail", 6, f, 12, 7.0, grow=1.3, step=0.14),
               ears(up=-8 + 6 * w))


SALTO = Keyed([   # Salto: gestreckt abheben, zur festen Kugel werden (das Spiel dreht den Körper), zum Ende hin wieder öffnen
    (0, add(DANGLE, stretch(1.14), P(chest=(6, 0, 0), head=(14, 0, 0), mouth=0.8), both("arm", (-6, -98, 0)), both("fore", (0, -30, 0)), tail(lift=-30), ears(up=-18), crest(36))),
    (5, add(tuck(1.04, 6, 118), stretch(0.88), P(spine=(-24, 0, 0), chest=(-22, 0, 0), neck=(-14, 0, 0), head=(-26, 0, 0), od_body={"p": (0, 0, -0.12), "r": (-26, 0, 0)},
            od_head=(-24, 0, 10), hat={"p": (0, 0, -0.02)}, mouth=0.15, lid=0.6), both("arm", (64, 22, 0)), both("fore", (84, 0, 28)), tail(lift=-34, curl=-26), ears(back=20),
            crest(40)), "out"),
    (12, add(tuck(1.0, 8, 114), stretch(0.9), P(spine=(-22, 0, 0), chest=(-20, 0, 0), neck=(-12, 0, 0), head=(-22, 0, 0), od_body={"p": (0, 0, -0.12), "r": (-24, 0, 0)},
             od_head=(-22, 0, 10), mouth=0.2, lid=0.5), both("arm", (60, 22, 0)), both("fore", (80, 0, 28)), tail(lift=-30, curl=-24), ears(back=20), crest(36)), "io"),
    (16, add(tuck(0.4, 14), stretch(1.05), P(chest=(2, 0, 0), head=(-6, 0, 0), od_body={"p": (0, 0, 0.06)}, mouth=0.9, beak=0.5), both("arm", (20, -84, 0)), tail(lift=24, curl=6),
             ears(up=10), wings(0.6, 20), crest(-10)), "io")], lag=0.6)


@clip("Salto", 16, loop=False)
def salto(f):
    return SALTO.at(f)


@clip("Peck", 8)
def peck(f):
    k = swing(f, 4)                                         # ein Hieb alle vier Bilder: +1 = Schnabel schlägt zu
    odette = add(P(od_body={"p": (0.58, 0.60, 0.34 + 0.02 * k), "r": (-60 - 6 * k, 0, -14)}, od_neck=(-14 - 20 * k, 0, 0), od_head=(-6 - 34 * k, 0, 4), beak=0.55 - 0.5 * k),
                 wings(0.8, 16 - 22 * k, 12 * swing(f, 4, -0.2), 12), crest(18 + 26 * k, 20 * swing(f, 4, -0.25)))
    marlo = P(spine=(-6, -4, 0), chest=(-6, -5, 6), head=(-8, -15, 12), arm_r=(36, -34 + 5 * k, 0), arm_l=(44, 46 - 5 * k, 0), hat=(0, -6, 0), mouth=0.1, lid=0.55)
    return add(odette, marlo, tuck(0.62, 16, kick=5 * k), both("fore", (34, 0, 0)), tail(lift=30, curl=6), wave("tail", 6, f, 8, 4.0, grow=1.3), ears(back=12))


POUND = Keyed([   # Stampfer: im Wirbel zur Kugel, dann lang gestreckt mit den Fersen voran nach unten; alles Lose steht nach oben
    (0, add(tuck(0.5), P(chest=(-4, 0, 0), mouth=0.6), both("arm", (20, -70, 0)), tail(lift=10))),
    (4, add(tuck(1.0, 10, 112), stretch(0.9), P(spine=(-14, 0, 0), chest=(-12, 0, 0), head=(-12, 0, 0), od_body={"p": (0, 0, -0.08)}, mouth=0.3, lid=0.4), both("arm", (50, 10, 0)),
            both("fore", (70, 0, 20)), tail(lift=-20, curl=-18), ears(back=14)), "out"),
    (8, add(tuck(0.9, 10, 112), stretch(0.92), P(spine=(-12, 0, 0), chest=(-10, 0, 0), head=(-10, 0, 0), od_body={"p": (0, 0, -0.08)}, mouth=0.3, lid=0.4), both("arm", (46, 10, 0)),
            both("fore", (66, 0, 20)), tail(lift=-18, curl=-16), ears(back=14)), "io"),
    (12, add(P(ik=0, spine=(3, 0, 0), chest=(5, 0, 0), neck=(-8, 0, 0), head=(-16, 0, 0), hat={"p": (0, 0, 0.11), "r": (-10, 0, 0)}, pack={"p": (0, 0, 0.04)},
               od_body={"p": (0, 0, 0.16), "r": (8, 0, 0)}, od_head=(-22, 0, 8), mouth=1.0, beak=0.9), stretch(1.15), both("thigh", (12, -5, 0)), both("shin", (-4, 0, 0)),
             both("foot", (34, 0, 0)), both("arm", (6, -94, 0)), both("fore", (10, 0, 0)), tail(lift=72, curl=3), ears(up=22), wings(0.55, 62, 20), crest(-40, -20)), "snap")], lag=0.8)


@clip("Pound", 12, loop=False)
def pound(f):
    return POUND.at(f)


HURT = Keyed([    # Treffer: Der Körper klappt nach hinten weg, Arme und Beine fliegen nach vorn, der Hut hebt ab, Odette wird hochgeschleudert
    (0, P(ik=0, mouth=0.6)),
    (3, add(P(ik=0, hips=(6, 0, 0), spine=(13, 0, 6), chest=(10, 0, -6), neck=(4, 0, 0), head=(15, 6, 0), arm_r=(74, -34, 0), arm_l=(66, 44, 0), thigh_r=(58, -14, 0), thigh_l=(40, 18, 0),
              shin_r=(-18, 0, 0), shin_l=(-44, 0, 0), hat={"p": (0, -0.06, 0.30), "r": (-42, 0, 22)}, pack={"p": (0, 0, 0.05)}, od_body={"p": (0, 0, 0.34), "r": (20, 0, 14)},
              od_head=(24, 0, 34), mouth=1.0, beak=1.0, lid=1.0), stretch(0.9), both("fore", (20, 0, 0)), both("hand", (-30, 0, 0)), both("foot", (20, 0, 0)), tail(lift=-36, curl=-12),
            ears(back=-24, up=10), wings(1.0, 40, 24), crest(-36, -24)), "snap"),
    (9, add(P(ik=0, hips=(4, 0, 0), spine=(12, 0, -4), chest=(8, 0, 4), neck=(-4, 0, 0), head=(-6, -5, 0), arm_r=(40, -60, 0), arm_l=(52, 50, 0), thigh_r=(30, -10, 0), thigh_l=(52, 12, 0),
              shin_r=(-50, 0, 0), shin_l=(-22, 0, 0), hat={"p": (0, -0.03, 0.20), "r": (-20, 0, -14)}, od_body={"p": (0, 0, 0.18), "r": (6, 0, -8)}, od_head=(-8, 0, 20),
              mouth=0.8, beak=0.7, lid=0.85), stretch(1.04), both("fore", (40, 0, 0)), tail(lift=10, curl=8), ears(up=14), wings(0.8, 10, -10), crest(10, 16)), "io"),
    (16, add(P(ik=0, spine=(4, 0, 0), chest=(2, 0, 0), head=(-10, 0, 0), arm_r=(14, -50, 0), arm_l=(20, 44, 0), hat={"p": (0, 0, 0.03), "r": (-4, 0, 0)}, od_body={"p": (0, 0, 0.05)},
               mouth=0.5, beak=0.3, lid=0.4), tuck(0.3, 12), tail(lift=20, curl=4), wings(0.4, 14)), "io")], lag=1.1)


@clip("Hurt", 16, loop=False)
def hurt(f):
    return add(HURT.at(f), wave("tail", 6, f, 8, 3.0, grow=1.3))
