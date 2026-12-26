"""Einbauten der Gezeitengrotte (Zone 1, Teil B): zwei Laternen am Strand am Anfang des Plankenwegs, ein Plankenweg zum
Holztor an der Felswand (der Wasserfall fällt daneben), ein Sprungbrett am Eingangssims, Laternen auf den Simsen, Tropfsteine und das Schmugglerlager mit Kisten und Fässern.
Orte: berg_grotte.py. Blender-Achsen: x Osten, y Norden (= -z der Welt), z Höhe."""
import math

import numpy as np

import dinge
from dinge import BRASS0, BRASS1, CLOTH_A, ROPE, WOOD0, WOOD1, WOOD2
from pflanzen import lin

import berg_form as F
import berg_grotte as G

STEIN0, STEIN1, NASS = lin("#5d4c40"), lin("#a98c70"), lin("#3e4a52")


def bl(x, y, z):
    return np.array([x, -z, y], float)


def gier(dx, dz):
    """Drehung um die Hochachse, damit die x-Achse eines Bauteils in die Weltrichtung (dx, dz) zeigt."""
    return math.atan2(-dz, dx)


def strand(b):
    """Zwei Strandlaternen am Anfang des Plankenwegs: Hier geht es hinein."""
    _u, v = G.achse()
    x, _y, z = G.gangpunkt(-0.40)
    for s in (-1, 1):
        px, pz = x + s * v[0] * 1.9, z + s * v[1] * 1.9
        b.push(bl(px, float(F.grund(px, pz)), pz), yaw=gier(-s * v[0], -s * v[1]))
        dinge.lantern(b)
        b.pop()


def steg(b):
    """Plankenweg vom Strand am Wasserfall vorbei bis hinter das Tor: Er zeigt, wo es hineingeht."""
    u, _v = G.achse()
    for k, t in enumerate(np.arange(-0.42, G.TOR + 0.14, 0.066)):
        x, y, z = G.gangpunkt(float(t))
        hoch = max(float(F.grund(x, z)), y) + 0.24             # über Sand und Becken; im Gang auf der Sohle
        b.box(bl(x, hoch, z), (1.38, 1.9 + 0.12 * math.sin(k * 2.1), 0.09), WOOD1 if k % 2 else WOOD2, yaw=gier(*u) + 0.05 * math.sin(k * 1.7))


def tor(b):
    """Holztor gleich hinter der Felswand, vom Strand aus neben dem Wasserfall zu sehen, mit einer Laterne am Balken."""
    _u, v = G.achse()
    x, y, z = G.gangpunkt(G.TOR)
    b.push(bl(x, y, z), yaw=gier(*v))
    b.solid = True
    for s in (-1, 1):
        b.tube([(s * 2.5, 0, -0.3), (s * 2.42, 0, 4.3)], [0.24, 0.19], 6, WOOD0, WOOD1)
    b.solid = False
    b.box((0, 0, 4.25), (6.1, 0.34, 0.36), WOOD1)
    b.box((0, -0.2, 3.6), (2.3, 0.08, 0.7), WOOD2)                 # Brett über dem Durchgang (das Schild dazu steht am Strand)
    for s in (-1, 1):
        b.tube([(s * 2.44, 0, 3.0), (s * 1.5, 0, 4.1)], [0.08, 0.08], 4, WOOD0, WOOD1)
    b.tube([(0, 0, 4.1), (0, 0, 3.5)], [0.015, 0.015], 3, ROPE, ROPE)
    b.lathe([(0.0, 3.52), (0.2, 3.42), (0.15, 3.4)], 6, BRASS0, BRASS1, 1.0)
    b.lathe([(0.13, 3.05), (0.14, 3.4)], 6, lin("#ffd070") * 1.5, lin("#fff3c0") * 1.6, dinge.CLOTH)
    b.lathe([(0.0, 2.98), (0.16, 3.0), (0.16, 3.05), (0.0, 3.05)], 6, BRASS0, BRASS1, 1.0)
    b.pop()


def simse(b):
    """Laternen an allen Simsen und im Lager; am Eingangssims ragt ein Sprungbrett über das Becken."""
    for x, y, z, dx, dz in G.laternen():
        b.push(bl(x, y, z), yaw=gier(dx, dz))
        dinge.lantern(b)
        b.pop()
    o = G.orte()
    (ex, ez), (kx, kz) = o["eingang"], o["kammer"]
    b.push(bl(ex, G.SIMS, ez), yaw=gier(kx - ex, kz - ez))
    b.solid = True
    b.box((3.2, 0, 0.02), (5.6, 1.7, 0.16), WOOD1)
    b.solid = False
    for k in range(5):
        b.box((0.9 + k * 1.1, 0, 0.11), (0.06, 1.72, 0.03), WOOD0)
    b.box((0.7, 0, -0.35), (0.5, 1.5, 0.6), WOOD0)
    b.pop()


def tropfsteine(b, rng):
    """Stalagmiten am Rand der Hauptgrotte und des Lagers (fest), Stalaktiten an der Decke."""
    o = G.orte()
    for (mx, mz), (ra, rb), zahl in ((o["kammer"], (15.5, 10.5), 11), (o["lager"], (6.8, 5.8), 5)):
        for k in range(zahl):
            q = k * math.tau / zahl + rng.uniform(-0.2, 0.2)
            x, z = mx + ra * math.cos(q), mz + rb * math.sin(q)
            hoch, dick = rng.uniform(1.3, 3.4), rng.uniform(0.45, 0.8)
            b.push(bl(x, G.BODEN - 0.25, z))
            b.solid = True
            b.lathe([(dick, 0.0), (dick * 0.62, hoch * 0.4), (dick * 0.3, hoch * 0.78), (0.03, hoch)], 6, STEIN0, STEIN1, dinge.STONE, wob=0.16, seed=k * 1.7)
            b.solid = False
            b.pop()
    for k in range(16):
        q, r = rng.uniform(0, math.tau), rng.uniform(0.15, 0.8)
        mx, mz = o["kammer"]
        x, z = mx + 15.0 * r * math.cos(q), mz + 10.5 * r * math.sin(q)
        oben = G.decke(x, z, G.SIMS + 1.0)
        lang, dick = rng.uniform(1.0, 2.8), rng.uniform(0.3, 0.6)
        b.push(bl(x, oben + 0.3, z))
        b.lathe([(0.03, -lang), (dick * 0.35, -lang * 0.7), (dick * 0.7, -lang * 0.3), (dick, 0.0)], 5, NASS, STEIN0, dinge.STONE, wob=0.14, seed=k * 2.3)
        b.pop()


def kiste(b, at, s, yaw):
    b.push(at, yaw=yaw)
    b.box((0, 0, s / 2), (s, s, s), WOOD1)
    for q in (-1, 1):
        b.box((0, q * (s / 2 + 0.01), s / 2), (s * 1.04, 0.05, 0.12), WOOD0)
        b.box((q * (s / 2 + 0.01), 0, s / 2), (0.05, s * 1.04, 0.12), WOOD0)
    b.pop()


def fass(b, at, s):
    b.push(at)
    b.lathe([(0.34 * s, 0.0), (0.44 * s, 0.35 * s), (0.44 * s, 0.75 * s), (0.34 * s, 1.1 * s), (0.0, 1.1 * s)], 8, WOOD0, WOOD1)
    for h in (0.22, 0.88):
        b.lathe([(0.41 * s, (h - 0.04) * s), (0.42 * s, (h + 0.04) * s)], 8, BRASS0, BRASS1, 1.0)
    b.pop()


def lager(b, rng):
    """Schmugglerlager: Kistenstapel und Fässer an den Wänden, ein Segeltuch darüber – in der Mitte bleibt Platz."""
    lx, lz = G.orte()["lager"]
    b.solid = True
    for k, (q, r) in enumerate(((0.3, 5.6), (1.3, 4.9), (2.2, 5.6), (4.3, 4.6), (5.2, 5.3))):
        x, z = lx + r * math.cos(q) * 1.1, lz + r * math.sin(q)
        yaw = rng.uniform(0, 1.5)
        kiste(b, bl(x, G.BODEN - 0.05, z), 1.25, yaw)
        if k % 2 == 0:
            kiste(b, bl(x + 0.1, G.BODEN + 1.2, z - 0.1), 1.0, yaw + 0.5)
        fass(b, bl(x + 1.5 * math.cos(q + 1.4), G.BODEN - 0.05, z + 1.5 * math.sin(q + 1.4)), rng.uniform(0.95, 1.2))
    b.solid = False
    x, z = lx + 5.6 * math.cos(2.2) * 1.1, lz + 5.6 * math.sin(2.2)
    b.box(bl(x, G.BODEN + 2.28, z), (1.5, 1.4, 0.06), CLOTH_A, dinge.CLOTH, yaw=0.4)


def bauten(b, innen):
    """b: Bauten des Bergs (weithin sichtbar: die Strandlaternen); innen: eigenes Netz für alles in der Grotte – das Spiel zeichnet
    es nur aus der Nähe (Sichtweite, gemessen zur Mitte des Netzes)."""
    rng = np.random.default_rng(23)
    strand(b)
    steg(b)
    tor(b)                                                 # Tor und Steg sieht man vom Strand: Sie gehören zu den Bauten des Bergs
    simse(innen)
    tropfsteine(innen, rng)
    lager(innen, rng)
