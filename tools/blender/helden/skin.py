"""Gewichte des Spiel-Duos: Welcher Punkt hängt an welchem Knochen (rig.py). Die Körperteile kommen aus den Formen der Skulptur
(ein Punkt gehört zu dem Teil, dessen Form er am nächsten liegt); lange Teile (Rumpf, Bein, Schweif) werden danach entlang ihrer
Achse weich auf ihre Glieder verteilt, damit sie sich wie ein Schlauch biegen und nicht knicken."""
import numpy as np

import body
import limbs
import pack
from rig import ANKLE, CREST, HIP, KNEE, OD_CUT, SIDES, TAIL_AT, TORSO, side
from sdf import Points, ell, tube


def step(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def soft(fields, sharp=0.03):
    """Abstände je Teil -> Anteile (weicher Übergang, wo zwei Formen gleich nah sind)."""
    names = list(fields)
    d = np.column_stack([fields[n] for n in names]).astype(float)
    w = np.exp(-(d - d.min(1, keepdims=True)) / sharp)
    w[w < 0.02] = 0
    return {n: w[:, i] / w.sum(1) for i, n in enumerate(names)}


def along(p, pts):
    """Lage jedes Punkts entlang eines Linienzugs: 0 am ersten Stützpunkt, k am Stützpunkt k (dazwischen anteilig)."""
    pts = np.asarray(pts, float)
    best, u = np.full(len(p), np.inf), np.zeros(len(p))
    for k in range(len(pts) - 1):
        a, d = pts[k], pts[k + 1] - pts[k]
        t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
        gap = np.linalg.norm(p - (a + t[:, None] * d), axis=1)
        u, best = np.where(gap < best, k + t, u), np.minimum(gap, best)
    return u


def chain(u, joints, names, width):
    """Anteil w an einer Kette verteilen: Glied i reicht von Gelenk i-1 bis Gelenk i (joints = Lagen der inneren Gelenke)."""
    s = [np.ones(len(u))] + [step((u - j) / width + 0.5) for j in joints] + [np.zeros(len(u))]
    return {n: s[i] * (1 - s[i + 1]) for i, n in enumerate(names)}


def spread(w, part, split):
    """Den Anteil des Teils part durch die Aufteilung split (Glied -> Anteil) ersetzen."""
    whole = w.pop(part)
    return w | {n: whole * v for n, v in split.items()}


def torso_split(p, width=0.26):
    return chain(p[:, 2], TORSO[1:3], ("hips", "spine", "chest"), width)


def marlo_fur(p):
    """Fellnetz: Kopf, Ohren, Rumpf in drei Teilen, Beine mit Knie, Füße, Arme, Hände, Schweif in sechs Gliedern."""
    g = Points(p)
    f = {"head": body.skull(g), "torso": np.minimum.reduce([ell(g, *body.CHEST[0]), ell(g, *body.CHEST[1]), ell(g, *body.HIPS[0]), ell(g, *body.HIPS[1])]),
         "tail": tube(g, limbs.TAIL, limbs.TAIL_R, 26)}
    for s, n in SIDES:
        f |= {f"leg_{n}": body.leg(g, s), f"foot_{n}": limbs.foot_field(Points(p * np.array((s, 1, 1)))), f"ear_{n}": body.ear_field(Points(p * np.array((s, 1, 1)))),
              f"arm_{n}": tube(g, limbs.ARMS[s][:3], limbs.THICK[:3], 10), f"fore_{n}": tube(g, limbs.ARMS[s][2:], limbs.THICK[2:], 10), f"hand_{n}": limbs.paw_field(g, s)}
    w = spread(soft(f), "torso", torso_split(p))
    w = spread(w, "tail", chain(along(p, limbs.TAIL), TAIL_AT[1:-1], [f"tail{i + 1}" for i in range(6)], 0.9))
    for s, n in SIDES:
        w = spread(w, f"leg_{n}", chain(along(p, [side(HIP, s), side(KNEE, s), side(ANKLE, s)]), (1.0,), (f"thigh_{n}", f"shin_{n}"), 0.7))
    return w


def marlo_part(name, p):
    """Übrige Netze von Marlo: Kopfteile starr am Kopf, Hut am Hutknochen, Krallen an den Füßen, Rucksack am Rucksackknochen, Gurte und
    Seil am Rumpf."""
    one = np.ones(len(p))
    if name == "Marlo_Hut":
        return {"hat": one}
    if name in ("Marlo_Augen", "Marlo_Mund", "Marlo_Lider"):
        return {"head": one}
    if name == "Marlo_Haut":
        up = p[:, 2] > 1.0
        return {"head": up * one, "foot_r": (~up & (p[:, 0] < 0)) * one, "foot_l": (~up & (p[:, 0] >= 0)) * one}
    c, h = np.array(pack.GAME_AT), np.array(pack.HALF) + np.array((0.09, 0.07, 0.10))
    box = (np.abs(p - c) < h).all(1) & (p[:, 1] > c[1] - pack.HALF[1] - 0.005)
    return {"pack": box * one} | {n: v * ~box for n, v in torso_split(p).items()}


def odette_part(name, q):
    """Odettes Netze (q in ihren eigenen Maßen): Kopf ab dem Hals, Schopf in zwei Gliedern, Flügel ab der Schulter, sonst Körper;
    was unter dem Rucksackrand liegt (Bauch, Schwanz, Beine), hängt an od_low und den Beinknochen."""
    one = np.ones(len(q))
    if name in ("Odette_Augen", "Odette_Mund", "Odette_Lider"):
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
    low = (q[:, 2] < OD_CUT) * one                    # unter dem Rucksackrand: hart getrennt, damit es sich dort verstecken lässt
    leg = low * step((0.40 - q[:, 2]) / 0.12) * step((np.abs(q[:, 0]) - 0.03) / 0.07) * (q[:, 1] < 0.20)      # Beine samt Federhose
    if name == "Odette_Federn":                       # Schwanzfedern gehen nicht mit den Beinen mit
        leg = leg * 0
    w = {"od_head": head, "od_body": (1 - head) * (1 - low), "od_low": low * (1 - leg)}
    for s, n in SIDES:
        w[f"od_leg_{n}"] = leg * (q[:, 0] * s > 0)
    if name == "Odette_Federn":                       # der Schopf: alles über dem Scheitel, weich vom Ansatz zur Spitze
        d = np.linalg.norm(q - np.array(CREST[0]), axis=1) * (q[:, 2] > 1.3)
        c1, c2 = step((d - 0.04) / 0.10), step((d - 0.20) / 0.16)
        w |= {"od_head": head * (1 - c1), "od_crest1": head * c1 * (1 - c2), "od_crest2": head * c1 * c2}
    return w
