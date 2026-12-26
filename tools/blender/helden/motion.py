"""Bausteine für lebendige Bewegung. Eine Pose ist ein flaches Wörterbuch Kanal -> Zahlen:
"<knochen>.r" Drehung in Grad um die Welt-Achsen (Figur blickt nach +y, rechts = +x, oben = z), "<knochen>.p" Versatz,
"<knochen>.s" Streckung (längs, quer), dazu "ik" (Füße am Boden 0..1), "ik_arm" (Hände am Griff), "mouth", "beak", "lid", "olid" (0..1).
Posen werden nie hart nacheinander abgespielt: Keyed zieht weiche Bögen durch die Schlüsselposen und lässt jedes Körperteil ein
paar Bilder später folgen als das, an dem es hängt (LAG) – so entstehen Nachschwingen und Peitscheneffekt von allein."""
import math

import numpy as np

TAU = math.tau
ONE = {"s": (1.0, 1.0)}
# Nachlauf in Bildern: Was weiter außen hängt, folgt später
LAG = {"hips": 0, "thigh": 0, "shin": 0.3, "foot": 0.6, "ik_foot": 0, "spine": 0.7, "chest": 1.4, "pack": 2.2, "neck": 2.0, "head": 2.6, "ear": 4.0, "hat": 4.2,
       "arm": 2.0, "fore": 3.2, "hand": 4.4, "tail1": 1.0, "tail2": 2.2, "tail3": 3.4, "tail4": 4.6, "tail5": 5.8, "tail6": 7.0,
       "od_body": 3.0, "od_neck": 3.8, "od_head": 4.4, "od_crest1": 5.6, "od_crest2": 7.0, "od_wing": 3.8, "od_tip": 5.2}


def P(**parts):
    """Pose bauen: chest=(rx, ry, rz) nur Drehung; hips={"r": .., "p": .., "s": ..}; ik=1, mouth=0.4 als Zahl."""
    pose = {}
    for name, v in parts.items():
        if isinstance(v, dict):
            pose |= {f"{name}.{k}": np.asarray(c, float) for k, c in v.items()}
        elif isinstance(v, (int, float)):
            pose[name] = np.array([float(v)])
        else:
            pose[f"{name}.r"] = np.asarray(v, float)
    return pose


def both(name, r, **more):
    """Dieselbe Drehung für rechts und links, gespiegelt (ry und rz wechseln das Vorzeichen)."""
    rx, ry, rz = r
    return P(**{f"{name}_r": (rx, ry, rz), f"{name}_l": (rx, -ry, -rz)}, **more)


# Grundhaltung: Odette sitzt mit angelegten, klein gefalteten Flügeln im Rucksack und schaut an Marlos Kopf vorbei; ihr Unterleib mit Schwanz
# und Beinen (od_low) ist darin winzig klein versteckt; Marlos Füße stehen (ik)
REST = P(od_wing_r={"r": (90, 80, 0), "s": (0.3, 0.3)}, od_wing_l={"r": (90, -80, 0), "s": (0.3, 0.3)}, od_head=(0, 0, 28), fore_r=(-12, 0, 0), fore_l=(-12, 0, 0),
         od_low={"s": (0.03, 0.03)}, ik=1, mouth=0.25)
OPEN = P(od_wing_r={"r": (0, 0, 0), "s": (1, 1)}, od_wing_l={"r": (0, 0, 0), "s": (1, 1)})       # Flügel ausgebreitet (wie gebaut)


def base(key):
    if key in REST:
        return REST[key]
    return np.ones(2) if key.endswith(".s") else np.zeros(1 if "." not in key else 3)


def mix(a, b, k):
    return {c: (1 - k) * a.get(c, base(c)) + k * b.get(c, base(c)) for c in a.keys() | b.keys()}


def add(a, *more):
    """Posen aufeinanderlegen: Drehungen und Versatz addieren sich, Streckungen multiplizieren sich."""
    out = dict(a)
    for b in more:
        for c, v in b.items():
            out[c] = out[c] * v if c in out and c.endswith(".s") else out.get(c, 0) + v
    return out


def mirrored(pose):
    """Pose spiegeln: rechts und links tauschen, Drehungen um Längs- und Hochachse und der seitliche Versatz wechseln das Vorzeichen."""
    out = {}
    for c, v in pose.items():
        name, dot, kind = c.partition(".")
        name = name[:-2] + "_l" if name.endswith("_r") else (name[:-2] + "_r" if name.endswith("_l") else name)
        out[name + dot + kind] = v * [1, -1, -1] if kind == "r" else (v * [-1, 1, 1] if kind == "p" else v)
    return out


def retimed(f, new, old):
    """Zeit umrechnen: Bild f einer neuen, längeren Zeitleiste -> Bild der alten (stückweise gerade zwischen den Stützstellen).
    So bekommt eine Bewegung mehr Ausholen und Nachhalten, ohne dass ihre Posen neu gesetzt werden."""
    return float(np.interp(f, new, old))


def scaled(pose, k):
    return {c: (v ** k if c.endswith(".s") else v * k) for c, v in pose.items()}


def lag_of(key, table=LAG):
    if key.endswith(".s"):                            # Strecken und Stauchen läuft überall gleichzeitig: Sonst heben sich Streckung des Rumpfs und
        return 0.7                                    # Ausgleich an Hals und Rucksack kurz nicht auf, und Kopf und Hut wachsen
    bone = key.split(".")[0]
    for cut in (bone, bone.rsplit("_", 1)[0]):
        if cut in table:
            return table[cut]
    return 0.0


EASE = {"lin": lambda t: t, "in": lambda t: t * t * t, "out": lambda t: 1 - (1 - t) ** 3, "io": lambda t: t * t * (3 - 2 * t),
        "back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2,          # schießt über das Ziel hinaus und kommt zurück
        "snap": lambda t: 1 - (1 - t) ** 5}                                       # sehr schneller Antritt, langes Ausklingen


class Keyed:
    """Schlüsselposen [(Bild, Pose)] oder [(Bild, Pose, Kurve)]. loop = Länge in Bildern (0 = läuft einmal).
    Ohne Kurvenangabe läuft ein weicher Bogen durch alle Posen (kein Stehenbleiben in der Pose); mit Kurve ("out", "back", ...)
    fährt der Abschnitt bis zu dieser Pose mit der genannten Kurve. lag streckt den Nachlauf der Körperteile."""

    def __init__(self, keys, loop=0, lag=1.0):
        self.t = [k[0] for k in keys]
        self.poses = [k[1] for k in keys]
        self.ease = [k[2] if len(k) > 2 else None for k in keys]
        self.loop, self.lag = loop, lag
        self.channels = set().union(*self.poses)

    def value(self, c, i):
        n = len(self.poses)
        return self.poses[i % n if self.loop else min(max(i, 0), n - 1)].get(c, base(c))

    def time(self, i):
        n = len(self.t)
        return self.t[i % n] + self.loop * (i // n) if self.loop else self.t[min(max(i, 0), n - 1)]

    def channel(self, c, f):
        f = f - lag_of(c) * self.lag
        n = len(self.t)
        if self.loop:
            f = (f - self.t[0]) % self.loop + self.t[0]
            i = max(k for k in range(n) if self.t[k] <= f)
        else:
            f = min(max(f, self.t[0]), self.t[-1])
            i = max(k for k in range(n - 1) if self.t[k] <= f) if n > 1 else 0
        t0, t1 = self.time(i), self.time(i + 1)
        u = 0.0 if t1 <= t0 else (f - t0) / (t1 - t0)
        a, b = self.value(c, i), self.value(c, i + 1)
        ease = self.ease[(i + 1) % n if self.loop else min(i + 1, n - 1)]
        if ease:
            return a + (b - a) * EASE[ease](u)
        m0 = (b - self.value(c, i - 1)) / max(t1 - self.time(i - 1), 1e-6) * (t1 - t0)       # Bogen durch die Nachbarposen (Catmull-Rom)
        m1 = (self.value(c, i + 2) - a) / max(self.time(i + 2) - t0, 1e-6) * (t1 - t0)
        return (2 * u ** 3 - 3 * u ** 2 + 1) * a + (u ** 3 - 2 * u ** 2 + u) * m0 + (-2 * u ** 3 + 3 * u ** 2) * b + (u ** 3 - u ** 2) * m1

    def at(self, f):
        return {c: self.channel(c, f) for c in self.channels}


def wave(prefix, count, f, period, amp, axis=2, step=0.11, grow=1.25, phase=0.0, first=1):
    """Welle durch eine Kette (Schweif, Schopf): Jedes Glied schwingt etwas später (step in Umläufen) und stärker (grow) als das davor."""
    out = {}
    for i in range(count):
        r = np.zeros(3)
        r[axis] = amp * grow ** i * math.sin(TAU * (f / period - step * i + phase))
        out[f"{prefix}{i + first}.r"] = r
    return out


def swing(f, period, phase=0.0):
    return math.sin(TAU * (f / period + phase))


def bounce(f, period, phase=0.0, sharp=0.6):
    """Federn mit kurzem, hartem Aufsetzen und langem Schweben: 0 unten, 1 oben."""
    return abs(math.sin(math.pi * (f / period + phase))) ** sharp


def pulse(f, at, width):
    """Glocke um das Bild at (0..1): für kurze Zuckungen wie Ohrwackeln oder Blinzeln."""
    return math.exp(-((f - at) / width) ** 2)
