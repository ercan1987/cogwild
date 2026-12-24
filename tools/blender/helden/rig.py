"""Skelett und Gewichte des Spiel-Duos (Marlo mit Odette im Rucksack). Alle Maße in Marlos Bau-Maßen (Blick nach -y, seine rechte
Seite x < 0); build_helden dreht am Ende alles um 180°. Die Gewichte kommen aus den Formen der Skulptur: Jeder Punkt gehört zu den
Knochen, deren Form er am nächsten liegt – so verlaufen die Übergänge genau dort, wo auch die Skulptur verschmilzt."""
import math

import numpy as np

import body
import limbs
import pack
from sdf import Points, ell, tube

OD_SCALE, OD_SEAT, OD_AT, OD_LEAN, OD_CUT = 0.6, 0.97, (0.0, 0.56, 1.435), math.radians(16), 0.66   # Odette: Maßstab, Sitzhöhe (ihre Maße),
# Lage des Sitzpunkts am Rucksackrand, Neigung nach hinten, darunter wird sie abgeschnitten (steckt im Rucksack)
SIDES = ((-1, "r"), (1, "l"))


def od(q):
    """Punkte in Odettes eigenen Maßen -> Marlos Bau-Maße (verkleinert, nach hinten geneigt, in den Rucksack gesetzt)."""
    q = (np.asarray(q, float) - np.array((0, 0, OD_SEAT))) * OD_SCALE
    c, s = math.cos(OD_LEAN), math.sin(OD_LEAN)
    return np.column_stack([q[..., 0], q[..., 1] * c + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * c]).reshape(q.shape) + np.array(OD_AT)


def bones():
    """name -> (Anfang, Ende, Elternknochen)."""
    b = {"root": ((0, 0, 0), (0, 0, 0.25), None), "hips": ((0, 0.03, 0.45), (0, 0.03, 0.80), "root"), "chest": ((0, 0.04, 0.80), (0, 0.04, 1.45), "hips"),
         "head": ((0, 0.03, 1.52), (0, 0.03, 2.00), "chest"), "tail": (limbs.TAIL[0], limbs.TAIL[2], "hips"), "tail2": (limbs.TAIL[2], limbs.TAIL[4], "tail"),
         "tail3": (limbs.TAIL[4], limbs.TAIL[7], "tail2"), "pack": ((0, pack.GAME_AT[1], 0.78), (0, pack.GAME_AT[1], 1.40), "chest")}
    for s, n in SIDES:
        a = limbs.ARMS[s]
        tip = np.array(a[4]) + np.array(limbs.HANDS[s][0]) / np.linalg.norm(limbs.HANDS[s][0]) * 0.17
        b |= {f"arm_{n}": (a[0], a[2], "chest"), f"fore_{n}": (a[2], a[4], f"arm_{n}"), f"hand_{n}": (a[4], tuple(tip), f"fore_{n}"),
              f"leg_{n}": ((s * 0.26, 0.03, 0.45), (s * 0.30, 0.0, 0.13), "hips"), f"foot_{n}": ((s * 0.30, 0.0, 0.13), (s * 0.32, -0.27, 0.05), f"leg_{n}")}
    o = lambda *p: tuple(od(np.array(p)))
    b |= {"od_body": (o(0, 0.03, 0.70), o(0, 0.03, 1.15), "pack"), "od_head": (o(0, 0.03, 1.27), o(0, 0.03, 1.70), "od_body")}
    for s, n in SIDES:
        b |= {f"od_wing_{n}": (o(s * 0.17, 0.05, 1.22), o(s * 0.60, 0.05, 1.25), "od_body"), f"od_tip_{n}": (o(s * 0.60, 0.05, 1.25), o(s * 1.30, 0.05, 1.40), f"od_wing_{n}")}
    return b


def soft(fields, sharp=0.03):
    """Abstände je Knochen -> Gewichte (höchstens vier je Punkt)."""
    names = list(fields)
    d = np.column_stack([fields[n] for n in names]).astype(float)
    w = np.exp(-(d - d.min(1, keepdims=True)) / sharp)
    w[w < np.sort(w, 1)[:, -min(4, len(names))][:, None]] = 0
    w[w < 0.02] = 0
    return {n: w[:, i] / w.sum(1) for i, n in enumerate(names)}


def marlo_fur(p):
    """Fellnetz: Kopf, Brust, Becken, Beine, Füße, Arme, Hände, Schweif."""
    g = Points(p)
    f = {"head": np.minimum(body.skull(g), body.ear_field(Points(np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])))),
         "chest": np.minimum(ell(g, *body.CHEST[0]), ell(g, *body.CHEST[1])), "hips": np.minimum(ell(g, *body.HIPS[0]), ell(g, *body.HIPS[1])),
         "tail": tube(g, limbs.TAIL[:3], limbs.TAIL_R[:3], 10), "tail2": tube(g, limbs.TAIL[2:5], limbs.TAIL_R[2:5], 10), "tail3": tube(g, limbs.TAIL[4:], limbs.TAIL_R[4:], 12)}
    for s, n in SIDES:
        f |= {f"leg_{n}": body.leg(g, s), f"foot_{n}": limbs.foot_field(Points(p * np.array((s, 1, 1)))), f"arm_{n}": tube(g, limbs.ARMS[s][:3], limbs.THICK[:3], 10),
              f"fore_{n}": tube(g, limbs.ARMS[s][2:], limbs.THICK[2:], 10), f"hand_{n}": limbs.paw_field(g, s)}
    return soft(f)


def marlo_part(name, p):
    """Übrige Netze von Marlo: Kopfteile starr am Kopf, Krallen an den Füßen, Rucksack am Rucksackknochen, Gurte und Seil an Brust und Becken."""
    one = np.ones(len(p))
    if name in ("Marlo_Augen", "Marlo_Hut", "Marlo_Mund"):
        return {"head": one}
    if name == "Marlo_Haut":
        up = p[:, 2] > 1.0
        return {"head": up * one, "foot_r": (~up & (p[:, 0] < 0)) * one, "foot_l": (~up & (p[:, 0] >= 0)) * one}
    c, h = np.array(pack.GAME_AT), np.array(pack.HALF) + np.array((0.09, 0.07, 0.10))
    box = (np.abs(p - c) < h).all(1) & (p[:, 1] > c[1] - pack.HALF[1] - 0.005)
    g = Points(p)
    w = soft({"chest": np.minimum(ell(g, *body.CHEST[0]), ell(g, *body.CHEST[1])), "hips": np.minimum(ell(g, *body.HIPS[0]), ell(g, *body.HIPS[1]))}, 0.06)
    return {"pack": box * one, "chest": w["chest"] * ~box, "hips": w["hips"] * ~box}


def odette_part(name, q):
    """Odettes Netze (q in ihren eigenen Maßen): Kopf ab dem Hals, Flügel ab der Schulter, sonst Körper."""
    step = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    one = np.ones(len(q))
    if name in ("Odette_Augen", "Odette_Mund"):
        return {"od_head": one}
    if name.startswith("Odette_Fliegt"):
        ax = np.abs(q[:, 0])
        wing, tip = step((ax - 0.14) / 0.10), step((ax - 0.54) / 0.12)
        w = {"od_body": 1 - wing}
        for s, n in SIDES:
            mine = (q[:, 0] * s > 0) * one
            w |= {f"od_wing_{n}": wing * (1 - tip) * mine, f"od_tip_{n}": wing * tip * mine}
        return w
    head = step((q[:, 2] - 1.16) / 0.14)
    return {"od_head": head, "od_body": 1 - head}
