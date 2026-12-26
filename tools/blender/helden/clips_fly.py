"""Fliegen: Odette steigt aus dem Rucksack, wird groß, packt Marlos Hände mit den Krallen und trägt ihn mit kräftigen Flügelschlägen.
Sie liegt dabei nach vorn geneigt in der Luft wie ein Greifvogel mit Beute, die Beine zeigen nach unten; Marlo hängt leicht nach hinten
gelehnt darunter, die Arme nach oben gestreckt – so liegen seine Hände vor der Hutkrempe und unter ihrem Bauch.
Gerechnet wird rückwärts: Erst steht fest, wo Marlos Handgelenke hinreichen, daraus folgt, wo Odette schwebt.
Vier Bewegungen: FlyStart (Odette schießt aus dem Rucksack und packt zu), Fly (kräftig schlagen: steigen), FlyGlide (mit weit
gebreiteten Flügeln gleiten: sinken), FlyLand (absetzen, loslassen, zurück in den Rucksack)."""
import numpy as np

import rig
from anims import clip
from motion import EASE, P, add, both, mix, pulse, swing, wave
from parts import crest, ears, grip, tail, tuck, wings

SIZE, LEAN, PITCH, LEGS, LONG = 2.0, 26.0, -50.0, 40.0, 1.6     # Odettes Größe im Flug, Marlos Rücklage, ihre Neigung nach vorn, Beine dagegen, Beinlänge
WING = 1.45                                           # ihre Flügel sind im Flug länger als im Rucksack
ARM = 1.15                                            # Marlos Arme strecken sich beim Hängen ein wenig
REACH = np.array((0.0, 0.28, 0.72))                   # Handgelenk gegenüber der Schulter: nach vorn und oben (Reichweite 0,73 m mal ARM)
PALM = np.array((0.0, -0.02, -0.07))                  # Handgelenk gegenüber Odettes Fußgelenk
MIRROR = np.array((-1.0, -1.0, 1.0))                  # Bau-Maße -> Posenraum (Blick +y, rechts +x)
PIVOT = np.array((0.0, -0.03, rig.TORSO[0]))          # Marlos Becken: darum lehnt er sich zurück
SHOULDER = np.array((0.25, -0.05, 1.34))


def rx(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))


def od(q):
    return rig.od(np.array(q, float)) * MIRROR


BODY = od((0, 0.03, 0.70))                            # Ansatz von od_body
HIP, FOOT = od((-rig.OD_HIP[0], *rig.OD_HIP[1:])), od((-rig.OD_ANKLE[0], *rig.OD_ANKLE[1:]))      # rechtes Bein


def carry(lean, pitch, lift, legs=LEGS):
    """Odettes Lage und die Ziele für Marlos Handgelenke. lift = (vor, hoch) hebt Odette samt Marlos Händen gegenüber der Ausgangslage."""
    foot = SIZE * rx(pitch) @ (HIP - BODY + rx(legs) @ (FOOT - HIP) * LONG)      # rechter Fuß gegenüber ihrem Körperansatz
    shoulder = PIVOT + rx(lean) @ (SHOULDER - PIVOT)
    wrist = shoulder + REACH + np.array((0.0, *lift))
    wrist[0] = foot[0] + PALM[0]
    at = wrist - PALM - foot                          # hier muss ihr Körperansatz schweben
    at[0] = 0.0
    move = rx(-lean) @ (at - PIVOT) - (BODY - PIVOT)  # dasselbe im mitgelehnten Rucksack
    odette = P(od_body={"p": tuple(move), "r": (pitch - lean, 0, 0), "s": (SIZE, SIZE)}, od_low={"s": (1, 1)},
               od_leg_r={"r": (legs, 0, 0), "s": (LONG, 1)}, od_leg_l={"r": (legs, 0, 0), "s": (LONG, 1)})
    return add(odette, grip("r", wrist[0], wrist[1], wrist[2]), grip("l", wrist[0], wrist[1], wrist[2]))


BIG = P(od_wing_r={"s": (WING, 1.1)}, od_wing_l={"s": (WING, 1.1)})


def duo(lean, pitch, lift, flap, tip, sweep, a, hub, beak=0.8, schopf=(10.0, 0.0)):
    """Flughaltung beider Figuren. lean = Marlos Rücklage, pitch = Odettes Neigung, lift = (vor, hoch), flap/tip/sweep = Flügel,
    a = Marlos Pendeln (-1..1), hub = Heben des Körpers (-1..1)."""
    hold = carry(lean, pitch, lift)
    odette = add(P(od_neck=(22, 0, 0), od_head=(24 - 0.5 * (pitch - PITCH), 0, 6 * a), beak=beak), wings(1.0, flap, tip, sweep), BIG, crest(*schopf))
    marlo = P(ik=0, ik_arm=1, hips={"p": (0, 0.01 * hub, 0.035 * hub), "r": (lean, 0, 5 * a)}, neck=(4, 0, 0), head=(10 + 4 * hub, 0, 6 * a),
              hat={"p": (0, 0, 0.01), "r": (-6 + 4 * hub, 0, 0)}, hand_r=(-30, 0, 0), hand_l=(-30, 0, 0), mouth=0.9,
              arm_r={"s": (ARM, 1)}, arm_l={"s": (ARM, 1)}, fore_r={"s": (ARM, 1)}, fore_l={"s": (ARM, 1)},
              thigh_r=(-lean + 14 + 16 * a, -4, -8), thigh_l=(-lean + 14 - 16 * a, 4, 8), shin_r=(-26 - 10 * a, 0, 0), shin_l=(-26 + 10 * a, 0, 0),
              foot_r=(-34, 0, 0), foot_l=(-34, 0, 0))
    return add(hold, odette, marlo, tail(lift=-lean - 6 + 10 * a, curl=2), ears(back=14 + 6 * hub))


def schlag(f):
    """Kräftiger Flügelschlag, zweieinhalb je Sekunde: Der Abschlag liegt zwischen Bild 3 und 9 (das Spiel hebt in diesem Takt)."""
    w = swing(f, 12)
    return duo(LEAN + 4 * swing(f, 24, 0.15), PITCH + 7 * w, (0.02 * swing(f, 12, -0.2), 0.05 * swing(f, 12, -0.2)), -8 + 66 * w, 36 * swing(f, 12, -0.18), 8,
               swing(f, 24, 0.2), swing(f, 12, -0.32), 0.75 + 0.25 * w, (24 - 20 * w, 16 * swing(f, 12, -0.2)))


def gleiten(f):
    """Gleiten: Flügel weit und leicht angehoben, die Spitzen federn; Odette liegt flacher, Marlo pendelt ruhig."""
    g = swing(f, 36)
    return duo(LEAN - 5 + 3 * swing(f, 36, 0.2), PITCH + 12 + 3 * g, (0.0, 0.02 * g), 17 + 6 * g, 15 + 9 * swing(f, 36, -0.2), 4,
               0.6 * swing(f, 36, 0.3), 0.5 * g, 0.35, (8 + 5 * g, 6 * g))


@clip("Fly", 24)
def fly(f):
    return add(schlag(f), wave("tail", 6, f, 24, 6.0, grow=1.3, step=0.14))


@clip("FlyGlide", 36)
def fly_glide(f):
    return add(gleiten(f), wave("tail", 6, f, 36, 4.0, grow=1.3, step=0.14))


@clip("FlyStart", 16, loop=False)
def fly_start(f):
    """Zupacken in einer halben Sekunde: Odette schießt aus dem Rucksack nach oben und wird groß, Marlo reißt die Arme hoch; dann legt
    sie sich über ihn, die Krallen greifen seine Hände, ein erster mächtiger Abschlag hebt beide. Endet in der ersten Haltung von Fly."""
    u = f / 15.0
    sprung = add(tuck(0.35, kick=8), P(head=(12, 0, 0), mouth=0.8), both("arm", (-6, -70, 0)), both("fore", (0, -20, 0)), wings(0.35, 20), tail(lift=-10))
    oben = add(tuck(0.2), P(hips=(10, 0, 0), neck=(8, 0, 0), head=(20, 0, 0), mouth=1.0, od_body={"p": (0, -0.10, 1.05), "r": (-8, 0, 0), "s": (1.5, 1.5)},
                            od_low={"s": (1, 1)}, od_neck=(10, 0, 0), od_head=(18, 0, 0), beak=1.0),
               both("arm", (-6, -108, 0)), both("fore", (0, -24, 0)), both("hand", (20, 0, 0)), wings(1.0, 66, 30, 6), BIG, crest(-30, -10), tail(lift=-18), ears(up=-14))
    if u < 0.4:
        return mix(sprung, oben, EASE["out"](u / 0.4))
    k = (u - 0.4) / 0.6
    ab = -62 * pulse(k, 0.55, 0.26)                       # der erste Abschlag: Flügel zusätzlich weit hinunter, der Körper hebt sich
    ziel = add(schlag(0), P(od_wing_r=(0, -ab, 0), od_wing_l=(0, ab, 0), od_body={"p": (0, 0, 0.10 * pulse(k, 0.45, 0.3))}),
               both("arm", (-6, -108, 0)), both("fore", (0, -24, 0)))      # Arme bleiben oben, bis die Hände an den Krallen sind
    return mix(oben, ziel, EASE["io"](k))


@clip("FlyLand", 14, loop=False)
def fly_land(f):
    """Absetzen: Marlo federt in die Hocke, Odette bremst mit hochgerissenen Flügeln, lässt los und schlüpft zurück in den Rucksack."""
    u = f / 13.0
    hocke = add(P(ik=1, hips={"p": (0, 0, -0.22), "r": (-8, 0, 0)}, spine=(-8, 0, 0), chest=(-4, 0, 0), head=(14, 0, 0), mouth=0.9,
                  od_body={"p": (0, -0.06, 0.95), "r": (-4, 0, 0), "s": (1.45, 1.45)}, od_low={"s": (1, 1)}, od_neck=(8, 0, 0), od_head=(10, 0, 0), beak=0.6),
                both("arm", (26, -44, 0)), both("fore", (34, 0, 0)), wings(1.0, 58, 26, 4), BIG, crest(-26, -8), tail(lift=18, curl=6), ears(up=10))
    if u < 0.38:
        return mix(gleiten(0), hocke, EASE["out"](u / 0.38))
    return mix(hocke, P(ik=1), EASE["io"]((u - 0.38) / 0.62))
