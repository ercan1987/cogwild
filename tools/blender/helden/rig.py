"""Skelett des Spiel-Duos (Marlo mit Odette im Rucksack). Alle Maße in Marlos Bau-Maßen (Blick nach -y, seine rechte Seite x < 0);
build_helden dreht am Ende alles um 180°. Viele Gelenke, damit sich die Figur weich bewegt: Rumpf in drei Teilen (Becken, Bauch,
Brust), Hals, Knie, sechs Schweifglieder, Ohren, Hut, Odettes Hals und Schopf. Die Gewichte dazu rechnet skin.py."""
import math

import numpy as np

import limbs
import pack

OD_SCALE, OD_SEAT, OD_AT, OD_LEAN, OD_CUT = 0.6, 0.97, (0.0, 0.56, 1.435), math.radians(16), 0.66   # Odette: Maßstab, Sitzhöhe (ihre Maße),
# Lage des Sitzpunkts am Rucksackrand, Neigung nach hinten, darunter steckt sie im Rucksack (Knochen od_low)
OD_HIP, OD_ANKLE = (0.150, 0.010, 0.34), (0.165, 0.004, 0.046)      # Odettes Bein (ihre Maße, x gespiegelt): Ansatz im Bauchgefieder, Fußgelenk
SIDES = ((-1, "r"), (1, "l"))
TORSO = (0.42, 0.70, 1.02, 1.42)                      # Höhen der Rumpfgelenke: Becken, Bauch, Brust, Hals
HIP, KNEE, ANKLE, TOE = (0.26, 0.03, 0.42), (0.285, -0.03, 0.29), (0.30, 0.0, 0.15), (0.32, -0.27, 0.05)       # Bein (x gespiegelt); das Knie steht vor
TAIL_AT = (0, 1, 2, 3, 4, 5, 7)                       # Stützpunkte des Schweifs (limbs.TAIL), an denen ein Glied beginnt
CREST = ((-0.06, 0.02, 1.68), (-0.17, 0.10, 1.90), (-0.30, 0.27, 1.72))      # Odettes Schopf (ihre Maße): Ansatz, Bogen, Spitze
CONTROLS = ("ctl_mouth", "ctl_beak", "ctl_lid", "ctl_olid")   # Steuerknochen ohne Gewichte: Ihr Weg entlang der eigenen Achse (0..0,1) stellt Marlos Mund,
# Odettes Schnabel, Marlos Lider und Odettes Lider
IK = ("ik_foot_r", "ik_foot_l", "ik_hand_r", "ik_hand_l")      # Hilfsknochen nur beim Backen: Ziele der Füße und Hände (anims.py), kommen nicht ins Modell


def od(q):
    """Punkte in Odettes eigenen Maßen -> Marlos Bau-Maße (verkleinert, nach hinten geneigt, in den Rucksack gesetzt)."""
    q = (np.asarray(q, float) - np.array((0, 0, OD_SEAT))) * OD_SCALE
    c, s = math.cos(OD_LEAN), math.sin(OD_LEAN)
    return np.column_stack([q[..., 0], q[..., 1] * c + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * c]).reshape(q.shape) + np.array(OD_AT)


def side(p, s):
    return (s * p[0], p[1], p[2])


def bones():
    """name -> (Anfang, Ende, Elternknochen)."""
    z = TORSO
    b = {"root": ((0, 0, 0), (0, 0, 0.25), None), "hips": ((0, 0.03, z[0]), (0, 0.03, z[1]), "root"), "spine": ((0, 0.03, z[1]), (0, 0.03, z[2]), "hips"),
         "chest": ((0, 0.04, z[2]), (0, 0.04, z[3]), "spine"), "neck": ((0, 0.04, z[3]), (0, 0.03, 1.58), "chest"), "head": ((0, 0.03, 1.58), (0, 0.03, 2.05), "neck"),
         "hat": ((0, 0.02, 2.20), (0, 0.02, 2.55), "head"), "pack": ((0, pack.GAME_AT[1], 0.78), (0, pack.GAME_AT[1], 1.40), "chest")}
    for i in range(6):
        b[f"tail{i + 1}"] = (limbs.TAIL[TAIL_AT[i]], limbs.TAIL[TAIL_AT[i + 1]], f"tail{i}" if i else "hips")
    for s, n in SIDES:
        a = limbs.ARMS[s]
        tip = np.array(a[4]) + np.array(limbs.HANDS[s][0]) / np.linalg.norm(limbs.HANDS[s][0]) * 0.17
        b |= {f"arm_{n}": (a[0], a[2], "chest"), f"fore_{n}": (a[2], a[4], f"arm_{n}"), f"hand_{n}": (a[4], tuple(tip), f"fore_{n}"),
              f"thigh_{n}": (side(HIP, s), side(KNEE, s), "hips"), f"shin_{n}": (side(KNEE, s), side(ANKLE, s), f"thigh_{n}"),
              f"foot_{n}": (side(ANKLE, s), side(TOE, s), f"shin_{n}"), f"ik_foot_{n}": (side(ANKLE, s), side(TOE, s), "root"),
              f"ik_hand_{n}": (a[4], tuple(tip), "root"),
              f"ear_{n}": ((s * 0.44, 0.02, 1.93), (s * 0.57, 0.02, 2.07), "head")}
    o = lambda *p: tuple(od(np.array(p)))
    b |= {"od_body": (o(0, 0.03, 0.70), o(0, 0.03, 1.13), "pack"), "od_neck": (o(0, 0.03, 1.13), o(0, 0.03, 1.27), "od_body"),
          "od_head": (o(0, 0.03, 1.27), o(0, 0.03, 1.70), "od_neck"), "od_crest1": (o(*CREST[0]), o(*CREST[1]), "od_head"),
          "od_crest2": (o(*CREST[1]), o(*CREST[2]), "od_crest1")}
    for s, n in SIDES:
        b |= {f"od_wing_{n}": (o(s * 0.17, 0.05, 1.22), o(s * 0.60, 0.05, 1.25), "od_body"), f"od_tip_{n}": (o(s * 0.60, 0.05, 1.25), o(s * 1.30, 0.05, 1.40), f"od_wing_{n}")}
    b["od_low"] = (o(0, 0.05, OD_CUT), o(0, 0.05, 0.30), "od_body")      # alles unter dem Rucksackrand: Bauch, Schwanzfedern, Beine
    for s, n in SIDES:                                # (ruht winzig klein im Rucksack und kommt nur beim Fliegen heraus)
        b[f"od_leg_{n}"] = (o(s * OD_HIP[0], OD_HIP[1], OD_HIP[2]), o(s * OD_ANKLE[0], OD_ANKLE[1], OD_ANKLE[2]), "od_low")
    for i, n in enumerate(CONTROLS):
        b[n] = ((0.5 + 0.2 * i, -1.0, 1.0), (0.5 + 0.2 * i, -1.0, 1.1), "root")
    return b
