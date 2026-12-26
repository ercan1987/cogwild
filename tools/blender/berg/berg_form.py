"""Form des Bergs (Klapperklippen 3.0, Schritt K1) nach dem Gesamtbild docs/konzept/level/kk3/01_gesamtansicht.jpg: ein hoher Turm
aus sieben Stufen (die Gürtel), jede Stufe ein Felskörper mit eigenem Umriss; an den Wänden hängen Balkone und Rampen (Anbauten),
frei stehen Klötze (Leuchtturmfels, schwebende Felsen). Alles sind Funktionen von Ort und Höhe – daraus entstehen Gelände,
Lauffläche, Bauten und Szene. Welt-Achsen wie im Spiel: x Osten, z Süden, y Höhe; Winkel in Grad: 0 = Osten, 90 = Süden (Strand)."""
import math
import sys
import os

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../umwelt"))
from felder import smax, step, wobble  # noqa: E402

FALL = 80.0                                               # Winkel der Wasserfälle (Donnerschlucht), vom Strand aus rechts der Mitte
LIPPE = 0.6                                               # so weit ragt die Grasdecke über die Felswand hinaus
STUFEN_DATEN = [  # Name, Oberkante, Radius, Mitte z (jede Stufe rückt etwas nach Norden: die Südseite zeigt ihre Terrassen), Decke, Bucht am Wasserfall
    ("Hafen", 20.0, 122.0, 0.0, "grass", 0.0),
    ("Muehlen", 70.0, 100.0, -4.0, "grass", 3.0),
    ("Wipfel", 130.0, 84.0, -8.0, "grass", 5.0),
    ("Schlucht", 200.0, 69.0, -11.0, "grass", 7.0),
    ("Bergwerk", 270.0, 55.0, -13.0, "rock", 0.0),
    ("Sturmgrat", 330.0, 40.0, -14.0, "grass", 0.0),
    ("Gipfel", 362.0, 23.0, -14.0, "grass", 0.0),
]
GEMEINSAM = [(2, 0.050, 0.7), (3, 0.035, 2.1), (5, 0.020, 4.0)]      # Wellen im Umriss, die alle Stufen teilen: (Anzahl, Stärke, Versatz)


TAFEL = np.arange(0.0, 360.01, 0.25)                      # Winkel, an denen die Umrisse der Stufen gespeichert sind


def wrap(d):
    """Winkelunterschied in Grad auf -180..180."""
    return (np.asarray(d, float) + 180.0) % 360.0 - 180.0


def wellen(x, z):
    """Sanftes Auf und Ab aller Laufflächen in Metern (kein Platz ist ganz eben)."""
    return 0.55 * wobble(x, z, 0.16, 5.0, 3) + 0.16 * wobble(x, z, 0.55, 9.0, 2)


RAMPE = 0.58                                              # Steigung der Rampen aus den Scharten (30°; die Figur läuft bis 45°)


class Stufe:
    """Eine Stufe des Bergs: Felssäule mit welligem Umriss bis zur Oberkante. fuss() = Abstand zur Wand (innen negativ). Die Wand
    ist nicht glatt: Nach unten wird sie breiter (anlauf) und springt an schräg umlaufenden Gesteinsbändern vor und zurück."""

    def __init__(self, i, name, top, radius, cz, kind, bucht):
        rng = np.random.default_rng(100 + i)
        self.i, self.name, self.top, self.radius, self.cx, self.cz, self.kind = i, name, top, radius, (rng.uniform(-5.0, 5.0) if i else 0.0), cz, kind
        self.scharten = []                                                          # (Mitte, halbe Breite in Grad, Tiefe): dort liegt die Oberkante tiefer
        self.fuss_hoehe = STUFEN_DATEN[i - 1][1] if i else 0.0                     # dort beginnt die sichtbare Wand
        self.unter = None                                                           # die Stufe darunter (setzt STUFEN): weiter hinaus reicht diese nicht
        self.anlauf = 0.03                                                          # je Meter nach unten wird die Stufe so viel breiter
        self.wellen = [(k, a * 0.75, p + 0.06 * i) for k, a, p in GEMEINSAM] + [(k, a, rng.uniform(0, 6.28)) for k, a in ((4, 0.040), (6, 0.028), (7, 0.018))]
        self.buchten = [(FALL, 15.0, bucht)] if bucht else []
        hoch = top - self.fuss_hoehe
        self.baender = [(self.fuss_hoehe + hoch * f + rng.uniform(-2, 2), rng.uniform(2.5, 5.0), k, rng.uniform(0, 6.28), a)       # Höhe, Schräge, Wellen, Versatz, Sprung
                        for f, k, a in ((0.30, 1, 2.2), (0.55, 2, -1.2), (0.78, 1, 2.6))] if hoch > 35 else []

    def polar(self, x, z):
        dx, dz = np.asarray(x, float) - self.cx, np.asarray(z, float) - self.cz
        return np.hypot(dx, dz), np.degrees(np.arctan2(dz, dx))

    def rechne(self):
        """Legt den Umriss als Tafel über den Winkel an: eigene Wellen, nie weiter hinaus als 7,5 m hinter der Kante der Stufe
        darunter (weich begrenzt), dann die Buchten. Nach jeder Änderung an Buchten neu aufrufen – für diese Stufe und alle darüber."""
        a = np.radians(TAFEL)
        r = self.radius + sum(self.radius * amp * np.cos(k * a + ph) for k, amp, ph in self.wellen)
        for _ in range(3 if self.unter is not None else 0):
            grenze = r - (self.unter.fuss(self.cx + r * np.cos(a), self.cz + r * np.sin(a)) + 7.5)
            h = np.clip(0.5 + 0.5 * (grenze - r) / 3.0, 0, 1)
            r = grenze + (r - grenze) * h - 3.0 * h * (1 - h)
        for mitte, halb, tiefe in self.buchten:
            t = np.clip(wrap(TAFEL - mitte) / halb, -1, 1)
            r = r - tiefe * (1 - t * t) ** 2
        kern = np.exp(-0.5 * (np.arange(-16, 17) / 5.0) ** 2)                   # Knicke glätten (rund 3 Grad), im Kreis geschlossen
        rund = np.convolve(np.concatenate([r[-17:-1], r, r[1:17]]), kern / kern.sum(), mode="valid")
        self.tafel = rund

    def _radius(self, th):
        return np.interp(np.mod(th, 360.0), TAFEL, self.tafel)

    def umriss(self, th):
        """Radius der Wand an der Oberkante und seine Änderung je Bogenmaß, für Winkel in Grad."""
        th = np.asarray(th, float)
        return self._radius(th), (self._radius(th + 0.25) - self._radius(th - 0.25)) / math.radians(0.5)

    def aufweitung(self, th, y):
        """So viel breiter als an der Oberkante ist die Stufe in der Höhe y: Anlauf und Gesteinsbänder."""
        y = np.asarray(y, float)
        out = self.anlauf * np.clip(self.top - y, 0, self.top - self.fuss_hoehe + 20.0)
        for y0, schraeg, k, ph, sprung in self.baender:
            out = out + sprung * (1 - step(-1.6, 1.6, y - (y0 + schraeg * np.sin(k * np.radians(th) + ph))))
        return out

    def radius_bei(self, th, y):
        """Radius der Wand in der Höhe y."""
        return self.umriss(th)[0] + self.aufweitung(th, y)

    def fuss(self, x, z, y=None):
        rho, th = self.polar(x, z)
        r, dr = self.umriss(th)
        f = (rho - r) / np.sqrt(1 + np.minimum((dr / np.maximum(r, 1.0)) ** 2, 1.0))
        return f if y is None else f - self.aufweitung(th, y)

    def dach(self, th):
        """Höhe der Oberkante am Winkel th: die Nennhöhe, in den Scharten tiefer (so ist die Schulter kein gleichmäßiger Ring)."""
        out = self.top + 0.0 * np.asarray(th, float)
        for mitte, halb, tiefe in self.scharten:
            d, tief, lang = wrap(th - mitte) / halb * self.rampenseite(mitte, halb), *self.rampe(halb, tiefe)
            steil = np.where(d < 0, 1 - step(0.80, 1.0, -d), 1.0)                    # Seite ohne Rampe: Stufe wie bisher
            out = out - tief * np.minimum(steil, np.clip((1.0 - d) / lang, 0.0, 1.0))
        return out

    def rampenseite(self, mitte, halb=0.0):
        """Auf welcher Seite einer Scharte die Rampe liegt (+1: bei größerem Winkel): dort, wo die Schulter neben der Scharte breiter
        ist – auf der schmalen Seite führte die Rampe ins Leere. Fest je Scharte."""
        if not hasattr(self, "_seite"):
            self._seite = {}
        key = round(float(mitte), 3)
        if key not in self._seite:
            oben = STUFEN[self.i + 1] if self.i + 1 < len(STUFEN) else None
            breit = [min(oben.schulter(mitte + s * (halb + g)) for g in (2.0, 5.0, 9.0)) if oben else 0.0 for s in (-1.0, 1.0)]
            self._seite[key] = (1.0 if breit[1] > breit[0] else -1.0) if abs(breit[1] - breit[0]) > 1.0 else (1.0 if int(mitte) % 2 else -1.0)
        return self._seite[key]

    def rampe(self, halb, tiefe):
        """Jede Scharte hat auf einer Seite eine Rampe hinaus (sonst ist sie eine Grube, aus der nur herauskommt, wer fliegen kann).
        Gibt (Tiefe, Länge der Rampe in halben Schartenbreiten) zurück. Die Rampe steigt mit RAMPE (Höhe je Meter) und nimmt
        höchstens 65 % der Breite ein; schmale Scharten sind deshalb flacher als gewünscht."""
        breit = halb * self.radius * math.pi / 180.0                                 # halbe Breite in Metern
        tief = min(tiefe, RAMPE * 1.3 * breit)
        return tief, (tief / RAMPE) / breit

    def oben(self, x, z):
        return self.dach(self.polar(x, z)[1]) + wellen(x, z) * (1.0 if self.kind == "grass" else 0.5)

    def punkt(self, th, aussen, y):
        """Ort (x, z) im Abstand aussen vor der Wand in der Höhe y."""
        r = float(self.radius_bei(th, y)) + aussen
        return self.cx + r * math.cos(math.radians(th)), self.cz + r * math.sin(math.radians(th))

    def schulter(self, th):
        """Breite der Schulter der Stufe darunter vor dieser Wand, am Winkel th."""
        return -float(self.unter.fuss(*self.punkt(th, 0.0, self.fuss_hoehe)))

    def platz(self, th, breit=13.0):
        """Sorgt dafür, dass die Schulter der Stufe darunter am Winkel th mindestens so breit ist (dort kommt der Weg an)."""
        halb = math.degrees(13.0 / self.radius)
        enge = min(self.schulter(a) for a in np.arange(th - halb, th + halb + 0.1, 2.0))
        if enge < breit:
            self.buchten.append((th, 2.4 * halb, (breit - enge + 1.0) / 0.55))
            for st in STUFEN[self.i:]:
                st.rechne()


class Anbau:
    """Balkon, Becken oder Rampe an der Wand einer Stufe: ein Winkelbereich (mitte ± halb, Grad), der bis tiefe Meter vor die Wand
    ragt. Rampen steigen von y0 (bei mitte - halb) auf y1. unten: „konsole“ = hängt frei mit dicker Kehle, „sockel“ = steht auf."""

    def __init__(self, name, stufe, mitte, halb, tiefe, y0, y1=None, art="balkon", kind="grass", unten="konsole", seed=0.0, zweck=""):
        self.name, self.stufe, self.mitte, self.halb, self.tiefe, self.y0, self.y1 = name, stufe, mitte, halb, tiefe, y0, y0 if y1 is None else y1
        self.art, self.kind, self.unten, self.seed, self.zweck = art, kind, unten, seed, zweck
        self.dick = (4.5, 1.5) if art == "rampe" else (7.0, 1.8)               # Kehle an der Wand, Rand außen
        self.bogen = math.radians(halb) * (stufe.radius + tiefe * 0.5)          # halbe Länge in Metern

    def lage(self, x, z):
        """(t = Lage im Winkelbereich -1..1 und darüber hinaus, Meter jenseits der Enden – innen negativ)."""
        rho, th = self.stufe.polar(x, z)
        d = wrap(th - self.mitte)
        return d / self.halb, (np.abs(d) - self.halb) * math.radians(1.0) * rho

    def vor(self, x, z):
        """So weit ragt der Anbau an diesem Ort vor die Wand."""
        t, _ende = self.lage(x, z)
        tc = np.clip(np.abs(t), 0, 1)
        if self.art == "rampe":
            return self.tiefe * (1.0 - 0.25 * step(0.86, 1.0, tc))
        rand = 1.0 + 0.16 * np.sin(t * 4.1 + self.seed) * np.cos(t * 2.3 - self.seed * 1.7)      # welliger Außenrand
        return self.tiefe * (1 - tc ** 3.2) ** 0.55 * rand

    def fuss(self, x, z, y=None):
        """Abstand zum Rand des Anbaus; ohne Höhe gilt die Wand in der Höhe seiner Lauffläche an diesem Ort."""
        t, ende = self.lage(x, z)
        return smax(self.stufe.fuss(x, z, self.hoehe(np.clip(t, -1, 1)) if y is None else y) - self.vor(x, z), ende, 1.6)

    def hoehe(self, t):
        """Höhe der Lauffläche (ohne Wellen) an der Lage t."""
        if self.y1 == self.y0:
            return self.y0 + 0.0 * t
        flach = min(2.2 / max(self.bogen, 1.0), 0.2)                            # ebene Absätze an beiden Enden
        s = np.clip((0.5 * (t + 1.0) - flach) / (1.0 - 2.0 * flach), 0, 1)
        return self.y0 + (self.y1 - self.y0) * s

    def oben(self, x, z):
        return self.hoehe(self.lage(x, z)[0]) + wellen(x, z) * (1.0 if self.kind == "grass" else 0.5)

    def kasten(self):
        """Grober Rahmen (x0, x1, z0, z1, y0, y1) für die Auswahl beim Bauen."""
        pts = [self.stufe.punkt(self.mitte + self.halb * t, a, min(self.y0, self.y1)) for t in np.linspace(-1.15, 1.15, 13) for a in (-3.0, self.tiefe * 1.25 + 3.0)]
        xs, zs = [p[0] for p in pts], [p[1] for p in pts]
        tief = (self.stufe.fuss_hoehe - 20.0) if self.unten == "sockel" else min(self.y0, self.y1) - self.dick[0] - 3.0
        return min(xs), max(xs), min(zs), max(zs), tief, max(self.y0, self.y1) + 2.5


class Klotz:
    """Frei stehender Fels mit rundlichem Grundriss: Leuchtturmfels, Klippen im Meer, schwebende Felsen (kegel = Tiefe des Kegels
    darunter), Kuppen auf den Terrassen (fuss_y = Höhe, auf der sie stehen)."""

    def __init__(self, name, x, z, rx, rz, top, kind="grass", kegel=0.0, fuss_y=-8.0, seed=0.0, zweck=""):
        self.name, self.x, self.z, self.rx, self.rz, self.top, self.kind, self.kegel, self.fuss_y, self.seed, self.zweck = name, x, z, rx, rz, top, kind, kegel, fuss_y, seed, zweck

    def fuss(self, x, z, y=None):
        dx, dz = np.asarray(x, float) - self.x, np.asarray(z, float) - self.z
        a = np.arctan2(dz, dx)
        k = np.hypot(dx / self.rx, dz / self.rz) / (1 + 0.10 * np.sin(3 * a + self.seed) + 0.06 * np.sin(5 * a - 1.3 * self.seed))
        f = (k - 1.0) * min(self.rx, self.rz) * (0.5 + 0.5 * np.minimum(k, 1.0))
        if y is not None and not self.kegel:
            f = f - 0.10 * np.clip(self.top - y, 0, 12.0)
        return f

    def oben(self, x, z):
        if getattr(self, "eben", False):                   # ganz ebene Platte (Kampfplatz)
            return self.top + 0.0 * np.asarray(x, float)
        return self.top + wellen(x, z) * (0.6 if self.kind == "grass" else 0.3)

    def kasten(self):
        pad = max(self.rx, self.rz) * 0.25 + 3.0
        return self.x - self.rx - pad, self.x + self.rx + pad, self.z - self.rz - pad, self.z + self.rz + pad, (self.top - self.kegel - 2.0) if self.kegel else self.fuss_y, self.top + 2.5


STUFEN = [Stufe(i, *d) for i, d in enumerate(STUFEN_DATEN)]
for _st in STUFEN:
    _st.unter = STUFEN[_st.i - 1] if _st.i else None
    _st.rechne()


def ufer(th):
    """Radius der Wasserlinie um die Insel: im Süden ein breiter Strand, im Südosten die Bucht für den Hafen."""
    a = np.radians(th)
    r = 150.0 * (1 + sum(0.6 * amp * np.cos(k * a + ph) for k, amp, ph in GEMEINSAM))
    return r + 22.0 * np.exp(-(wrap(th - 100.0) / 42.0) ** 2) - 9.0 * np.exp(-(wrap(th - 48.0) / 16.0) ** 2)


def grund(x, z):
    """Höhe des Grundgeländes: Strand rund um den Berg, draußen der Meeresboden."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    rho, th = np.hypot(x, z), np.degrees(np.arctan2(z, x))
    d = rho - ufer(th)                                                           # positiv = im Meer
    land = 2.5 * (1 - np.exp(np.minimum(d, 0) / 9.0)) + 0.9 * np.clip(-d / 45.0, 0, 1) + 0.22 * wobble(x, z, 0.24, 3.0, 3) * np.clip(-d / 8.0, 0, 1)
    meer = -6.5 * (1 - np.exp(-np.maximum(d, 0) / 16.0))
    return np.where(d < 0, land, meer)
