"""Reden und Langeweile: Gesten im Gespräch (Mund und Schnabel klappt das Spiel selbst), Strecken und Kratzen, wenn lange nichts passiert."""
from anims import clip
from motion import Keyed, P, add, both, pulse, swing, wave
from parts import breath, crest, ears, foot, stretch, tail, wing, wings

TALK = Keyed([    # Marlo erzählt: offene Hand, beide Hände, Zeigen, Hände vor die Brust – weich ineinander, Kopf und Schultern gehen mit
    (0, P(hips={"p": (0.03, 0, -0.01), "r": (0, -3, 4)}, chest=(-3, 3, -6), head=(-3, 6, -8), arm_r=(34, -30, 0), fore_r=(78, 0, -10), hand_r=(-24, 0, 0), arm_l=(4, 6, 0),
          fore_l=(20, 0, 0), od_body={"r": (0, 8, 0)}, od_head=(4, -8, 44), ik=1)),
    (24, P(hips={"p": (0, 0, 0.01)}, spine=(3, 0, 0), chest=(4, 0, 0), head=(6, 0, 0), arm_r=(26, -36, 0), fore_r=(70, 0, 18), hand_r=(-30, 0, 0), arm_l=(26, 36, 0), fore_l=(70, 0, -18),
           hand_l=(-30, 0, 0), ear_r=(0, -8, 0), ear_l=(0, 8, 0), od_body={"p": (0, 0, 0.03)}, od_head=(-6, 0, 20), ik=1)),
    (48, P(hips={"p": (-0.03, 0, -0.01), "r": (0, 3, -5)}, chest=(-4, -3, 8), head=(-2, -6, 10), arm_l=(52, 30, 0), fore_l=(58, 0, 0), hand_l=(10, 0, 0), arm_r=(6, -8, 0),
           fore_r=(26, 0, 0), od_body={"r": (0, -8, 0)}, od_head=(2, 8, -12), ik=1)),
    (72, P(hips={"p": (0, 0, -0.02)}, spine=(-3, 0, 0), chest=(-4, 0, 0), head=(-8, 4, 0), arm_r=(30, 14, 0), fore_r=(104, 0, 30), hand_r=(-10, 0, 0), arm_l=(30, -14, 0),
           fore_l=(104, 0, -30), hand_l=(-10, 0, 0), od_body={"p": (0, 0, -0.02)}, od_head=(8, 0, 34), ik=1))], loop=96, lag=1.3)


@clip("Talk", 96)
def talk(f):
    nod = swing(f, 12) * (0.6 + 0.4 * swing(f, 96, 0.1))    # Kopf nickt im Sprechtakt, mal stärker, mal schwächer
    return add(TALK.at(f), breath(f, 48, 0.8), P(head=(3.5 * nod, 0, 0), neck=(1.5 * nod, 0, 0), hips={"p": (0, 0, 0.006 * swing(f, 12, 0.3))}, mouth=0.25),
               tail(lift=6), wave("tail", 6, f, 48, 6.0, grow=1.3, step=0.13), ears(up=6 + 3 * swing(f, 24)), crest(4 * swing(f, 48)))


HEAR = P(hips={"p": (0.02, 0, -0.01), "r": (0, -2, 6)}, spine=(2, 0, 4), chest=(3, 2, 6), neck=(3, 0, 12), head=(9, 5, 26), arm_r=(36, 10, 0), fore_r=(118, 0, 24), hand_r=(-16, 0, 0),
         arm_l=(4, 6, 0), fore_l=(16, 0, 0), ik=1, mouth=0.18)       # Marlo hört zu: Kopf über die Schulter zu ihr gedreht, Hand am Kinn
SPEECH = Keyed([  # Odette doziert und lehnt sich dazu links an Marlos Kopf vorbei nach vorn: Flügel zur Seite, Flügelspitze an die Brust, beide Flügel weit,
    # mit dem Flügel auf Marlos Hut tippen
    (0, add(P(od_body={"p": (-0.20, 0.06, 0.16), "r": (-12, -20, 0)}, od_neck=(-4, 0, 0), od_head=(-4, 8, 10), olid=0.0), wing("l", 0.85, 12, 10, -10), wing("r", 0.05), crest(-6))),
    (24, add(P(od_body={"p": (-0.17, 0.04, 0.19), "r": (0, -16, 0)}, od_neck=(8, 0, 0), od_head=(12, 0, 30), olid=0.55), wing("l", 0.45, 30, -40, -46), wing("r", 0.1), crest(10, 8))),
    (48, add(P(od_body={"p": (-0.14, 0.04, 0.24), "r": (-6, -12, 0)}, od_neck=(4, 0, 0), od_head=(4, 6, 0), olid=0.0), wing("r", 1.0, 26, 14), wing("l", 1.0, 26, 14), crest(-24, -12))),
    (72, add(P(od_body={"p": (-0.21, 0.07, 0.15), "r": (-18, -22, 0)}, od_neck=(-12, 0, 0), od_head=(-14, 10, -16), hat={"p": (0, 0, -0.015), "r": (-5, 0, 0)}, olid=0.3),
             wing("r", 0.75, -6, -30, -58), wing("l", 0.15), crest(8, 6)))], loop=96, lag=1.2)


@clip("TalkOdette", 96)
def talk_odette(f):
    nod = pulse(f, 30, 6) + pulse(f, 78, 6)                 # Marlo nickt zweimal zustimmend
    beat = swing(f, 12)
    return add(HEAR, SPEECH.at(f), breath(f, 60, 0.8), P(head=(-6 * nod, 0, 3 * swing(f, 96)), od_head=(3 * beat, 0, 0), od_body={"p": (0, 0, 0.008 * beat)},
                                                     hand_r=(6 * swing(f, 24), 0, 0)),
               tail(lift=4, side=10), wave("tail", 6, f, 96, 5.0, grow=1.3, step=0.13), ears(up=10 + 3 * swing(f, 32)))


YAWN = Keyed([    # Strecken und Gähnen (3,3 s): Luft holen, auf die Zehenspitzen, Arme weit, Rücken durch, ausatmen; Odette lässt sich anstecken
    (0, P(ik=1, mouth=0.25)),
    (14, add(P(hips={"p": (0, 0, -0.03)}, spine=(-4, 0, 0), chest={"r": (-4, 0, 0), "s": (1.0, 1.05)}, head=(-6, 0, 0), ik=1, mouth=0.45, lid=0.4), both("arm", (-10, -20, 0)),
             both("fore", (50, 0, 0)), tail(lift=-4), ears(up=-6)), "io"),
    (32, add(P(hips={"p": (0, 0.01, 0.055), "r": (6, 0, 0)}, spine=(9, 0, 0), chest={"r": (9, 0, 0), "s": (1.0, 1.06)}, neck=(6, 0, 0), head=(16, 0, 0), hat={"r": (-6, 0, 0)},
               od_body={"p": (0, 0, 0.03), "r": (-10, 0, 0)}, od_head=(-10, 0, 40), ik=1, mouth=1.0, lid=1.0, olid=0.0), stretch(1.09), both("arm", (-14, -112, 0)),
             both("fore", (0, -24, 0)), both("hand", (-34, 0, 0)), foot("r", 0, 0, -24), foot("l", 0, 0, -24), tail(lift=34, curl=-2), ears(back=22, up=-8)), "io"),
    (56, add(P(hips={"p": (0, 0.01, 0.06), "r": (7, 0, 3)}, spine=(10, 0, 3), chest={"r": (10, 0, 4), "s": (1.0, 1.06)}, neck=(6, 0, 0), head=(18, 0, 6), hat={"r": (-7, 0, 0)},
               od_body={"p": (0, 0, 0.03), "r": (-10, 0, 0)}, od_head=(-8, 0, 40), ik=1, mouth=0.95, lid=1.0, olid=0.0), stretch(1.10), both("arm", (-18, -118, 0)),
             both("fore", (0, -30, 0)), both("hand", (-40, 0, 0)), foot("r", 0, 0, -26), foot("l", 0, 0, -26), tail(lift=36, curl=-2), ears(back=24, up=-8)), "io"),
    (68, add(P(hips={"p": (0, 0, -0.035)}, spine=(-5, 0, 0), chest=(-5, 0, 0), head=(-8, 0, 0), od_body={"p": (0, 0, 0.06), "r": (6, 0, 0)}, od_neck=(8, 0, 0), od_head=(18, 0, 20),
               ik=1, mouth=0.35, beak=1.0, lid=0.6, olid=1.0), stretch(0.96), both("arm", (8, -16, 0)), both("fore", (20, 0, 0)), tail(lift=-6), ears(up=-4),
             wing("l", 0.9, 30, 16), wing("r", 0.2), crest(-18, -10)), "io"),
    (84, add(P(head=(-3, 0, 0), od_body={"p": (0, 0, 0.02)}, od_head=(4, 0, 26), ik=1, mouth=0.15, beak=0.2, lid=0.25, olid=0.5), wing("l", 0.3, 6), tail(lift=3)), "io"),
    (100, P(ik=1, mouth=0.25), "io")], lag=1.0)


@clip("IdleStretch", 100, loop=False)
def idle_stretch(f):
    hold = pulse(f, 44, 12.0)                               # ganz oben zittern die gestreckten Arme und der Schweif
    smack = pulse(f, 80, 3.0) + pulse(f, 88, 3.0)           # danach schmatzt er zweimal
    return add(YAWN.at(f), P(arm_r=(0, 4 * hold * swing(f, 3), 0), arm_l=(0, 4 * hold * swing(f, 3, 0.3), 0), tail6=(0, 0, 14 * hold * swing(f, 3)), mouth=0.22 * smack))


SCRATCH = Keyed([ # Bauch kratzen (3,7 s): Hand an den Bauch, genüsslich kratzen, das Bein trommelt mit; Odette klopft ihm ungeduldig auf den Hut, er schaut hoch
    (0, P(ik=1, mouth=0.25)),
    (12, P(hips={"p": (0.05, 0, -0.02), "r": (0, -5, 0)}, spine=(-3, 4, 0), chest=(-4, 4, -5), head=(-6, 8, -6), arm_r=(26, 6, 0), fore_r=(88, 0, 44), hand_r=(-30, 0, 0),
           arm_l=(-8, 14, 0), fore_l=(30, 0, 0), od_head=(2, 0, 30), ik=1, mouth=0.4, lid=0.5), "io"),
    (58, P(hips={"p": (0.05, 0, -0.03), "r": (0, -5, 0)}, spine=(-4, 4, 0), chest=(-5, 4, -5), head=(-2, 10, -8), arm_r=(28, 6, 0), fore_r=(90, 0, 46), hand_r=(-30, 0, 0),
           arm_l=(-10, 16, 0), fore_l=(32, 0, 0), od_body={"p": (0, 0, 0.06), "r": (-8, 0, 0)}, od_head=(-6, 0, 6), ik=1, mouth=0.6, lid=0.85, olid=0.4), "io"),
    (82, P(hips={"p": (0.04, 0, -0.02), "r": (0, -4, 0)}, spine=(-2, 3, 0), chest=(-3, 3, -3), head=(0, 8, -6), arm_r=(26, 6, 0), fore_r=(86, 0, 44), hand_r=(-30, 0, 0),
           arm_l=(-8, 14, 0), fore_l=(30, 0, 0), od_body={"p": (0, 0, 0.11), "r": (-20, 0, 0)}, od_neck=(-16, 0, 0), od_head=(-22, 0, 0), ik=1, mouth=0.5, lid=0.7, olid=0.45), "io"),
    (94, add(P(hips={"p": (0.01, 0, 0)}, spine=(4, 0, 0), chest=(4, 0, 4), neck=(6, 0, 8), head=(18, 0, 16), arm_r=(10, -10, 0), fore_r=(40, 0, 10), od_body={"p": (0, 0, 0.06), "r": (-12, 0, 0)},
               od_neck=(-8, 0, 0), od_head=(-16, 0, 16), ik=1, mouth=0.5, lid=0.0, olid=0.0), ears(up=10)), "back"),
    (110, P(ik=1, mouth=0.25), "io")], lag=1.0)


@clip("IdleScratch", 110, loop=False)
def idle_scratch(f):
    on = min(max((f - 10) / 6, 0), 1) * min(max((84 - f) / 6, 0), 1)      # solange gekratzt wird
    rub, thump = on * swing(f, 5), on * max(swing(f, 5, 0.3), 0)
    tap = sum(pulse(f, at, 1.6) for at in (66, 72, 78))                    # Odette klopft dreimal mit dem Schnabel auf den Hut
    return add(SCRATCH.at(f), foot("l", 0.0, 0.05 * thump, -14 * thump, -0.03 * on, 10 * on, grounded=False),
               P(fore_r=(7 * rub, 0, 4 * rub), hand_r=(12 * rub, 0, 0), chest=(0, 0, 1.5 * rub), tail5=(0, 0, 8 * rub), tail6=(0, 0, 14 * rub), od_neck=(-14 * tap, 0, 0),
                 od_head=(-16 * tap, 0, 0), hat={"p": (0, 0, -0.012 * tap), "r": (-5 * tap, 0, 0)}, head=(-2 * tap, 0, 0), beak=0.25 * tap),
               breath(f, 40, on), wings(0.12 * tap), crest(6 * tap, -10 * tap))
