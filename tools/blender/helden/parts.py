"""Wiederkehrende Teilbewegungen der Figuren: Schritte mit Abrollen, angezogene Beine, Odettes Flügel, Strecken und Stauchen, Atmen.
Richtungen (Figur blickt nach +y, rechts = +x): aufrechte Knochen neigen sich mit rx < 0 nach vorn, mit ry > 0 nach rechts, drehen
mit rz > 0 nach links. Hängende Glieder schwingen mit rx > 0 nach vorn; der rechte Arm hebt sich mit ry < 0 zur Seite. Unterschenkel
beugt mit rx < 0, Unterarm mit rx > 0. Der Schweif hebt sich mit rx < 0."""
import math

import numpy as np

from motion import P, add, both, swing

BALL, HEEL = (0.22, -0.10), (-0.10, -0.10)            # Zehenballen und Ferse vom Knöchel aus: (vor, hoch)
WRIST = (0.60, 0.03, 0.74)                            # Handgelenk in der Grundhaltung (rechte Seite; links gespiegelt)


def pivot(rx):
    """Der Fuß dreht um Ballen (Zehen runter) oder Ferse (Zehen hoch), nicht um den Knöchel: Versatz des Knöchels (vor, hoch)."""
    y, z = BALL if rx < 0 else HEEL
    c, s = math.cos(math.radians(rx)), math.sin(math.radians(rx))
    return y - (y * c - z * s), z - (y * s + z * c)


def foot(n, y=0.0, z=0.0, rx=0.0, x=0.0, rz=0.0, grounded=True):
    """Ziel eines Fußes: Versatz (seitlich, vor, hoch) und Drehung. grounded: Beim Abrollen bleibt der Ballen bzw. die Ferse am Boden."""
    dy, dz = pivot(rx) if grounded else (0.0, 0.0)
    return P(**{f"ik_foot_{n}": {"p": (x, y + dy, z + dz), "r": (rx, 0, rz)}})


def grip(n, x, y, z):
    """Ziel einer Hand (wirkt mit ik_arm = 1): Ort des Handgelenks in Körpermaßen (x seitlich zur eigenen Seite hin positiv, y vor, z hoch)."""
    s = 1 if n == "r" else -1
    return P(**{f"ik_hand_{n}": {"p": (s * (x - WRIST[0]), y - WRIST[1], z - WRIST[2])}})


def step_path(u, stride, lift):
    """Weg eines Fußes über einen Schritt (u = 0 Aufsetzen vorn .. 1): (vor, hoch, Fußdrehung, am Boden). Bis 0,42 steht er und wandert
    zurück (setzt mit der Ferse auf, rollt ab, drückt sich vom Ballen ab), dann klappt die Ferse hoch und er schwingt angehoben vor."""
    if u < 0.42:
        k = u / 0.42
        return stride * (1 - 2 * k), 0.0, 24 * (1 - k) ** 2.2 - 46 * k ** 2.6, True
    s = (u - 0.42) / 0.58
    e = s * s * (3 - 2 * s)
    kick = math.sin(math.pi * min(s * 1.5, 1.0))        # Ferse schlägt nach dem Abdruck hoch
    return stride * (2 * e - 1), lift * math.sin(math.pi * s) ** 0.7 + 0.05 * (1 - s), -46 * (1 - e) - 30 * kick + 24 * e ** 2, False


def legs(f, period, stride, lift, wide=0.0, toe_out=6.0):
    out = {}
    for n, phase, sx in (("r", 0.0, 1), ("l", 0.5, -1)):
        y, z, rx, down = step_path((f / period + phase) % 1.0, stride, lift)
        out |= foot(n, y, z, rx, sx * wide, -sx * toe_out, down)
    return out


def tuck(k=1.0, apart=24.0, fold=52.0, kick=0.0):
    """Beine anziehen (k = 1 ganz): Knie hoch und auseinander wie ein Frosch, Sohlen nach vorn. fold = wie weit die Unterschenkel
    einklappen (über 110 wird es eine feste Kugel). kick lässt die Beine gegeneinander strampeln."""
    return add(P(ik=0, thigh_r=(104 * k + kick, -0.4 * apart * k, -apart * k), thigh_l=(104 * k - kick, 0.4 * apart * k, apart * k),
                 shin_r=(-fold * k - 0.5 * kick, 0, 0), shin_l=(-fold * k + 0.5 * kick, 0, 0)), both("foot", (30 * k, 0, 0)))


def wing(n, open_=0.0, flap=0.0, tip=0.0, sweep=0.0):
    """Ein Flügel von Odette ("r" oder "l"): open_ 0 = klein gefaltet im Rucksack .. 1 = ausgebreitet; flap hebt (Grad), tip knickt die
    Spitze nach, sweep zieht nach hinten."""
    s = 1 if n == "r" else -1
    r = np.array((90.0 * (1 - open_), s * 80.0 * (1 - open_), 0.0)) + np.array((0.0, -s * flap, -s * sweep))
    k = 0.3 + 0.7 * open_
    return P(**{f"od_wing_{n}": {"r": r, "s": (k, k)}, f"od_tip_{n}": (0, -s * tip, 0)})


def wings(open_=0.0, flap=0.0, tip=0.0, sweep=0.0):
    """Beide Flügel gleich (siehe wing)."""
    return wing("r", open_, flap, tip, sweep) | wing("l", open_, flap, tip, sweep)


def stretch(k):
    """Rumpf längen (k > 1) oder stauchen (k < 1), das Volumen bleibt; Kopf und Rucksack behalten ihre Form."""
    q = k ** -0.5
    return P(spine={"s": (k, q)}, neck={"s": (1 / k, 1 / q)}, pack={"s": (1 / k, 1 / q)})


def breath(f, period=80, depth=1.0):
    """Atmen: Brust hebt und weitet sich, Schultern gehen mit, der Kopf gleicht aus."""
    a = swing(f, period) * depth
    return add(P(chest={"r": (-1.4 * a, 0, 0), "s": (1 + 0.02 * a, 1 + 0.018 * a)}, head=(1.2 * a, 0, 0), hips={"p": (0, 0, -0.008 * a)}, od_body={"p": (0, 0, 0.006 * a)}),
               both("arm", (0, -2.5 * a, 0)))


def tail(lift=0.0, curl=0.0, side=0.0):
    """Schweif als Ganzes: lift hebt ihn am Ansatz, curl rollt ihn nach oben ein (je Glied), side schwenkt ihn (+ = nach rechts)."""
    return P(tail1=(-lift, 0, side), **{f"tail{i}": (-curl, 0, side * 0.5) for i in range(2, 7)})


def ears(back=0.0, up=0.0):
    return both("ear", (0, -up, -back))


def crest(back=0.0, whip=0.0):
    """Odettes Schopf: back legt ihn nach hinten (Fahrtwind), whip lässt die Spitze nachschlagen."""
    return P(od_crest1=(back, 0, 0), od_crest2=(back * 0.8 + whip, 0, 0))
