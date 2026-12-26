"""Was am Berg hängt und steht: der Hauptweg vom Strand zum Gipfel als Folge aus Rampen und Balkonen rund um den Berg (je Gürtel
mit eigenem Zuschnitt), Nebenbalkone und die Becken der Wasserfälle, Klötze (Leuchtturmfels, Klippen, schwebende Felsen, Kuppen),
die Halte des Aufzugs und die Orte der Bauten. Alles entsteht einmal beim Laden, immer gleich (feste Zufallszahlen)."""
import math

import numpy as np

import berg_form as F
from berg_form import Anbau, Klotz, STUFEN, wrap

ANBAUTEN, KLOETZE, WEG, AUFZUEGE, BECKEN, ANKUNFT, RESERVIERT = [], [], [], [], [], [], []
STEG = (97.0, 92.0, 1.5)                                   # Ankunftssteg: Winkel, Länge ins Meer hinaus, Höhe der Bohlen
START = (0.0, 0.0, 0.0)                                    # Startplatz (x, Höhe, z) am Ende des Stegs beim Boot, wird unten gesetzt
GUERTEL = [  # Zahl der Balkone am Hauptweg, Länge und Tiefe der Balkone (m), Decke, Zweck der Balkone der Reihe nach, Neigung der Rampen (Grad)
    (2, (22, 30), (10, 13), "grass", ["wiese", "dorf"], 17.0),
    (5, (30, 44), (13, 18), "grass", ["feld", "muehle", "feld", "hof", "muehle"], 19.0),
    (6, (22, 30), (12, 16), "grass", ["baum", "baumhaus", "baum", "baumhaus", "baum", "baumhaus"], 19.0),
    (7, (15, 23), (9.5, 12.5), "grass", ["palmen", "rast", "palmen", "palmen", "rast", "palmen", "palmen"], 19.0),
    (6, (12, 17), (8.5, 11), "rock", ["mine", "kran", "mine", "lager", "mine", "kran"], 20.0),
    (5, (12, 18), (8.5, 11), "grass", ["wind", "horst", "wind", "wind", "horst"], 22.0),
    (1, (10, 12), (8, 9.5), "grass", ["rast"], 20.0),
]


def grad(meter, stufe, aussen=3.0):
    return math.degrees(meter / (stufe.radius + aussen))


def frei(stufe, mitte, halb, y, hoch=10.0, luft=2.5):
    """Ist an der Wand dieser Stufe im Winkelbereich mitte ± halb in der Höhe y (± hoch) noch kein Anbau?"""
    if any(st is stufe and abs(float(wrap(mitte - th))) < halb + breit + luft for st, th, breit in RESERVIERT):
        return False
    for a in ANBAUTEN:
        if a.stufe is stufe and abs(float(wrap(mitte - a.mitte))) < halb + a.halb + luft and min(a.y0, a.y1) - hoch < y < max(a.y0, a.y1) + hoch:
            return False
    return True


def _unten(stufe, y):
    return "sockel" if y - stufe.fuss_hoehe < 11.0 else "konsole"


SPUR = 2.9                                                 # so weit vor der Wand läuft der Hauptweg über Rampen und Balkone


def _spur(a, richtung, aussen=SPUR):
    """Punkte des Wegs über einen Anbau hinweg, 2,9 m vor der Wand, in Laufrichtung."""
    weit = 0.95 if a.art == "rampe" else 0.84
    for t in np.linspace(-weit, weit, max(3, int(a.bogen * 2 / 2.5)))[::richtung]:
        y = float(a.hoehe(t))
        x, z = a.stufe.punkt(a.mitte + a.halb * t, min(aussen, a.tiefe * 0.5), y)
        WEG.append((x, y, z, a.stufe.i))


def _gerade(x, z, y, i):
    """Gerade Stücke des Wegs über eine Schulter bis zum Punkt (x, z)."""
    px, _py, pz, _pi = WEG[-1]
    n = max(2, int(math.hypot(x - px, z - pz) / 2.5))
    for k in range(1, n + 1):
        WEG.append((px + (x - px) * k / n, y, pz + (z - pz) * k / n, i))


def hauptweg():
    rng = np.random.default_rng(7)
    th = 103.0
    global START
    ufer = float(F.ufer(STEG[0]))
    kopf = [(ufer + m) * math.cos(math.radians(STEG[0])) for m in (STEG[1] - 4.0, -9.0)], [(ufer + m) * math.sin(math.radians(STEG[0])) for m in (STEG[1] - 4.0, -9.0)]
    START = (kopf[0][0], STEG[2] + 0.1, kopf[1][0])
    WEG.append((kopf[0][1], float(F.grund(kopf[0][1], kopf[1][1])), kopf[1][1], 0))      # der Weg beginnt, wo der Steg auf den Strand trifft
    for i, (n, laenge, tiefe, kind, zwecke, neig) in enumerate(GUERTEL):
        st, s = STUFEN[i], (1 if i % 2 == 0 else -1)       # Gürtel für Gürtel wechselt die Richtung: Der Weg pendelt über die Südseite
        unten = float(F.grund(*st.punkt(th, 3.0, 3.0))) if i == 0 else st.fuss_hoehe
        hs = np.linspace(unten, st.top, n + 2)
        hs[1:-1] += rng.uniform(-1.0, 1.0, n)
        x, z = st.punkt(th, 2.9, hs[0])
        _gerade(x, z, float(hs[0]), i)
        for j in range(n + 1):
            d = grad((hs[j + 1] - hs[j]) / math.tan(math.radians(neig)) + 4.4, st)
            y0, y1 = (hs[j], hs[j + 1])[::s]
            rampe = Anbau(f"Rampe{i}_{j}", st, th + s * d / 2, d / 2 + grad(1.5, st), 5.6, float(y0), float(y1), "rampe", kind, _unten(st, hs[j]), seed=i * 10.0 + j)
            ANBAUTEN.append(rampe)
            _spur(rampe, s)
            th += s * d
            if j < n:
                d = grad(rng.uniform(*laenge), st)
                balkon = Anbau(f"Balkon{i}_{j}", st, th + s * d / 2, d / 2 + grad(1.2, st), rng.uniform(*tiefe), float(hs[j + 1]), art="balkon", kind=kind,
                               unten=_unten(st, hs[j + 1]), seed=i * 7.0 + j * 1.3, zweck=zwecke[j % len(zwecke)])
                ANBAUTEN.append(balkon)
                _spur(balkon, s)
                th += s * d
        ANKUNFT.append(th)                                 # hier kommt der Weg auf der Schulter dieser Stufe an
        x, z = st.punkt(th - s * grad(1.2, st), -5.5, st.top)
        _gerade(x, z, st.top, i)                           # oben erst einen Schritt nach innen auf die Schulter
        if i + 1 < len(STUFEN):
            th -= s * grad(10.0, STUFEN[i + 1])            # die nächste Rampe beginnt ein Stück zurück, in Gegenrichtung
    oben = STUFEN[-1]
    gipfelplatz()
    px, _py, pz, _pi = WEG[-1]                             # der Weg endet vor dem Sockel des Uhrturms
    weit = (TURM * GIPFEL["turm"] + 2.2) / math.hypot(px - GIPFEL["x"], pz - GIPFEL["z"])
    _gerade(GIPFEL["x"] + (px - GIPFEL["x"]) * weit, GIPFEL["z"] + (pz - GIPFEL["z"]) * weit, oben.top, len(STUFEN) - 1)


TURM = 9.5                                                 # Radius des Uhrturm-Sockels bei Größe 1 (berg_bauten.uhrturm)
GIPFEL = {"x": 0.0, "z": 0.0, "radius": 0.0, "turm": 1.0}


def gipfelplatz():
    """Wo steht der Uhrturm? In der Mitte des größten Kreises, der auf die Gipfelfläche passt (die Bucht für den Ankunftsplatz
    schneidet tief hinein) – und nur so groß, dass rundum ein Gang von gut 2 m bleibt."""
    st = STUFEN[-1]
    a = np.radians(F.TAFEL)
    rand = np.column_stack([st.cx + st.tafel * np.cos(a), st.cz + st.tafel * np.sin(a)])
    best = (0.0, st.cx, st.cz)
    for x in np.arange(st.cx - st.radius, st.cx + st.radius, 0.5):
        for z in np.arange(st.cz - st.radius, st.cz + st.radius, 0.5):
            if float(st.fuss(x, z)) < 0.0:
                frei_r = float(np.hypot(rand[:, 0] - x, rand[:, 1] - z).min())
                if frei_r > best[0]:
                    best = (frei_r, float(x), float(z))
    GIPFEL.update(x=best[1], z=best[2], radius=best[0], turm=min(1.15, (best[0] - 2.2) / TURM))


def nebenbalkone():
    """Becken der Wasserfälle und zusätzliche Simse: noch ohne Zugang, sie geben dem Berg sein unregelmäßiges Gesicht."""
    rng = np.random.default_rng(11)
    for i, hoehen in ((3, (176.0, 152.0)), (2, (100.0,)), (1, (45.0,))):
        st = STUFEN[i]
        for k, y in enumerate(hoehen):
            halb, tiefe = grad(8.0 + 2.0 * k, st), 9.0 + 2.5 * k
            for versatz in (0.0, 5.0, -5.0, 9.0, -9.0, 13.0, -13.0):
                if frei(st, F.FALL, halb, y + versatz, hoch=8.0):
                    a = Anbau(f"Becken{i}_{k}", st, F.FALL, halb, tiefe, y + versatz, art="becken", unten="konsole", seed=3.0 * i + k, zweck="becken")
                    ANBAUTEN.append(a)
                    BECKEN.append(a)
                    break
    wuensche = {2: [(150.0, 96.0), (172.0, 112.0), (196.0, 90.0), (128.0, 118.0)], 1: [(150.0, 58.0)]}      # Bäume links wie im Bild
    zweck = {1: "feld", 2: "baum", 3: "palmen", 4: "lager", 5: "wind"}
    for i in range(1, 6):
        st, gesetzt = STUFEN[i], 0
        versuche = wuensche.get(i, []) + [(rng.uniform(0, 360), rng.uniform(st.fuss_hoehe + 12, st.top - 9)) for _ in range(60)]
        for th, y in versuche:
            halb, tiefe = grad(rng.uniform(7, 12), st), rng.uniform(6, 11) if i != 2 else rng.uniform(10, 13)
            if gesetzt < (7 if i < 4 else 4) and abs(float(wrap(th - F.FALL))) > 24 and frei(st, th, halb, y):
                ANBAUTEN.append(Anbau(f"Sims{i}_{gesetzt}", st, th, halb, tiefe, y, art="balkon", kind="rock" if i == 4 else "grass", seed=rng.uniform(0, 9), zweck=zweck[i]))
                gesetzt += 1


def kloetze():
    rng = np.random.default_rng(13)
    lx, lz = 186.0 * math.cos(math.radians(27.0)), 186.0 * math.sin(math.radians(27.0))
    KLOETZE.append(Klotz("Leuchtfels", lx, lz, 14.0, 12.0, 8.5, "grass", seed=1.0, zweck="leuchtturm"))
    for k, (th, rho, r, top) in enumerate(((150.0, 196.0, 6.0, 9.0), (203.0, 183.0, 4.5, 5.0), (252.0, 190.0, 7.0, 13.0), (308.0, 181.0, 5.0, 6.5), (347.0, 198.0, 5.5, 10.0))):
        KLOETZE.append(Klotz(f"Klippe{k}", rho * math.cos(math.radians(th)), rho * math.sin(math.radians(th)), r, r * 0.85, top, "grass" if k % 2 == 0 else "rock", seed=2.0 + k))
    for k, th in enumerate((18.0, 58.0, 104.0, 148.0, 196.0, 242.0, 287.0, 331.0)):      # schwebende Felsen rund um den Gipfel
        rho, r = rng.uniform(68.0, 86.0), rng.uniform(5.0, 9.0)
        KLOETZE.append(Klotz(f"Schwebe{k}", rho * math.cos(math.radians(th)), -14.0 + rho * math.sin(math.radians(th)), r, r * rng.uniform(0.8, 1.0), rng.uniform(296.0, 346.0),
                             "grass", kegel=1.7 * r, seed=5.0 + k, zweck="insel"))
    weg = np.array([(p[0], p[2], p[1]) for p in WEG])
    for i in range(len(STUFEN) - 1):                       # Kuppen und Felsköpfe auf den Schultern, abseits des Wegs
        st, innen, gesetzt = STUFEN[i], STUFEN[i + 1], 0
        for _ in range(80):
            th, rho, r = rng.uniform(0, 360), rng.uniform(st.radius - 24.0, st.radius + 8.0), rng.uniform(2.4, 4.4)
            x, z = st.cx + rho * math.cos(math.radians(th)), st.cz + rho * math.sin(math.radians(th))
            boden = float(st.dach(st.polar(x, z)[1]))
            if gesetzt >= 5 or float(st.fuss(x, z)) > -(r + 2.5) or float(innen.fuss(x, z, boden)) < r + 3.5:
                continue
            nah = np.hypot(weg[:, 0] - x, weg[:, 1] - z)[np.abs(weg[:, 2] - boden) < 6.0]
            if (len(nah) and nah.min() < r + 5.0) or any(math.hypot(k.x - x, k.z - z) < k.rx + r + 2 for k in KLOETZE) or not frei(innen, th, 9.0, st.top + 4, hoch=9.0):
                continue
            KLOETZE.append(Klotz(f"Kuppe{i}_{gesetzt}", x, z, r, r * rng.uniform(0.75, 1.0), boden + rng.uniform(1.2, 3.0), "grass" if st.kind == "grass" and gesetzt % 3 else "rock",
                                 fuss_y=boden - 2.0, seed=rng.uniform(0, 9)))
            gesetzt += 1
    buchtklippen()


BUCHT = []                                                 # Trittfelsen in der Ankunftsbucht, vom Strand hinaus aufs Meer (Klotz-Objekte)


def buchtklippen():
    """Fünf Trittfelsen westlich des Ankunftsstegs: vom Strand in Sprüngen hinaus, jeder 1,8 m höher als der davor. Der erste
    steht am Ufer, der letzte ist ein breiter Kopf (Station „Klippensprung“ der ersten Zone)."""
    ufer = float(F.ufer(114.0))
    x, z = (ufer + 3.0) * math.cos(math.radians(114.0)), (ufer + 3.0) * math.sin(math.radians(114.0))
    hin = (math.cos(math.radians(126.0)), math.sin(math.radians(126.0)))
    for k in range(5):
        seite = 1.5 * (-1) ** k
        r = 5.6 if k == 4 else 3.5
        weit = 8.6 * k + (2.0 if k == 4 else 0.0)
        klotz = Klotz(f"Bucht{k}", x + hin[0] * weit - hin[1] * seite, z + hin[1] * weit + hin[0] * seite, r, r * 0.92, 1.6 + 1.8 * k, "grass" if k in (2, 4) else "rock",
                      seed=31.0 + k, zweck="bucht")
        KLOETZE.append(klotz)
        BUCHT.append(klotz)
    rx, rz = (float(F.ufer(160.0)) + 25.0) * math.cos(math.radians(160.0)), (float(F.ufer(160.0)) + 25.0) * math.sin(math.radians(160.0))
    riff = Klotz("Riff", rx, rz, 14.5, 13.5, 2.4, "rock", seed=41.0, zweck="riff")      # Rostzanges Riff: ebene Felsplatte im Westen (Kampfplatz)
    riff.eben = True
    KLOETZE.append(riff)


def aufzuege():
    """Halte des Aufzugs (Platzhalter, außen am Berg): je Stufe eine Plattform, die an der Wand hinauf und oben über die Kante auf
    die Schulter fährt. Unten steht sie auf dem Platz, an dem der Weg ankommt – in der Lücke, die der Hauptweg an dieser Wand frei lässt."""
    for i, st in enumerate(STUFEN):
        teile = [a for a in ANBAUTEN if a.stufe is st]
        frei_bei = lambda th: all(abs(float(wrap(th - a.mitte))) > a.halb + grad(5.0, st) for a in teile)
        # Platz genug? Unten braucht die Plattform eine breite Schulter, oben eine Fläche hinter der Kante (kein Zipfel am Rand einer Bucht).
        passt = lambda th: frei_bei(th) and _halt(st, th) is not None and (i == 0 or st.schulter(th) >= 9.5)
        if i == 0:
            wahl = [98.0, 94.0, 102.0, 90.0, 106.0]
        else:
            s, mitte = (1 if (i - 1) % 2 == 0 else -1), ANKUNFT[i - 1]
            wahl = [mitte + s * grad(m, st) for m in (8.5, 6.0, 11.0, 4.0, 14.0, 2.0, 17.0, 0.0, 20.0, 23.0, 26.0, 29.0, 32.0, 36.0, 40.0, -3.0, -6.0, -9.0, -12.0, -16.0)]
        winkel = next((w for w in wahl if passt(w)), next((w for w in wahl if frei_bei(w)), wahl[0]))
        unten_y = st.fuss_hoehe
        x, z = st.punkt(winkel, 6.4, unten_y)
        ox, oz = st.punkt(winkel, 2.6, st.top)
        AUFZUEGE.append({"stufe": i, "winkel": winkel, "x": x, "z": z, "y0": unten_y if i else float(F.grund(x, z)), "y1": st.top, "ox": ox, "oz": oz, "frei": passt(winkel),
                         "auf_schulter": False})
        RESERVIERT.append((st, winkel, grad(4.5, st)))


def _halt(st, th, pruefe=None):
    """Ort (x, z) für den oberen Halt hinter der Kante am Winkel th: Die ganze Plattform (2,3 m) muss auf der Fläche liegen; pruefe
    (x, z) -> bool prüft zusätzlich, ob dort nichts steht. None, wenn es keinen solchen Ort gibt."""
    for innen in (3.6, 5.0, 6.5, 8.0, 2.8):
        ox, oz = st.punkt(th, -innen, st.top)
        rund = [(ox + 2.3 * math.cos(q), oz + 2.3 * math.sin(q)) for q in np.linspace(0, 2 * np.pi, 9)[:-1]] + [(ox, oz)]
        if st is STUFEN[-1] and math.hypot(ox - GIPFEL["x"], oz - GIPFEL["z"]) < TURM * GIPFEL["turm"] + 2.8:      # auf dem Gipfel steht der Uhrturm
            continue
        darueber = STUFEN[st.i + 1] if st.i + 1 < len(STUFEN) else None         # die Wand der nächsten Stufe muss Abstand halten
        if all(float(st.fuss(px, pz)) < -0.3 and (darueber is None or float(darueber.fuss(px, pz, st.top + 1.5)) > 1.2) and (pruefe is None or pruefe(px, pz))
               for px, pz in rund):
            return ox, oz
    return None


def halte():
    """Oberer Halt jedes Aufzugs: hinter der Kante auf der Schulter (so steigt man ohne Lücke aus) – dort, wo nichts steht. Geht
    das nirgends, hält die Plattform dicht vor der Kante. Erst aufrufen, wenn alles andere am Berg steht."""
    for a in AUFZUEGE:
        st = STUFEN[a["stufe"]]
        ort = _halt(st, a["winkel"], lambda px, pz: abs(float(hoehe(px, pz, st.top + 30.0)) - st.top) < 0.95)      # auch nichts, das dort auf einem Sockel steht
        if ort is not None:
            a["ox"], a["oz"], a["auf_schulter"] = ort[0], ort[1], True


def scharten():
    """Tiefer liegende Abschnitte der Schultern: Der Rand jeder Stufe wird zur Zinnenlinie aus Platten in verschiedener Höhe. Frei
    bleiben der Platz, an dem der Weg ankommt, und alle Abschnitte, an denen oben an der Wand etwas hängt."""
    rng = np.random.default_rng(17)
    for i, st in enumerate(STUFEN[:-1]):
        hoch = st.top - st.fuss_hoehe

        def gesperrt(th, tiefe):
            if abs(float(wrap(th - ANKUNFT[i]))) < math.degrees(34.0 / STUFEN[i + 1].radius):
                return True
            if abs(float(wrap(th - AUFZUEGE[i]["winkel"]))) < grad(18.0, st):      # wo der Aufzug oben hält, bleibt die Schulter eben
                return True
            return any(a.stufe is st and max(a.y0, a.y1) > st.top - tiefe - 7.5 and abs(float(wrap(th - a.mitte))) < a.halb + grad(5.0, st) for a in ANBAUTEN)

        for _ in range(60):
            mitte, halb, tiefe = rng.uniform(0, 360), grad(rng.uniform(11.0, 30.0), st), rng.uniform(5.0, min(16.0, 0.32 * hoch))
            if len(st.scharten) >= 5 or any(abs(float(wrap(mitte - m))) < halb + h + 7.0 for m, h, _t in st.scharten):
                continue
            if not any(gesperrt(th, tiefe) for th in np.arange(mitte - halb - 3.0, mitte + halb + 3.1, 2.0)):
                st.scharten.append((mitte, halb, tiefe))


def alle():
    return STUFEN + ANBAUTEN + KLOETZE


def hoehe(x, z, unter=1e9):
    """Höhe der obersten Lauffläche an einem Ort, die nicht über „unter“ liegt (Strand, Schultern, Balkone, Rampen, Klötze)."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    h = np.asarray(F.grund(x, z), float).copy()
    for b in alle():
        top = b.oben(x, z)
        ok = (b.fuss(x, z) < 0.0) & (top <= unter) & (top > h)
        h = np.where(ok, top, h)
    return h


hauptweg()                                                 # erster Durchgang: nur die Winkel, an denen der Weg je Schulter ankommt
for _i, _th in enumerate(ANKUNFT[:-1]):
    STUFEN[_i + 1].platz(_th)                              # dort bekommt die Schulter einen Platz
for _liste in (ANBAUTEN, WEG, ANKUNFT):
    _liste.clear()
hauptweg()
aufzuege()
nebenbalkone()
scharten()
kloetze()
halte()
