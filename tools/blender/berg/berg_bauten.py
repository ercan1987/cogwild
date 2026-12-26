"""Bauten des Bergs – die Erkennungszeichen der Gürtel aus den Konzeptbildern (docs/konzept/level/kk3/), als gemalte Netze im Stil
der Grafikprobe: Ankunftssteg mit Boot, Pfahlhafen und Leuchtturm; Windmühlen und Hof auf den Terrassen; Riesenbäume mit
Baumhäusern; Wasserfälle mit Becken; Stollentore, Kräne und große Messingräder am Bergwerk; Blitzableiter, Horste und der
Wolkenring; oben der Uhrturm mit der Glocke. Orte kommen aus berg_weg (Zweck der Balkone). Alles Feste wird beim Bauen als
Stoßfläche gesammelt (b.solid). Blender-Achsen: x Osten, y Norden (= -z der Welt), z Höhe."""
import math

import numpy as np

import dinge
import orte
import pflanzen
from dinge import BRASS0, BRASS1, CLOTH, CLOTH_A, CLOTH_B, ROOF, ROPE, STONE, WOOD0, WOOD1, WOOD2, Build
from orte import BARK0, BARK1, GLOW, LEAF0, LEAF1, RED0, RED1, STONE0, STONE1, ball, barrel, bunting, crate, rope
from pflanzen import lin

import berg_form as F
import berg_grotte
import berg_grotte_bau
import berg_hafen
import berg_orte
import berg_weg as W

FELD0, FELD1, STROH0, STROH1 = lin("#8f7f68"), lin("#b8a88c"), lin("#b98a34"), lin("#f0d27c")
DUNKEL, FENSTER, WEISS, SCHATTEN = lin("#3a2a1c"), lin("#ffd98a") * 1.4, lin("#ffffff") * 1.25, lin("#dfe8ff")
KRONE0, KRONE1 = lin("#3f8a2a"), lin("#b4dc50")           # Laub der Riesenbäume: von unten gesehen noch hell genug
MUSCHEL = [(lin("#e58a9a"), lin("#ffd0d4")), (lin("#e0a24a"), lin("#ffe6a0")), (lin("#c98ad0"), lin("#f1d0f4")), (lin("#e8674a"), lin("#ffc0a0"))]
DREH = []                                                  # Teile, die sich drehen: (Name, Netz, Ort, Drehung)


def bl(x, y, z):
    """Weltpunkt (x, Höhe, z) -> Blender-Achsen."""
    return np.array([x, -z, y], float)


def auf(a, weit=0.58, seite=0.0, hoch=0.0, frei=3.0, rand=1.3):
    """Ort auf einem Anbau: (Punkt in Blender-Achsen auf seiner Lauffläche, Drehung mit +x nach außen). weit = Anteil der Tiefe ab
    der Wand; auf schmalen Balkonen rückt der Ort nach außen, bis er frei Meter neben dem Hauptweg liegt (höchstens bis rand Meter
    vor die Kante) – so steht nichts im Weg."""
    th = a.mitte + a.halb * seite
    x, z = a.stufe.punkt(th, 1.0, a.y0)
    vor = float(a.vor(x, z))
    weg = min(W.SPUR, a.tiefe * 0.5)
    x, z = a.stufe.punkt(th, max(vor * weit, 1.5, min(weg + frei, vor - rand) if weit > 0.3 else 0.0), a.y0)
    return bl(x, float(W.hoehe(x, z, a.y0 + 2.5)) + hoch, z), -math.radians(th)


def muehle(b, at, yaw, s=2.0):
    """Windmühle: gekalkter Rumpf auf Feldsteinsockel, Umgang, rote Schindelhaube; die Flügel drehen sich (eigenes Netz)."""
    b.push(at - [0, 0, 0.4], yaw=yaw)
    b.solid = True
    b.lathe([(2.4 * s, 0.0), (2.34 * s, 0.55 * s), (2.1 * s, 0.62 * s)], 14, FELD0, FELD1, STONE, wob=0.03)
    b.lathe([(2.1 * s, 0.55 * s), (2.06 * s, 1.8 * s), (1.72 * s, 3.6 * s), (1.52 * s, 5.0 * s), (1.62 * s, 5.9 * s)], 14, STONE0, STONE1, STONE, wob=0.02)
    b.lathe([(1.84 * s, 2.78 * s), (2.75 * s, 2.82 * s), (2.75 * s, 2.94 * s), (1.84 * s, 2.94 * s)], 14, WOOD0, WOOD1)
    b.solid = False
    b.lathe([(2.32 * s, 5.52 * s), (2.0 * s, 6.12 * s), (2.08 * s, 6.14 * s), (1.5 * s, 6.9 * s), (1.58 * s, 6.92 * s), (0.95 * s, 7.55 * s), (1.0 * s, 7.57 * s), (0.0, 8.15 * s)],
            14, RED0, RED1, ROOF, wob=0.03)
    for q in np.linspace(0, 2 * np.pi, 13)[:-1]:
        b.tube([(2.66 * s * np.cos(q), 2.66 * s * np.sin(q), 2.9 * s), (2.66 * s * np.cos(q), 2.66 * s * np.sin(q), 3.5 * s)], [0.07, 0.06], 4, WOOD0, WOOD1)
    b.tube([(2.66 * s * np.cos(q), 2.66 * s * np.sin(q), 3.48 * s) for q in np.linspace(0, 2 * np.pi, 25)], [0.05] * 25, 4, WOOD1, WOOD1)
    b.tube([(0, 0, 8.1 * s), (0, 0, 9.1 * s)], [0.06, 0.04], 4, BRASS0, BRASS1)
    b.add([(0, 0, 9.05 * s), (0, 0, 8.65 * s), (0.8 * s, 0.05, 8.85 * s)], [(0, 1, 2)], [np.append(CLOTH_A, CLOTH)] * 3)
    b.push(yaw=1.0)
    b.box((2.04 * s, 0, 1.45 * s), (0.3, 0.95 * s, 1.9 * s), DUNKEL)
    b.box((2.02 * s, 0, 2.48 * s), (0.36, 1.15 * s, 0.16 * s), WOOD1)
    b.pop()
    for turn, h in ((1.0, 4.3), (-1.1, 3.2), (2.6, 3.6)):
        b.push(yaw=turn)
        b.box(((1.78 - 0.1 * (h - 3)) * s, 0, h * s), (0.3, 0.5 * s, 0.7 * s), lin("#39465e"))
        b.pop()
    b.tube([(1.0 * s, 0, 5.3 * s), (2.5 * s, 0, 5.3 * s)], [0.17 * s, 0.13 * s], 7, WOOD0, WOOD1)
    b.pop()
    f = Build()                                            # Flügelkreuz, flach um die z-Achse gebaut
    f.lathe([(0, -0.14 * s), (0.32 * s, -0.14 * s), (0.32 * s, 0.12 * s), (0.18 * s, 0.30 * s), (0, 0.30 * s)], 10, WOOD0, WOOD1)
    for k in range(4):
        f.push(yaw=np.pi / 2 * k + 0.3)
        f.box((2.3 * s, 0, 0.05 * s), (4.4 * s, 0.13 * s, 0.11 * s), WOOD1)
        f.box((2.75 * s, 0.60 * s, 0.03 * s), (3.3 * s, 0.06 * s, 0.05 * s), WOOD0)
        for j in range(6):
            f.box(((1.25 + 0.6 * j) * s, 0.31 * s, 0.03 * s), (0.06 * s, 0.60 * s, 0.04 * s), WOOD0)
        f.add(np.array([(1.1, 0.06, 0.0), (4.35, 0.06, 0.0), (4.35, 0.60, -0.07), (1.1, 0.60, -0.07)]) * s, [(0, 1, 2, 3)],
              [np.append(CLOTH_B * 0.97, CLOTH)] * 2 + [np.append(CLOTH_B * 0.80, CLOTH)] * 2)
        f.pop()
    nabe = at + np.array([2.55 * s * np.cos(yaw), 2.55 * s * np.sin(yaw), 5.3 * s - 0.4])
    DREH.append((f"Muehle{len(DREH)}", f.data(), tuple(nabe), (np.pi / 2, 0, yaw + np.pi / 2)))


def haus(b, at, yaw, r=2.6, hoch=2.6, dach=(STROH0, STROH1), fest=True):
    """Runde Hütte mit Kegeldach, Tür und leuchtendem Fenster."""
    b.push(at, yaw=yaw)
    b.solid = fest
    b.lathe([(r, 0.0), (r * 0.96, hoch)], 12, WOOD1 * 0.8, WOOD2)
    b.lathe([(r * 1.45, hoch * 0.82), (r * 0.9, hoch + r * 0.55), (r * 0.35, hoch + r * 1.05), (0.0, hoch + r * 1.3)], 12, dach[0], dach[1], ROOF, wob=0.06)      # auch das Dach ist fest
    b.solid = False
    b.box((r * 0.97, 0, hoch * 0.42), (0.16, r * 0.55, hoch * 0.84), DUNKEL)
    b.push(yaw=1.4)
    b.box((r * 0.97, 0, hoch * 0.62), (0.14, r * 0.42, hoch * 0.3), FENSTER, CLOTH)
    b.pop()
    b.pop()


def baum(b, laub, at, s=1.0, wohnen=False, seed=0):
    """Riesenbaum: mächtiger Stamm mit Wurzelanlauf, Äste, eine flache, weit ausladende Krone aus Laubballen; auf Wunsch ein
    Baumhaus auf einem Ring um den Stamm."""
    rng = np.random.default_rng(300 + seed)
    hoch, dreh0 = 24.0 * s, rng.uniform(0, 6.28)
    b.push(at - [0, 0, 0.6], yaw=dreh0)
    b.solid = True
    b.lathe([(3.5 * s, 0.0), (2.7 * s, 1.2 * s), (2.3 * s, 3.6 * s), (2.0 * s, 9.0 * s), (1.9 * s, 16.0 * s), (2.1 * s, hoch)], 12, BARK0, BARK1, wob=0.10, seed=float(seed))
    b.solid = False
    krone = []
    for k in range(6):
        q, weit = 2 * np.pi * k / 6 + rng.uniform(-0.3, 0.3), rng.uniform(7.0, 11.0) * s
        ende = np.array([weit * np.cos(q), weit * np.sin(q), hoch + rng.uniform(2.5, 5.5) * s])
        b.tube([(0.5 * s * np.cos(q), 0.5 * s * np.sin(q), hoch - 1.5 * s), ende * [0.5, 0.5, 1.0] + [0, 0, -1.0 * s], ende], [1.1 * s, 0.75 * s, 0.4 * s], 6, BARK0, BARK1)
        krone.append((ende + [0, 0, 1.2 * s], rng.uniform(5.2, 6.6) * s))
    krone += [(np.array([0.0, 0.0, hoch + 7.5 * s]), 7.4 * s), (np.array([2.5 * s, -2.0 * s, hoch + 10.0 * s]), 4.6 * s)]
    if wohnen:
        h = 8.5 * s
        b.solid = True
        b.lathe([(2.0 * s, h - 0.3), (5.6 * s, h - 0.3), (5.6 * s, h), (2.0 * s, h)], 14, WOOD0, WOOD1)
        b.solid = False
        for q in np.linspace(0, 2 * np.pi, 9)[:-1]:
            b.tube([(2.2 * s * np.cos(q), 2.2 * s * np.sin(q), h - 3.2 * s), (5.2 * s * np.cos(q), 5.2 * s * np.sin(q), h - 0.3)], [0.16, 0.13], 5, WOOD0, WOOD1)
            b.tube([(5.45 * s * np.cos(q), 5.45 * s * np.sin(q), h), (5.45 * s * np.cos(q), 5.45 * s * np.sin(q), h + 1.0)], [0.07, 0.06], 4, WOOD0, WOOD1)
        b.tube([(5.45 * s * np.cos(q), 5.45 * s * np.sin(q), h + 1.0) for q in np.linspace(0, 2 * np.pi, 13 if dinge.LIGHT else 25)], [0.045] * (13 if dinge.LIGHT else 25), 4, ROPE * 0.8, ROPE)
        haus(b, np.array([3.6 * s, 0, h]), 0.0, 1.9 * s, 2.3 * s, (RED0, RED1))
        haus(b, np.array([-2.6 * s, 2.6 * s, h]), 2.4, 1.5 * s, 1.9 * s)
    b.pop()
    for i, (p, r) in enumerate(krone):
        mitte = at + dinge.rot(dreh0) @ p - np.array([0, 0, 0.6])
        ball(laub, mitte, r, KRONE0, KRONE1, 8, 14, 0.16, i * 1.7 + seed, 0.25, 0.55)
        for _ in range(0 if dinge.LIGHT else 9):           # Blattbüschel: gezackter Umriss statt glatter Kugel
            d = rng.normal(size=3)
            d[2] = abs(d[2]) * 0.8 - 0.15
            d /= np.linalg.norm(d)
            ort, dreh = mitte + d * r * np.array([0.95, 0.95, 0.52]), np.arctan2(d[1], d[0])
            for wende in (-0.5, 0.0, 0.5):
                laub.blade(ort, dreh + wende, rng.uniform(1.6, 2.4) * s, 0.55 * s, 90 - 70 * d[2], 105 - 40 * d[2], 3, KRONE0 * 1.1, KRONE1 * rng.uniform(0.95, 1.2), round_tip=0.6, fold=0.18, wind=0.7)


def leuchtturm(b, at, s=2.3):
    """Leuchtturm: rot-weiß gebänderter Turm, Umgang, Laterne mit warmem Licht, rotes Dach."""
    b.push(at - [0, 0, 0.5])
    b.solid = True
    hoch, baender = 8.4 * s, 5
    for k in range(baender):
        col = lin("#f3ede0") if k % 2 == 0 else lin("#d9503a")
        b.lathe([((1.8 - 0.6 * k / baender) * s, hoch * k / baender), ((1.8 - 0.6 * (k + 1) / baender) * s, hoch * (k + 1) / baender)], 14, col * 0.92, col, STONE)
    b.lathe([(2.1 * s, -0.4), (2.0 * s, 0.6 * s), (1.82 * s, 0.66 * s)], 14, FELD0, FELD1, STONE)
    b.lathe([(1.2 * s, hoch - 0.1 * s), (1.85 * s, hoch), (1.85 * s, hoch + 0.16 * s), (1.0 * s, hoch + 0.16 * s)], 14, lin("#5b4b40"), lin("#8a7260"))
    b.solid = False
    for q in np.linspace(0, 2 * np.pi, 11)[:-1]:
        b.tube([(1.75 * s * np.cos(q), 1.75 * s * np.sin(q), hoch + 0.1 * s), (1.75 * s * np.cos(q), 1.75 * s * np.sin(q), hoch + 0.75 * s)], [0.07, 0.06], 4, BRASS0, BRASS1)
    b.tube([(1.75 * s * np.cos(q), 1.75 * s * np.sin(q), hoch + 0.75 * s) for q in np.linspace(0, 2 * np.pi, 21)], [0.05] * 21, 4, BRASS0, BRASS1)
    b.lathe([(0.98 * s, hoch + 0.16 * s), (0.98 * s, hoch + 1.45 * s)], 10, GLOW * 0.9, GLOW, CLOTH)
    b.lathe([(1.6 * s, hoch + 1.28 * s), (0.85 * s, hoch + 2.15 * s), (0.0, hoch + 2.9 * s)], 12, RED0, RED1, ROOF)
    b.tube([(0, 0, hoch + 2.85 * s), (0, 0, hoch + 3.55 * s)], [0.07, 0.04], 4, BRASS0, BRASS1)
    b.push(yaw=np.radians(150.0))
    b.box((1.74 * s, 0, 0.95 * s), (0.3, 0.8 * s, 1.7 * s), DUNKEL)
    b.pop()
    b.pop()


PLANKE0, PLANKE1 = lin("#9c7a55"), lin("#c9ab84")       # Bohlen der Stege: von Sonne und Salz gebleichtes Holz


def steg(b, p, q, breit=2.6, rng=None, gelaender=True):
    """Holzsteg auf Pfählen von p nach q (Blender-Achsen, Höhe der Bohlen); fest – man läuft darauf."""
    rng = rng or np.random.default_rng(int(abs(p[0] * 7 + p[1])))
    d = q - p
    lang, yaw = float(np.linalg.norm(d[:2])), float(np.arctan2(d[1], d[0]))
    b.push(p, yaw=yaw)
    b.solid = True
    n = max(2, int(lang / (5.2 if dinge.LIGHT else 0.62)))
    for i in range(n):
        t = (i + 0.5) / n
        b.box((lang * t, rng.uniform(-0.05, 0.05), d[2] * t), (lang / n * 0.92, breit + rng.uniform(-0.12, 0.12), 0.12), PLANKE0 + (PLANKE1 - PLANKE0) * rng.uniform(0.1, 0.9), yaw=rng.uniform(-0.03, 0.03))
    for seite in (-0.42, 0.42):
        b.box((lang / 2, seite * breit, d[2] / 2 - 0.16), (lang, 0.18, 0.22), WOOD0)
    for seite in (-0.5, 0.5):
        letzter = None
        for x in np.arange(1.0, lang, 8.0 if dinge.LIGHT else 3.4):
            oben = np.array([x, seite * (breit + 0.1), d[2] * x / lang + (0.95 if gelaender else 0.12)])
            b.tube([(x, seite * (breit + 0.1), d[2] * x / lang - 5.0), oben], [0.19, 0.15], 6, WOOD0 * 0.8, WOOD1)
            if letzter is not None and gelaender and dinge.LIGHT:
                b.tube([letzter - [0, 0, 0.14], oben - [0, 0, 0.14]], [0.035, 0.035], 3, ROPE * 0.8, ROPE)
            elif letzter is not None and gelaender:
                rope(b, letzter - [0, 0, 0.12], oben - [0, 0, 0.12], 0.10, 0.035)
            letzter = oben
    b.solid = False
    b.pop()


def kran(b, at, yaw, s=1.6):
    """Holzkran mit Messingrad, am Seil hängt eine Kiste."""
    b.push(at - [0, 0, 0.3], yaw=yaw)
    b.solid = True
    b.tube([(0, 0, 0), (0, 0, 3.8 * s)], [0.22 * s, 0.17 * s], 7, WOOD0, WOOD1)
    b.solid = False
    b.tube([(-0.6 * s, 0, 2.9 * s), (3.4 * s, 0.1, 4.7 * s)], [0.15 * s, 0.11 * s], 6, WOOD0, WOOD1)
    b.tube([(0, 0, 1.3 * s), (1.5 * s, 0.05, 3.8 * s)], [0.10 * s, 0.09 * s], 5, WOOD0, WOOD1)
    b.tube([(3.3 * s, 0.1, 4.65 * s), (3.3 * s, 0.1, 2.2 * s)], [0.03, 0.03], 4, ROPE * 0.8, ROPE)
    crate(b, (3.3 * s, 0.1, 1.75 * s), 0.9 * s, 0.5)
    b.push((0, -0.3 * s, 1.3 * s), roll=np.pi / 2)
    b.cog(0.5 * s, 9, 0.09 * s, BRASS0, BRASS1)
    b.pop()
    b.pop()


def stollen(b, at, yaw):
    """Stollentor in der Wand: Balkenrahmen, Messingbogen, dunkles Tor; davor Gleise und eine Lore mit Kristallen."""
    b.push(at, yaw=yaw)
    b.solid = True
    for seite in (-1.9, 1.9):
        b.box((0, seite, 1.8), (0.5, 0.45, 3.6), WOOD0 * 1.1)
    b.box((0, 0, 3.8), (0.6, 4.6, 0.5), WOOD1)
    b.box((-1.9, 0, 1.75), (3.5, 3.4, 3.5), lin("#17120e"))                # dunkler Vorbau: reicht in die Wand, auch wo sie zurückspringt
    b.box((-1.9, 0, 3.7), (3.9, 4.2, 0.3), WOOD0)
    b.solid = False
    b.push((0.32, 0, 2.0), pitch=np.pi / 2)
    b.cog(2.5, 16, 0.16, BRASS0, BRASS1, spokes=0)
    b.pop()
    for seite in (-0.55, 0.55):
        b.box((2.6, seite, 0.06), (5.2, 0.1, 0.1), lin("#6a6a72"), 1.0)
    for x in np.arange(0.4, 5.2, 0.7):
        b.box((x, 0, 0.02), (0.22, 1.6, 0.07), WOOD0)
    b.solid = True
    b.box((3.4, 0, 0.72), (1.7, 1.2, 0.85), WOOD1 * 0.9)
    b.solid = False
    for k, (dx, dy) in enumerate(((3.0, -0.2), (3.5, 0.25), (3.9, -0.15))):
        b.lathe([(0.0, 0.0), (0.28, 0.25), (0.2, 0.75), (0.0, 1.0)], 5, lin("#3fb6c9"), lin("#b9f2ff") * 1.3, CLOTH, (dx, dy, 1.0 + 0.08 * k))
    for seite in (() if dinge.LIGHT else (-0.55, 0.55)):
        for x in (2.9, 3.9):
            b.push((x, seite, 0.3), roll=np.pi / 2)
            b.cog(0.3, 8, 0.1, BRASS0, BRASS1, simple=True)
            b.pop()
    b.pop()


def wandrad(at, yaw, r, zaehne):
    """Großes Messingrad an der Felswand (dreht sich langsam)."""
    c = Build()
    c.cog(r, zaehne, r * 0.16, BRASS0, BRASS1, spokes=6)
    DREH.append((f"Turmrad{len(DREH)}", c.data(), tuple(at), (0.0, np.pi / 2, yaw)))


def blitzableiter(b, at, hoch=9.0):
    b.push(at - [0, 0, 0.3])
    b.solid = True
    b.tube([(0, 0, 0), (0, 0, hoch)], [0.16, 0.07], 6, BRASS0, BRASS1)
    b.solid = False
    b.lathe([(0.0, hoch - 0.2), (0.34, hoch + 0.1), (0.0, hoch + 0.5)], 8, BRASS0, BRASS1, 1.0)
    for z in (hoch * 0.45, hoch * 0.7):
        b.lathe([(0.12, z - 0.12), (0.5, z), (0.12, z + 0.12)], 8, BRASS0, BRASS1, 1.0)
    for q in (0.4, 2.5, 4.6):
        if dinge.LIGHT:
            b.tube([(0, 0, hoch * 0.7), (2.6 * np.cos(q), 2.6 * np.sin(q), 0.1)], [0.025, 0.025], 3, ROPE * 0.8, ROPE)
        else:
            rope(b, (0, 0, hoch * 0.7), (2.6 * np.cos(q), 2.6 * np.sin(q), 0.1), 0.02, 0.025)
    if not dinge.LIGHT:
        bunting(b, (0, 0, hoch * 0.45), (3.4, 1.0, 0.6), 0.08)
    b.pop()


def horst(b, at):
    """Adlerhorst: Kranz aus Ästen mit drei Eiern."""
    b.push(at)
    b.solid = True
    b.lathe([(0.0, 0.0), (1.9, 0.05), (2.3, 0.6), (1.9, 0.95), (1.2, 0.5), (0.0, 0.4)], 10, BARK0 * 0.9, STROH1, wob=0.12, seed=3.0)
    b.solid = False
    for k, (x, y) in enumerate(((0.3, 0.1), (-0.4, 0.3), (0.0, -0.45))):
        ball(b, (x, y, 0.8), 0.36, lin("#e8e2d0"), lin("#fffdf4"), 5, 8, 0.0, float(k), 0.0, 1.25)
    b.pop()


def uhrturm(b, at, s=1.0):
    """Uhrturm auf dem Gipfel: Sockel, Turm mit vier Zifferblättern, offene Glockenstube mit der großen Glocke, rotes Dach."""
    b.push(at - [0, 0, 0.5])
    b.solid = True
    b.lathe([(9.5 * s, 0.0), (9.0 * s, 1.6 * s), (7.4 * s, 1.8 * s)], 16, FELD0, FELD1, STONE, wob=0.02)
    b.lathe([(7.0 * s, 1.7 * s), (6.4 * s, 9.0 * s), (6.0 * s, 16.0 * s), (6.6 * s, 17.0 * s)], 16, STONE0, STONE1, STONE, wob=0.015)
    b.lathe([(6.9 * s, 17.0 * s), (7.6 * s, 17.3 * s), (7.6 * s, 17.9 * s), (5.0 * s, 17.9 * s)], 16, lin("#5b4b40"), lin("#8a7260"))
    b.solid = False
    for k in range(4):                                     # Zifferblätter: Messingrand, helles Blatt, zwei Zeiger
        b.push(yaw=np.pi / 2 * k + 0.6)
        b.push((6.25 * s, 0, 11.5 * s), pitch=np.pi / 2)
        b.lathe([(3.5 * s, 0.0), (3.5 * s, 0.4 * s), (3.0 * s, 0.4 * s)], 20, BRASS0, BRASS1, 1.0)
        b.lathe([(0.0, 0.3 * s), (3.05 * s, 0.3 * s)], 20, lin("#f6eedc"), lin("#fff8e6"), CLOTH)
        b.box((0.0, 1.1 * s, 0.4 * s), (0.34 * s, 2.3 * s, 0.1), DUNKEL)
        b.box((0.75 * s, 0.0, 0.42 * s), (1.6 * s, 0.26 * s, 0.1), DUNKEL)
        for q in np.linspace(0, 2 * np.pi, 13)[:-1]:
            b.box((2.6 * s * np.cos(q), 2.6 * s * np.sin(q), 0.36 * s), (0.3 * s, 0.3 * s, 0.08), BRASS0, 1.0)
        b.pop()
        b.pop()
    b.push(yaw=np.radians(-90.0) + 0.0)
    b.box((6.9 * s, 0, 3.4 * s), (0.5, 3.0 * s, 4.6 * s), DUNKEL)
    b.box((7.0 * s, 0, 5.9 * s), (0.6, 3.6 * s, 0.5 * s), WOOD1)
    b.pop()
    for q in np.linspace(0, 2 * np.pi, 9)[:-1]:            # Glockenstube: acht Säulen
        b.solid = True
        b.lathe([(0.55 * s, 17.9 * s), (0.45 * s, 24.0 * s)], 7, STONE0, STONE1, STONE, (5.6 * s * np.cos(q), 5.6 * s * np.sin(q), 0))
        b.solid = False
    b.lathe([(7.0 * s, 23.6 * s), (6.4 * s, 24.4 * s), (4.6 * s, 27.5 * s), (2.2 * s, 30.2 * s), (0.0, 32.5 * s)], 16, RED0, RED1, ROOF, wob=0.02)
    b.lathe([(0.0, 23.3 * s), (1.0 * s, 23.2 * s), (1.7 * s, 21.9 * s), (2.3 * s, 20.0 * s), (3.1 * s, 19.2 * s), (3.0 * s, 19.0 * s), (0.0, 19.4 * s)], 14, BRASS0 * 0.9, BRASS1, 1.0)
    b.lathe([(0.0, 18.2 * s), (0.5 * s, 18.5 * s), (0.0, 19.3 * s)], 8, BRASS0, BRASS1, 1.0)
    b.tube([(0, 0, 32.3 * s), (0, 0, 36.0 * s)], [0.14, 0.06], 5, BRASS0, BRASS1)
    b.lathe([(0.0, 35.6 * s), (0.5 * s, 36.0 * s), (0.0, 36.5 * s)], 8, BRASS0, BRASS1, 1.0)
    for q in (0.3, 2.4, 4.5):
        bunting(b, (0, 0, 31.0 * s), (9.0 * s * np.cos(q), 9.0 * s * np.sin(q), 18.2 * s), 0.06)
    b.pop()


def wolken(w):
    """Wolkenring unter dem Sturmgrat: flache Bänke aus runden Ballen dicht am Fels, oben weiß, unten bläulich. Der Gipfel mit dem
    Uhrturm ragt darüber hinaus (wie im Gesamtbild)."""
    rng = np.random.default_rng(31)
    st = F.STUFEN[5]
    for k in range(12):
        th, rho, y = k * 30.0 + rng.uniform(-8, 8), rng.uniform(56.0, 84.0), rng.uniform(280.0, 298.0)
        mitte = bl(st.cx + rho * math.cos(math.radians(th)), y, st.cz + rho * math.sin(math.radians(th)))
        for j in range(5):
            r = rng.uniform(6.0, 10.0)
            ball(w, mitte + np.array([rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(-0.6, 1.6)]), r, SCHATTEN, WEISS, 6, 10, 0.12, k + j * 1.3, 0.5, 0.38)


def fall(oben, unten, breit):
    """Band eines Wasserfalls von der Kante oben in das Becken unten. Punktfarbe: R = quer 0..1, G = Länge / 8 m, B = Fallhöhe."""
    aus = unten - oben
    richtung = aus[:2] / max(np.linalg.norm(aus[:2]), 1e-6)
    quer = np.array([-richtung[1], richtung[0], 0.0])
    pts, cols, weg = [], [], 0.0
    us = np.concatenate([[-0.12, -0.05], np.linspace(0.0, 1.0, 14)])
    letzter = None
    for u in us:
        k = max(u, 0.0)
        mitte = oben + np.array([*(richtung * (np.linalg.norm(aus[:2]) * k ** 0.8 + 10.0 * min(u, 0.0))), aus[2] * k ** 1.9 + (0.12 if u < 0 else 0.05)])
        weg += 0.0 if letzter is None else float(np.linalg.norm(mitte - letzter))
        letzter = mitte
        weit = breit * (0.5 + 0.18 * k)
        for q in np.linspace(0, 1, 5):
            pts.append(mitte + quer * (q * 2 - 1) * weit + np.array([*(richtung * 0.3 * np.sin(np.pi * q) * (k > 0)), 0.0]))
            cols.append((q, weg / 8.0, k, 1.0))
    faces = [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(len(us) - 1) for j in range(4)]
    return pts, faces, cols


def teich(mitte, r):
    """Wasserfläche eines Beckens. Punktfarbe wie beim Meer: R = Tiefe / 3, G = Ufernähe."""
    pts, cols, ringe, seg = [tuple(mitte)], [(0.4, 0.0, 0, 1)], 4, 16
    for i in range(1, ringe + 1):
        for s in range(seg):
            a, k = 2 * np.pi * s / seg, i / ringe
            pts.append((mitte[0] + r * k * np.cos(a), mitte[1] + r * k * np.sin(a), mitte[2]))
            cols.append((0.4 * (1 - k ** 2), k ** 3, 0, 1))
    faces = [(0, 1 + s, 1 + (s + 1) % seg) for s in range(seg)]
    faces += [(1 + (i - 1) * seg + s, 1 + i * seg + s, 1 + i * seg + (s + 1) % seg, 1 + (i - 1) * seg + (s + 1) % seg) for i in range(1, ringe) for s in range(seg)]
    return pts, faces, cols


NEBEN, STRANG = 5.6, 4.2                                  # unterster Wasserfall: Abstand seiner Mitte von der Tormitte, seine Breite


def wasser(falls, teiche):
    """Die Wasserfälle der Donnerschlucht: Das Wasser fällt von der Schulter der Schlucht-Stufe über die Kante, landet auf der
    nächsten Fläche darunter (Becken, Schulter), läuft dort bis zur Kante und fällt weiter – bis an den Strand.
    Der unterste Fall ist schmal und fällt in der Kerbe neben dem Tor der Gezeitengrotte herab: Das Tor liegt frei, vom Strand
    aus sieht man es schon von weitem. (Die Kerbe ist nur rund 5 m breit; auf der anderen Seite des Tors steht Fels.)"""
    st = F.STUFEN[3]
    aus = np.array([math.cos(math.radians(F.FALL)), math.sin(math.radians(F.FALL))])
    x, z = st.punkt(F.FALL, -0.6, st.top)
    kante, y = np.array([x, z]), float(W.hoehe(x, z, st.top + 2.5))
    quelle = kante - aus * 4.0
    teiche.add(*teich(bl(quelle[0], float(W.hoehe(*quelle, st.top + 2.5)) + 0.16, quelle[1]), 5.5))
    for _ in range(12):
        ziel = kante + aus * 2.2
        tiefer = float(W.hoehe(*ziel, y - 2.0))
        if tiefer < 5.0:                                   # der letzte Fall auf den Strand: schmal und neben dem Tor
            quer = np.array([-aus[1], aus[0]])
            tx, _ty, tz = berg_grotte.gangpunkt(berg_grotte.WAND)
            mitte = float(np.dot(np.array([tx, tz]) - kante, quer))
            seit = quer * (mitte - math.copysign(NEBEN, mitte))        # auf der Seite des Tors, auf der die Kerbe liegt
            falls.add(*fall(bl(kante[0] + seit[0], y + 0.1, kante[1] + seit[1]), bl(ziel[0] + seit[0], tiefer + 0.15, ziel[1] + seit[1]), STRANG))
            teiche.add(*teich(bl(ziel[0] + seit[0] + aus[0] * 1.2, tiefer + 0.16, ziel[1] + seit[1] + aus[1] * 1.2), 4.8))
            return
        falls.add(*fall(bl(kante[0], y + 0.1, kante[1]), bl(ziel[0], tiefer + 0.15, ziel[1]), 10.0))
        teiche.add(*teich(bl(ziel[0] + aus[0] * 1.0, tiefer + 0.16, ziel[1] + aus[1] * 1.0), 6.5))
        lauf = ziel.copy()                                 # auf dieser Fläche weiter nach außen bis zur Kante
        for _schritt in range(120):
            if float(W.hoehe(*(lauf + aus * 0.5), tiefer + 1.5)) < tiefer - 1.5:
                break
            lauf = lauf + aus * 0.5
        kante, y = lauf - aus * 0.4, tiefer


def hafen(b, rng):
    """Ankunftssteg mit Boot, Pfahlhafen in der Bucht, Leuchtturm mit Brücke."""
    winkel, lang, hoch = W.STEG
    r0 = float(F.ufer(winkel))
    aussen, innen = bl(*_polar(winkel, r0 + lang, hoch)), bl(*_polar(winkel, r0 - 8.0, hoch))
    steg(b, aussen, innen, 3.2, rng)
    b.push(aussen + np.array([4.2, -1.0, -1.2]), yaw=0.4, roll=-0.03)
    b.solid = True
    dinge.boat(b)
    b.solid = False
    b.pop()
    for t in (0.0, 0.33, 0.66, 1.0):
        b.push(aussen + (innen - aussen) * t + np.array([1.9, 0, 0.1]), yaw=1.6)
        dinge.lantern(b)
        b.pop()
    plan = berg_orte.hafen()                                # dieselben Orte nutzt das Level (tools/levelgen/berg/zone_hafen.py)
    rb = float(F.ufer(50.0))
    decks = [(bl(*d["ort"]), d["r"]) for d in plan["decks"]]
    mitte = decks[0][0]
    steg(b, bl(*_polar(57.0, rb - 6.0, 2.2)), mitte + [-5.0, -2.0, 0.0], 2.8, rng)
    for k, (p, r) in enumerate(decks):
        b.push(p)
        b.solid = True
        b.lathe([(0.0, -0.25), (r, -0.25), (r, 0.0), (0.0, 0.0)], 12, WOOD0, WOOD2, wob=0.05, seed=float(k))
        b.solid = False
        for q in np.linspace(0, 2 * np.pi, 8)[:-1] + k:
            b.tube([(r * 0.82 * np.cos(q), r * 0.82 * np.sin(q), -8.0), (r * 0.82 * np.cos(q), r * 0.82 * np.sin(q), -0.1)], [0.26, 0.2], 6, WOOD0 * 0.8, WOOD1)
        b.pop()
        dach = MUSCHEL[k % len(MUSCHEL)]
        haus(b, p + np.array([r * 0.25, r * 0.2, 0.0]), k * 1.7 + 3.4, r * 0.42, 2.6, dach)
        if k:
            steg(b, decks[0][0] + (p - decks[0][0]) / np.linalg.norm((p - decks[0][0])[:2]) * decks[0][1] * 0.9, p - (p - decks[0][0]) / np.linalg.norm((p - decks[0][0])[:2]) * r * 0.9, 2.0, rng)
    kran(b, bl(*plan["kran"]), plan["kran_yaw"], plan["kran_s"])
    for d in ((-2.0, -4.6), (-3.2, -3.4), (4.5, -4.0)):
        barrel(b, mitte + np.array([d[0], d[1], 0.0]))
    fels = next(k for k in W.KLOETZE if k.zweck == "leuchtturm")
    leuchtturm(b, bl(fels.x, float(fels.oben(fels.x, fels.z)), fels.z))
    rl = float(F.ufer(27.0))
    rand = math.hypot(fels.x, fels.z) - fels.rx * 0.72
    steg(b, bl(*_polar(27.0, rl - 4.0, float(F.grund(*_polar(27.0, rl - 4.0, 0)[::2])) + 0.1)), bl(*_polar(27.0, rand, fels.top + 0.15)), 2.6, rng)


def _polar(th, rho, y):
    return rho * math.cos(math.radians(th)), y, rho * math.sin(math.radians(th))


def palme(b, laub, at, seed, hoch=7.5):
    v, f, c = pflanzen.palm(seed, height=hoch, fronds=7 if dinge.LIGHT else 11, simple=dinge.LIGHT, leaf_step=2 if dinge.LIGHT else 1)
    laub.add(np.asarray(v) + at, f, c)
    b.solid = True
    b.tube([at, at + [0, 0, hoch * 0.9]], [0.3, 0.2], 5, BARK0, BARK1)   # fester Kern im Stamm
    b.solid = False


def aufzug(sparsam=False):
    """Aufzugkorb (eigenes kleines Modell, Ursprung in der Mitte der Standfläche): Holzplattform mit Messingrand, darunter der
    Kessel mit Zahnkranz, rechts und links ein Laternenpfosten. Oben offen – er fährt unter dem Ausleger der Schienen hindurch."""
    b, n = Build(), (8 if sparsam else 14)                 # sparsam: weniger Ecken, kein Zahnkranz, keine Laternen (rund 150 statt 1.100 Dreiecke)
    b.lathe([(0.0, 0.0), (2.18, 0.0), (2.3, -0.10), (2.3, -0.34), (1.9, -0.5), (0.0, -0.5)], n, WOOD1, WOOD0)
    for k in range(-3, 4):                                    # Fugen der Bohlen
        b.box((0.0, k * 0.62, 0.005), (4.2 * math.sqrt(max(1.0 - (k * 0.62 / 2.2) ** 2, 0.05)), 0.05, 0.012), WOOD0 * 0.6)
    b.lathe([(2.2, -0.02), (2.38, -0.02), (2.38, 0.14), (2.2, 0.14)], n, BRASS0, BRASS1, 1.0)
    b.lathe([(1.5, -0.5), (1.25, -1.05), (0.55, -1.5), (0.0, -1.6)], n - 2, BRASS0, BRASS1, 1.0)
    if sparsam:
        return b.data()
    b.push((0, 0, -0.78))
    b.cog(1.75, 14, 0.22, BRASS0, BRASS1, simple=True)
    b.pop()
    for seite, dreh in ((2.0, np.pi), (-2.0, 0.0)):
        b.push((0.0, seite, 0.0), yaw=dreh + np.pi / 2)
        dinge.lantern(b)
        b.pop()
    return b.data()


def schienen(b):
    """Führung der Aufzüge: zwei Messingschienen an der Wand vom unteren zum oberen Halt, oben ein Ausleger mit Rad.
    Nicht fest: Die Plattform fährt mit der Figur unter dem Rad hindurch."""
    selbst, b.auto = b.auto, False
    for a in W.AUFZUEGE:
        st = F.STUFEN[a["stufe"]]
        unten, oben = bl(a["x"], a["y0"] - 1.0, a["z"]), bl(a["x"], a["y1"] + 3.2, a["z"])
        quer = np.array([math.sin(math.radians(a["winkel"])), math.cos(math.radians(a["winkel"])), 0.0])
        for seite in (-2.7, 2.7):
            b.tube([unten + quer * seite, oben + quer * seite], [0.20, 0.20], 6, BRASS0, BRASS1)
        b.tube([oben - quer * 2.7, oben + quer * 2.7], [0.22, 0.22], 6, BRASS0, BRASS1)
        ix, iz = st.punkt(a["winkel"], -1.5, st.top)
        innen = bl(ix, a["y1"] + 3.2, iz)
        for seite in (-2.7, 2.7):
            b.tube([oben + quer * seite, innen + quer * seite - [0, 0, 3.4]], [0.16, 0.16], 5, BRASS0, BRASS1)
        if not dinge.LIGHT:
            b.push(oben, yaw=-math.radians(a["winkel"]), roll=np.pi / 2)
            b.cog(1.3, 12, 0.2, BRASS0, BRASS1)
            b.pop()
    b.auto = selbst


def objekte(sparsam, roh):
    """Alle Bauten als Blender-Objekte: Bauten (gemalt), Laub, Wasserfall, Teich, Wolken, drehende Teile und die Stoßflächen."""
    dinge.LIGHT, dinge.HARD = sparsam, Build()
    DREH.clear()
    b, laub, falls, teiche, wolke = Build(), Build(), Build(), Build(), Build()
    b.auto = True                                          # mit dem Flug kommt man überallhin: Alles Massive ist fest (Dächer, Plattformen, Türme)
    rng = np.random.default_rng(5)
    hafen(b, rng)
    berg_hafen.bauten(b)
    wasser(falls, teiche)
    grotte = Build()                                       # eigenes Netz: Das Innere der Grotte wird nur aus der Nähe gezeichnet
    berg_grotte_bau.bauten(b, grotte)
    schienen(b)
    wolken(wolke)
    for k in range(5 if sparsam else 9):                   # Palmen am Strand
        th = (70.0, 112.0, 140.0, 20.0, 200.0, 86.0, 124.0, 165.0, 340.0)[k]
        x, _y, z = _polar(th, float(F.ufer(th)) - rng.uniform(7.0, 16.0), 0)
        if float(F.STUFEN[0].fuss(x, z, 3.0)) > 4.0:
            palme(b, laub, bl(x, float(F.grund(x, z)) - 0.2, z), k, rng.uniform(6.5, 9.0))
    baeume = 0
    for a in W.ANBAUTEN:
        if not a.zweck or a.art == "rampe":
            continue
        ort, yaw = auf(a, 0.62)
        if a.zweck == "muehle":
            muehle(b, auf(a, 0.72)[0], yaw + 0.5, 1.8)
        elif a.zweck in ("baum", "baumhaus"):
            baum(b, laub, auf(a, 0.68)[0], rng.uniform(0.85, 1.15), a.zweck == "baumhaus" or (a.name.startswith("Sims") and baeume % 3 == 0), baeume)
            baeume += 1
        elif a.zweck == "hof":
            haus(b, auf(a, 0.6, -0.35)[0], yaw + 0.3, 3.6, 3.2)
            haus(b, auf(a, 0.66, 0.3)[0], yaw - 0.4, 2.6, 2.6, (RED0, RED1))
            for seite in (-0.05, 0.05):
                barrel(b, auf(a, 0.75, seite)[0])
        elif a.zweck == "dorf":
            haus(b, auf(a, 0.6, -0.3)[0], yaw + 0.4, 2.8, 2.7, MUSCHEL[0])
            haus(b, auf(a, 0.66, 0.3)[0], yaw - 0.3, 2.3, 2.4, MUSCHEL[1])
        elif a.zweck == "feld":
            for seite in (-0.4, 0.4):
                p = auf(a, 0.7, seite)[0]
                b.solid = True
                b.lathe([(0.0, 0.0), (1.5, 0.0), (1.2, 1.5), (0.0, 2.0)], 8, STROH0, STROH1, ROOF, tuple(p), 0.08, seite * 9)
                b.solid = False
        elif a.zweck == "palmen":
            for seite in ((-0.4,) if dinge.LIGHT or a.name.startswith("Sims") else (-0.4, 0.45)):
                palme(b, laub, auf(a, 0.72, seite)[0] - [0, 0, 0.2], int(a.seed * 13 + seite * 10) % 97, 6.0 + 2.5 * ((a.seed * 7.3) % 1.0))
        elif a.zweck == "rast":
            b.push(auf(a, 0.7)[0], yaw=yaw + 1.2)
            dinge.lantern(b)
            b.pop()
        elif a.zweck == "mine":
            stollen(b, auf(a, 0.02)[0] + np.array([math.cos(yaw), math.sin(yaw), 0.0]) * 0.2, yaw)
        elif a.zweck == "kran":
            kran(b, auf(a, 0.8)[0], yaw + 0.3, 2.0)
        elif a.zweck == "lager":
            for d in ((0, 0, 0.5), (1.3, 0.4, 0.5), (0.5, 0.2, 1.5)):
                b.solid = True
                crate(b, tuple(auf(a, 0.6)[0] + np.array(d)), 1.0, d[0])
                b.solid = False
        elif a.zweck == "wind":
            blitzableiter(b, auf(a, 0.7)[0])
        elif a.zweck == "horst":
            horst(b, auf(a, 0.72)[0])
    st, gesetzt, belegt = F.STUFEN[4], 0, []               # große Messingräder an der Wand des Bergwerks, zum Strand gewandt
    for th, y, r, z in [(float(t), float(h), r, z) for r, z in ((6.0, 16), (4.2, 12), (3.4, 10)) for h in (238.0, 250.0, 226.0) for t in (100, 84, 116, 70, 130, 56, 144)]:
        if gesetzt < 3 and W.frei(st, th, W.grad(r + 1.0, st), y, hoch=r + 4.0, luft=0.0) and all(abs(th - t) > 14 for t in belegt):
            x, zz = st.punkt(th, 0.9, y)
            wandrad(bl(x, y, zz), -math.radians(th), r, z)
            belegt.append(th)
            gesetzt += 1
    for k in W.KLOETZE:                                    # Bäumchen auf den schwebenden Felsen
        if k.zweck == "insel" and k.rx > 6.0:
            at = bl(k.x, k.top - 0.3, k.z)
            b.tube([at, at + [0.3, 0.1, 3.2]], [0.5, 0.3], 6, BARK0, BARK1)
            ball(laub, at + [0.3, 0.1, 5.0], 3.2, LEAF0, LEAF1, 6, 10, 0.16, k.seed, 0.3, 0.8)
    uhrturm(b, bl(W.GIPFEL["x"], F.STUFEN[-1].top, W.GIPFEL["z"]), W.GIPFEL["turm"])
    objs = [roh("Bauten", b.data()), roh("Laub", laub.data()), roh("Wasserfall", falls.data()), roh("Teich", teiche.data()), roh("Wolken", wolke.data())]
    objs.append(roh("BautenGrotte", grotte.data()))
    objs += [roh(name, data, at, dreh) for name, data, at, dreh in DREH]
    objs.append(roh("Hart-colonly", dinge.HARD.data()))
    dinge.LIGHT, dinge.HARD = False, None
    return objs
