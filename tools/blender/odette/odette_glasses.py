"""Odettes Brille: zwei Messingringe, die unter den Augen auf den Wangen aufliegen, mit Kettchen bis zum Tuch. Jeder Ring ist eine
ebene Ellipse vor dem Auge, leicht um die Hochachse nach außen gedreht; wo das Gesicht vorsteht (Schnabelwurzel), weicht er aus.
Mitte und Größe sind an der Vorlage ausgemessen (docs/konzept/odette/gesicht_vorn_gross.png, Gegenprobe: vorlage_abgreifen.py):
ihr linker Ring sitzt wie gezeichnet tiefer und weiter außen. Oben verschwinden die Ringe unter Lid und Wimpern."""
import math

import numpy as np
from mathutils import Vector

import kit
from odette_body import EYE, EYE_R
from odette_dress import brass

RIMS = {-1: (-0.1610, 1.5759, 0.0784), 1: (0.1734, 1.5545, 0.0780)}       # je Seite (-1 = ihre rechte): Mitte x, Höhe, halbe Breite
ASPECT, YAW, LIFT = 0.875, 0.30, 0.005                # Höhe zu Breite, Drehung nach außen (Steigung), Abstand zur Haut
ARC = {-1: (22, -202), 1: (22, -158)}                 # sichtbarer Bogen in Grad (0 = außen, -90 = unten); ihr linker endet innen unter dem Auge, sonst liefe er über die Pupille
WIRE, CORD = 0.0032, 0.0019                           # Drahtstärke, Kettenglied


def rim(s, depth, n=64):
    """Punkte des Rings. depth(x, z) liefert die Tiefe (y) der Oberfläche darunter."""
    cx, cz, rx = RIMS[s]
    a, k = np.radians(np.linspace(*ARC[s], n)), math.hypot(1, YAW)
    x, z = cx + s * rx * np.cos(a) / k, cz + rx * ASPECT * np.sin(a)
    flat = depth(np.array([cx]), np.array([cz - rx * ASPECT]))[0] - LIFT + YAW * rx * np.cos(a) / k
    return np.column_stack([x, np.minimum(flat, depth(x, z) - LIFT), z])


def eyeglass(s, skin):
    """Ring und Kettchen einer Seite auf dem fertigen Netz (skin: details.Skin des Körpers)."""
    def depth(x, z):                                  # Haut oder, in der Augenöffnung, der Augapfel
        out = []
        for a, b in zip(x, z):
            h = skin.t.ray_cast(Vector((a, -1, b)), Vector((0, 1, 0)))[0]
            ball = EYE[1] - math.sqrt(max(1e-6, EYE_R ** 2 - (a - s * EYE[0]) ** 2 - (b - EYE[2]) ** 2))
            out.append(min(h.y if h else -0.12, ball))
        return np.array(out)
    ring = rim(s, depth)
    for _ in range(5):
        ring[1:-1, 1] = ring[1:-1, 1] * 0.5 + (ring[:-2, 1] + ring[2:, 1]) * 0.25
    taper = np.clip(np.minimum(np.arange(len(ring)), np.arange(len(ring))[::-1]) / 5, 0.35, 1)       # zum Lid hin läuft der Draht aus
    parts = [kit.color(kit.tube("Brille", ring, WIRE * taper, False, 10), brass, 0.9)]
    a = Vector(ring[4])
    b = Vector((s * 0.150, -0.150, 1.150)) if s > 0 else Vector((s * 0.165, -0.130, 1.150))
    line = [a.lerp(b, t) + Vector((s * 0.022, -0.010, -0.030)) * math.sin(math.pi * t) for t in np.linspace(0, 1, 44)]
    p, _t, fr = kit.frames(line)
    for k in range(2):
        q = [p[i] + (fr[i][0] * math.cos(i * 1.25 + k * math.pi) + fr[i][1] * math.sin(i * 1.25 + k * math.pi)) * CORD * 0.9 for i in range(len(p))]
        parts.append(kit.color(kit.tube("Kette", q, CORD, sides=6), brass, 0.9))
    return parts
