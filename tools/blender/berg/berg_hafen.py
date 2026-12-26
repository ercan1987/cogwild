"""Bauteile der ersten Zone (Ankunftsbucht und Muschelhafen): das gesunkene Schiff in der Bucht mit Mastkorb über dem Wasser,
der Ausguck auf dem Hafenkran – und der Schraubwichtel (eigenes Modell, neue Sammelsache). Orte: berg_orte.py.
Blender-Achsen: x Osten, y Norden (= -z der Welt), z Höhe."""
import numpy as np

import dinge
from dinge import BRASS0, BRASS1, CLOTH, CLOTH_A, CLOTH_B, ROPE, WOOD0, WOOD1, WOOD2, Build
from pflanzen import lin

import math

import berg_orte as O
import berg_weg as W

ALGE = lin("#3f6a4a")
ROT, HAUT0, HAUT1, HOSE0, HOSE1 = lin("#d9503a"), lin("#e6b48a"), lin("#ffe0bd"), lin("#1f8f96"), lin("#74d6cc")


def bl(x, y, z):
    return np.array([x, -z, y], float)


def wrack(b):
    """Gesunkenes Schiff: Kiel, Rumpfplanken (an Steuerbord klafft ein Loch – der Einstieg), halbes Deck über dem Laderaum mit der
    Truhe, Bugspriet. Der Mast steht noch und trägt über dem Wasser einen Mastkorb und ein zerrissenes Segel."""
    w = O.wrack()
    lang, breit, n = w["lang"], w["breit"], 9
    holz0, holz1 = WOOD0 * 0.7 + ALGE * 0.3, WOOD1 * 0.65 + ALGE * 0.35
    b.push(bl(w["x"], w["grund"] - 0.2, w["z"]), yaw=w["yaw"])
    wasser = -(w["grund"] - 0.2)                                # Höhe des Meeresspiegels über dem Kiel
    b.solid = True
    b.box((0, 0, 0.35), (lang, 0.6, 0.7), holz0)
    for k in range(n):
        x = -lang / 2 + (k + 0.5) * lang / n
        schmal = 1.0 - 0.5 * abs(2 * (k + 0.5) / n - 1) ** 2.2
        for seite in (-1, 1):
            if seite > 0 and k in (2, 3, 4):                    # Loch im Rumpf: hier taucht man hinein
                continue
            b.push((x, seite * breit / 2 * schmal * 0.88, 2.0), roll=-seite * 0.3)
            b.box((0, 0, 0), (lang / n * 0.97, 0.22, 3.6), holz0 + (holz1 - holz0) * (0.3 + 0.5 * ((k * 7 + seite) % 3) / 2))
            b.pop()
    b.box((-lang / 4 - 0.2, 0, 3.8), (lang / 2 - 1.0, breit * 0.9, 0.2), holz1)      # Achterdeck: darunter 2,9 m hoher Laderaum mit der Truhe
    mx = w["mast_lokal"]
    b.tube([(mx, 0, 0.5), (mx, 0, wasser + 5.8)], [0.34, 0.2], 7, WOOD0, WOOD1)       # Mast
    korb = wasser + w["korb"]
    b.lathe([(0.2, korb - 0.18), (1.45, korb - 0.18), (1.45, korb), (0.2, korb)], 10, WOOD0, WOOD2, centre=(mx, 0, 0))
    b.solid = False
    b.lathe([(1.45, korb), (1.6, korb + 0.45), (1.5, korb + 0.45), (1.38, korb)], 10, WOOD0, WOOD1, centre=(mx, 0, 0))
    for k in range(n + 1):                                      # Spanten
        x = -lang / 2 + k * lang / n
        schmal = 1.0 - 0.5 * abs(2 * k / n - 1) ** 2.2
        for seite in (-1, 1):
            b.tube([(x, 0, 0.5), (x, seite * breit / 2 * schmal * 0.7, 0.9), (x, seite * breit / 2 * schmal * 1.08, 4.3)], [0.16, 0.14, 0.1], 4, holz0, holz1)
    b.tube([(lang / 2 - 0.6, 0, 3.2), (lang / 2 + 3.2, 0, 4.8)], [0.2, 0.1], 5, holz0, holz1)
    b.tube([(mx, -2.9, wasser + 5.0), (mx, 2.9, wasser + 5.0)], [0.11, 0.11], 5, WOOD0, WOOD1)                   # Rah
    for k, y in enumerate(np.linspace(-2.4, 2.4, 6)):           # zerrissenes Streifensegel
        tief = 2.6 - 1.1 * ((k * 5) % 3) / 2
        b.box((mx + 0.12, y, wasser + 5.0 - tief / 2), (0.05, 0.9, tief), CLOTH_A if k % 2 else CLOTH_B, CLOTH)
    b.tube([(mx, 0, wasser + 5.8), (mx, 0, wasser + 6.6)], [0.05, 0.03], 4, BRASS0, BRASS1)
    b.box((mx + 0.5, 0, wasser + 6.35), (1.0, 0.04, 0.5), ROT, CLOTH)
    b.pop()


def ausguck(b):
    """Plattform oben auf dem Pfosten des Hafenkrans (man klettert den Pfosten hinauf)."""
    h = O.hafen()
    x, y, z = h["kran"]
    b.push(bl(x, y - 0.3, z))
    hoch = 3.8 * h["kran_s"]
    b.solid = True
    b.lathe([(0.3, hoch - 0.2), (1.6, hoch - 0.2), (1.6, hoch), (0.3, hoch)], 10, WOOD0, WOOD2)
    b.solid = False
    for q in np.linspace(0, 2 * np.pi, 7)[:-1]:
        b.tube([(1.5 * np.cos(q), 1.5 * np.sin(q), hoch), (1.5 * np.cos(q), 1.5 * np.sin(q), hoch + 0.7)], [0.06, 0.05], 4, WOOD0, WOOD1)
    b.tube([(1.5 * np.cos(q), 1.5 * np.sin(q), hoch + 0.7) for q in np.linspace(0, 2 * np.pi, 13)], [0.035] * 13, 3, ROPE * 0.8, ROPE)
    b.pop()


def riff(b):
    """Rostzanges Riff: Plankensteg vom Weststrand auf die Felsplatte, rundum Pfähle mit roten Wimpeln."""
    import berg_bauten
    k = next(q for q in W.KLOETZE if q.zweck == "riff")
    weit = math.hypot(k.x, k.z)
    aussen = (k.x / weit, k.z / weit)
    sx, sy, sz = O.strand(160.0, 3.0)
    berg_bauten.steg(b, bl(sx, sy + 0.5, sz), bl(k.x - aussen[0] * k.rx * 0.82, k.top + 0.12, k.z - aussen[1] * k.rx * 0.82), 2.6, np.random.default_rng(9))
    for n in range(8):
        q = n * math.tau / 8 + 0.3
        x, z = k.x + 11.8 * math.cos(q), k.z + 11.8 * math.sin(q)
        b.push(bl(x, k.top - 0.2, z), yaw=-q)
        b.solid = True
        b.tube([(0, 0, 0), (0, 0, 4.2)], [0.2, 0.13], 5, WOOD0, WOOD1)
        b.solid = False
        b.box((0.0, 0.55, 3.75), (0.05, 1.0, 0.55), ROT if n % 2 else CLOTH_B, CLOTH)
        b.pop()


def bauten(b):
    wrack(b)
    ausguck(b)
    riff(b)


def wichtel():
    """Schraubwichtel (0,95 m): runder Kerl in türkiser Latzhose mit weißem Bart, als Hut ein großer Messing-Schraubenkopf mit
    Schlitz, in der Hand ein Schraubenschlüssel. Gesicht zeigt nach +y (im Spiel -z); die Augen setzt die Szene."""
    dinge.LIGHT, dinge.HARD = False, None
    b = Build()
    for seite in (-0.13, 0.13):
        b.box((seite, 0.05, 0.06), (0.17, 0.28, 0.12), lin("#5a3a1c"))
    b.lathe([(0.0, 0.1), (0.27, 0.12), (0.31, 0.3), (0.25, 0.5), (0.12, 0.56)], 12, HOSE0, HOSE1)
    b.lathe([(0.0, 0.34), (0.17, 0.44), (0.2, 0.58), (0.0, 0.6)], 10, lin("#e8e4dc"), lin("#ffffff"), centre=(0, 0.1, 0))      # Bart
    b.lathe([(0.0, 0.5), (0.2, 0.54), (0.25, 0.68), (0.2, 0.8), (0.0, 0.84)], 12, HAUT0, HAUT1)
    b.lathe([(0.0, -0.06), (0.07, 0.0), (0.0, 0.06)], 8, ROT * 0.9, ROT * 1.2, centre=(0, 0.25, 0.64))
    b.lathe([(0.0, 0.79), (0.36, 0.8), (0.38, 0.87), (0.31, 0.96), (0.0, 0.98)], 14, BRASS0, BRASS1, 1.0)      # Schraubenkopf als Hut
    b.box((0, 0, 0.975), (0.56, 0.08, 0.05), lin("#4a3312"), 1.0)
    for seite in (-1, 1):
        b.tube([(seite * 0.27, 0.0, 0.44), (seite * 0.4, 0.1, 0.34)], [0.055, 0.05], 6, HAUT0, HAUT1)
    b.tube([(0.4, 0.1, 0.3), (0.44, 0.14, 0.62)], [0.03, 0.03], 5, BRASS0, BRASS1)      # Schraubenschlüssel
    b.box((0.445, 0.145, 0.66), (0.13, 0.04, 0.1), BRASS1, 1.0)
    return b.data()
