"""Bewegungen am Boden: Stehen, Gehen, Laufen, Schleichen, Ducken, Bremsen, Landen. Bildangaben bei 30 Bildern je Sekunde."""
import math

from anims import clip
from motion import Keyed, P, add, both, bounce, pulse, swing, wave
from parts import breath, crest, ears, foot, grip, legs, stretch, tail, wings

SHIFT = Keyed([   # Gewicht wandert vom rechten aufs linke Bein und zurück: Becken schiebt und kippt, der Oberkörper gleicht aus
    (0, P(hips={"p": (0.07, 0, -0.014), "r": (0, -6, 4)}, spine=(0, 5, -3), chest=(0, 4, -3), neck=(0, -2, 0), head=(0, -3, 4), arm_r=(4, 4, 0), arm_l=(-3, 4, 0))),
    (120, P(hips={"p": (-0.07, 0, -0.014), "r": (0, 6, -4)}, spine=(0, -5, 3), chest=(0, -4, 3), neck=(0, 2, 0), head=(0, 3, -4), arm_r=(-3, -4, 0), arm_l=(4, -4, 0)))], loop=240, lag=2.0)
LOOK = Keyed([    # Umsehen: Der Kopf dreht schnell, schwingt über, bleibt stehen, dreht zurück; Odette schaut jeweils woandershin
    (0, P(head=(0, 0, 0), neck=(0, 0, 0), chest=(0, 0, 0), od_head=(0, 0, 28), od_neck=(0, 0, 0), od_body=(0, 0, 0))),
    (34, P(head=(0, 0, 0), od_head=(0, 0, 28)), "io"),
    (43, P(head=(-5, 4, 34), neck=(0, 0, 14), chest=(0, 0, 6), od_head=(6, -8, -34), od_neck=(0, 0, -10), od_body=(0, 12, 0)), "back"),
    (86, P(head=(-3, 4, 30), neck=(0, 0, 12), chest=(0, 0, 5), od_head=(4, -8, -30), od_neck=(0, 0, -8), od_body=(0, 12, 0)), "io"),
    (97, P(head=(2, 0, 0), od_head=(0, 0, 28)), "io"),
    (150, P(head=(0, 0, 0), od_head=(0, 0, 28)), "io"),
    (158, P(head=(5, -5, -36), neck=(0, 0, -14), chest=(0, 0, -6), od_head=(-10, 10, 54), od_neck=(-6, 0, 12), od_body=(-6, -14, 0)), "back"),
    (200, P(head=(7, -4, -30), neck=(0, 0, -12), chest=(0, 0, -5), od_head=(-8, 10, 48), od_neck=(-5, 0, 10), od_body=(-5, -14, 0)), "io"),
    (213, P(head=(0, 0, 0), od_head=(0, 0, 28)), "io"),
    (240, P(head=(0, 0, 0), od_head=(0, 0, 28)), "io")], lag=0.8)


@clip("Idle", 240)
def idle(f):
    twitch_l, twitch_r = pulse(f, 62, 2.2) - 0.6 * pulse(f, 67, 2.5), pulse(f, 176, 2.2) - 0.6 * pulse(f, 181, 2.5)       # Ohren zucken
    flick = pulse(f, 128, 5) + pulse(f, 20, 4)                                                                             # Schweifspitze schnippt
    ruffle = pulse(f, 226, 7)                                                                                              # Odette schüttelt das Gefieder
    shake = ruffle * swing(f, 5)
    tails = add(wave("tail", 6, f, 120, 5.0, grow=1.32, step=0.13), wave("tail", 6, f, 80, 1.8, axis=0, grow=1.2, step=0.1),
                P(tail4=(-10 * flick, 0, 0), tail5=(-24 * flick, 0, 14 * flick), tail6=(-40 * flick, 0, 22 * flick)))
    odette = add(wings(0.25 * ruffle, 26 * shake, 10 * shake), P(od_crest1=(4 * swing(f, 60) + 12 * shake, 8 * shake, 0), od_crest2=(6 * swing(f, 60, -0.15) - 16 * shake, 0, 0),
                                                              od_body={"r": (0, 0, 9 * shake)}, beak=0.5 * pulse(f, 52, 6) + 0.3 * ruffle))
    return add(SHIFT.at(f), LOOK.at(f), breath(f), tails, odette, P(ear_r=(0, 0, -24 * twitch_r), ear_l=(0, 0, 24 * twitch_l), ik=1, mouth=0.22 + 0.1 * swing(f, 80)),
               both("fore", (-12 + 3 * swing(f, 80, 0.2), 0, 0)), both("hand", (5 * swing(f, 120), 0, 7 * swing(f, 80, 0.3))))


@clip("Walk", 24)
def walk(f):
    a, b = swing(f, 24, 0.25), bounce(f, 12, -0.1, 0.8)     # a = +1, wenn der rechte Fuß vorn aufsetzt; b federt zweimal je Umlauf
    side = swing(f, 24, 0.06)
    body = P(hips={"p": (0.055 * side, 0, -0.045 + 0.045 * b), "r": (-4, -6 * side, 12 * a)}, spine=(-2, 4 * side, -7 * a), chest=(-2, 4 * swing(f, 24), -13 * a),
             neck=(2, 0, 4 * a), head=(4 + 3 * swing(f, 12, 0.4), -6 * swing(f, 24, -0.04), 5 * a),
             arm_r=(-36 * a + 4, 12, 0), arm_l=(36 * a + 4, -12, 0), fore_r=(22 - 18 * a, 0, 6), fore_l=(22 + 18 * a, 0, -6),
             hand_r=(-14 * swing(f, 24, 0.4), 0, 0), hand_l=(14 * swing(f, 24, 0.4), 0, 0), pack={"p": (0, 0, 0.015 * bounce(f, 12, -0.25)), "r": (2.5 * swing(f, 12, 0.1), 0, 0)},
             hat=(2.5 * swing(f, 12, 0.2), 0, 0), od_body={"p": (0, 0, 0.02 * bounce(f, 12, -0.3)), "r": (-3, 6 * swing(f, 24, -0.1), 0)},
             od_head=(3 * swing(f, 12, 0.1), -7 * swing(f, 24, -0.2), 28 - 8 * swing(f, 24, 0.1)), ik=1, mouth=0.32)
    return add(body, stretch(0.985 + 0.03 * b), legs(f, 24, 0.12, 0.11), tail(lift=4), wave("tail", 6, f, 24, 7.0, grow=1.3, step=0.12, phase=0.5),
               wave("tail", 6, f, 12, 2.2, axis=0, grow=1.25, step=0.1), ears(back=3 * swing(f, 12, 0.3)), crest(6 + 5 * swing(f, 12, -0.2), 6 * swing(f, 12, -0.35)))


@clip("Run", 12)
def run(f):
    a, b = swing(f, 12, 0.25), bounce(f, 6, -0.12, 0.55)    # a = +1, wenn der rechte Fuß vorn aufsetzt; b = 0 kurz nach dem Aufsetzen, 1 im Flug
    side = swing(f, 12, 0.04)
    body = P(hips={"p": (0.03 * side, 0.02, -0.105 + 0.15 * b), "r": (-17, -6 * side, 18 * a)}, spine=(-8 + 5 * b, 4 * side, -10 * a), chest=(-8, 4 * swing(f, 12), -20 * a),
             neck=(9, 0, 6 * a), head=(17 + 5 * swing(f, 6, 0.4), -5 * swing(f, 12, -0.05), 7 * a),
             arm_r=(-58 * a - 4, 28, 0), arm_l=(58 * a - 4, -28, 0), fore_r=(70 - 28 * a, 0, 18), fore_l=(70 + 28 * a, 0, -18),
             hand_r=(-20 * swing(f, 12, 0.45), 0, 0), hand_l=(20 * swing(f, 12, 0.45), 0, 0),
             pack={"p": (0, 0, 0.035 * bounce(f, 6, -0.3, 0.7) - 0.012), "r": (5 * swing(f, 6, -0.1), 0, 4 * a)},
             hat={"p": (0, 0, 0.015 * bounce(f, 6, -0.35)), "r": (6 + 5 * swing(f, 6, 0.15), 0, 0)}, ik=1, mouth=0.7 + 0.2 * swing(f, 6), beak=0.3)
    odette = add(P(od_body={"p": (0, 0, 0.04 * bounce(f, 6, -0.35, 0.7)), "r": (-14 + 6 * swing(f, 6, 0.1), 7 * swing(f, 12, -0.1), 0)}, od_neck=(10, 0, 0),
                   od_head={"p": (0, -0.015 * swing(f, 6, 0.2), 0), "r": (4 - 7 * swing(f, 6, 0.1), -8 * swing(f, 12, -0.15), 14)}),
                 wings(0.32, 6 + 10 * swing(f, 6, 0.1), 8 * swing(f, 6, -0.1), 20), crest(26 + 9 * swing(f, 6, -0.1), 8 * swing(f, 6, -0.3)))
    return add(body, odette, stretch(0.95 + 0.09 * b), legs(f, 12, 0.17, 0.24, 0.01), tail(lift=10, curl=3), wave("tail", 6, f, 12, 6.0, grow=1.28, step=0.12, phase=0.55),
               wave("tail", 6, f, 6, 4.0, axis=0, grow=1.3, step=0.14), ears(back=26 + 8 * swing(f, 6, 0.3)))


def tiptoe(u):
    """Schleichschritt: Der Fuß steht auf den Zehen, dann hebt er sich hoch und setzt weit vorn ganz leise wieder auf."""
    if u < 0.5:
        return 0.10 * (1 - 4 * u), 0.0, -26.0, True
    s = (u - 0.5) / 0.5
    e = s * s * (3 - 2 * s)
    return 0.10 * (2 * e - 1), 0.22 * math.sin(math.pi * s) ** 0.6, -26 - 32 * math.sin(math.pi * s), False


@clip("Sneak", 28)
def sneak(f):
    a, b = swing(f, 28, 0.25), bounce(f, 14, -0.05, 0.9)
    feet = add(*(foot(n, y, z, rx, 0, -sx * 8, down) for n, sx, (y, z, rx, down) in (("r", 1, tiptoe((f / 28) % 1.0)), ("l", -1, tiptoe((f / 28 + 0.5) % 1.0)))))
    body = P(hips={"p": (0.04 * swing(f, 28, 0.05), -0.10, -0.20 + 0.035 * b), "r": (-20, -5 * swing(f, 28, 0.05), 10 * a)}, spine=(-20, 3 * swing(f, 28), -6 * a), chest=(-14, 0, -8 * a),
             neck=(24, 0, 0), head=(26 + 3 * swing(f, 14, 0.3), 0, 20 * swing(f, 28, 0.1)), hat={"p": (0, 0, -0.05), "r": (-7, 0, 0)}, arm_r=(58 + 8 * a, 16, 0), arm_l=(58 - 8 * a, -16, 0),
             fore_r=(92 - 8 * a, 0, 12), fore_l=(92 + 8 * a, 0, -12), hand_r=(-46 + 14 * swing(f, 14, 0.2), 0, 0), hand_l=(-46 - 14 * swing(f, 14, 0.2), 0, 0),
             tail6=(0, 0, 24 * swing(f, 7)), tail5=(0, 0, 10 * swing(f, 7, 0.2)), ear_r=(0, -10, 14 * swing(f, 14)), ear_l=(0, 10, 14 * swing(f, 14)),
             od_body={"p": (0, 0, -0.13 + 0.02 * b), "r": (-12, 0, 0)}, od_head=(10, 0, 28 - 34 * swing(f, 28, 0.35)), ik=1, mouth=0.05, lid=0.3)
    return add(body, feet, stretch(0.80 + 0.03 * b), tail(lift=20, curl=7), wave("tail", 4, f, 28, 3.0, grow=1.2), ears(back=18), crest(30))


@clip("Crouch", 60)
def crouch(f):
    """Ducken: tief in die Hocke, das Gesäß nach hinten unten, der Rumpf klappt gestaucht nach vorn, die Hände stützen vorn am
    Boden, der Kopf zieht sich zwischen die Schultern und der Hut rutscht tief ins Gesicht, Ohren angelegt, Schweif flach am Boden.
    Odette duckt sich in den Rucksack und äugt nur noch über den Rand. Die Figur wippt leicht – sprungbereit."""
    bob = swing(f, 30)
    body = P(hips={"p": (0, -0.26, -0.255 + 0.012 * bob), "r": (-24, 0, 0)}, spine=(-18 - 2 * bob, 0, 0), chest=(-12, 0, 0), neck=(20, 0, 0),
             head=(20 + 2 * bob, 0, 12 * swing(f, 60)), hat={"p": (0, 0, -0.07), "r": (-9, 0, 0)}, pack={"p": (0, 0, -0.03)},
             od_body={"p": (0, 0, -0.15), "r": (-18, 0, 0)}, od_neck=(-24, 0, 0), od_head=(26, 0, 28 - 44 * swing(f, 60, 0.25)), ik=1, ik_arm=1, mouth=0.06, lid=0.3)
    return add(body, stretch(0.74), grip("r", 0.34, 0.50 + 0.01 * bob, 0.09), grip("l", 0.34, 0.50 + 0.01 * bob, 0.09), both("hand", (-30, 0, 0)),
               foot("r", x=0.13, rz=-30), foot("l", x=-0.13, rz=30), tail(lift=-14, side=38, curl=3), wave("tail", 6, f, 60, 3.0, grow=1.3),
               ears(back=26 + 3 * swing(f, 30)), crest(-34))


SKID = Keyed([    # Wende-Rutscher: Fersen in den Boden, Körper nach hinten, Arme rudern, Odette fliegt nach vorn gegen seinen Kopf
    (0, P(hips={"p": (0, -0.04, -0.06), "r": (4, 0, 0)}, ik=1, mouth=0.7)),
    (2, add(P(hips={"p": (0, -0.11, -0.11), "r": (14, 0, 0)}, spine=(5, 0, 0), chest=(4, 0, 0), neck=(-8, 0, 0), head=(-12, 0, 0), arm_r=(64, -42, 0), arm_l=(50, 55, 0),
              hat={"p": (0, 0.03, 0), "r": (-15, 0, 0)}, od_body={"r": (-24, 0, 0)}, od_head=(-12, 0, 20), ik=1, mouth=0.9),
            both("fore", (30, 0, 0)), foot("r", 0.17, 0, 28), foot("l", 0.10, 0, 22), tail(lift=32, curl=8), ears(back=-16), wings(0.45, 18), crest(-26, -14)), "snap"),
    (6, add(P(hips={"p": (0, -0.08, -0.09), "r": (10, 0, 0)}, spine=(3, 0, 0), chest=(2, 0, 0), neck=(-5, 0, 0), head=(-7, 0, 0), arm_r=(40, -52, 0), arm_l=(60, 40, 0),
              hat={"p": (0, 0.01, 0), "r": (-6, 0, 0)}, od_body={"r": (-12, 0, 0)}, od_head=(-4, 0, 24), ik=1, mouth=0.8),
            both("fore", (40, 0, 0)), foot("r", 0.15, 0, 20), foot("l", 0.09, 0, 16), tail(lift=22, curl=5), ears(back=-6), wings(0.3, 8), crest(-8)), "io")])


@clip("Skid", 6, loop=False)
def skid(f):
    return SKID.at(f)


LAND = Keyed([    # Landen: tief einfedern, zurückschnellen, ausschwingen. Was weiter außen hängt, kommt später an
    (0, add(P(hips={"p": (0, 0, -0.19), "r": (-6, 0, 0)}, spine=(-10, 0, 0), chest=(-8, 0, 0), neck=(8, 0, 0), head=(10, 0, 0), hat={"p": (0, 0, -0.03), "r": (-9, 0, 0)},
              od_body={"p": (0, 0, -0.09)}, ik=1, mouth=0.55), stretch(0.84), both("arm", (15, -38, 0)), both("fore", (25, 0, 0)), foot("r", x=0.03), foot("l", x=-0.03),
            tail(lift=-14, curl=-4), ears(up=-14), wings(0.5, 22), crest(-22, -10))),
    (3, add(P(hips={"p": (0, 0, 0.012)}, chest=(3, 0, 0), hat={"p": (0, 0, 0.03), "r": (4, 0, 0)}, od_body={"p": (0, 0, 0.05)}, ik=1, mouth=0.35), stretch(1.06),
            both("arm", (0, -12, 0)), tail(lift=16, curl=5), ears(up=8), wings(0.2, -6), crest(14, 8)), "out"),
    (6, add(P(hips={"p": (0, 0, -0.02)}, ik=1), stretch(0.985), tail(lift=-3)), "io"),
    (10, P(ik=1), "io")])


@clip("Land", 10, loop=False)
def land(f):
    return LAND.at(f)
