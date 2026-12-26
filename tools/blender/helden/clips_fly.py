"""Fliegen: Odette steigt aus dem Rucksack, wird groß, packt Marlos Hände mit den Krallen und trägt ihn mit kräftigen Flügelschlägen.
Sie liegt dabei nach vorn geneigt in der Luft wie ein Greifvogel mit Beute, die Beine zeigen nach unten; Marlo hängt leicht nach hinten
gelehnt darunter, die Arme nach oben gestreckt – so liegen seine Hände vor der Hutkrempe und unter ihrem Bauch.
Gerechnet wird rückwärts: Erst steht fest, wo Marlos Handgelenke hinreichen, daraus folgt, wo Odette schwebt."""
import numpy as np

import rig
from anims import clip
from motion import P, add, swing, wave
from parts import crest, ears, grip, tail, wings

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


@clip("Fly", 24)
def fly(f):
    w, a = swing(f, 12), swing(f, 24)                 # w: Flügelschlag (zweieinhalb je Sekunde), a: Marlo pendelt darunter halb so schnell
    hub = swing(f, 12, -0.2)                          # der Körper hebt sich kurz nach dem Abschlag
    lean = LEAN + 4 * swing(f, 24, 0.15)
    hold = carry(lean, PITCH + 7 * w, (0.02 * hub, 0.05 * hub))
    odette = add(P(od_neck=(22, 0, 0), od_head=(24 - 7 * w, 0, 6 * a), beak=0.75 + 0.25 * w), wings(1.0, -8 + 66 * w, 36 * swing(f, 12, -0.18), 8),
                 P(od_wing_r={"s": (WING, 1.1)}, od_wing_l={"s": (WING, 1.1)}),
                 crest(24 - 20 * w, 16 * swing(f, 12, -0.2)))
    marlo = P(ik=0, ik_arm=1, hips={"p": (0, 0.01 * hub, 0.035 * swing(f, 12, -0.32)), "r": (lean, 0, 5 * a)}, neck=(4, 0, 0), head=(10 + 4 * hub, 0, 6 * swing(f, 24, 0.2)),
              hat={"p": (0, 0, 0.01), "r": (-6 + 4 * hub, 0, 0)}, hand_r=(-30, 0, 0), hand_l=(-30, 0, 0), mouth=0.9,
              arm_r={"s": (ARM, 1)}, arm_l={"s": (ARM, 1)}, fore_r={"s": (ARM, 1)}, fore_l={"s": (ARM, 1)},
              thigh_r=(-lean + 14 + 16 * a, -4, -8), thigh_l=(-lean + 14 - 16 * a, 4, 8), shin_r=(-26 - 10 * a, 0, 0), shin_l=(-26 + 10 * a, 0, 0),
              foot_r=(-34, 0, 0), foot_l=(-34, 0, 0))
    return add(hold, odette, marlo, tail(lift=-lean - 6 + 10 * swing(f, 24, 0.2), curl=2), wave("tail", 6, f, 24, 6.0, grow=1.3, step=0.14), ears(back=14 + 6 * hub))
