"""Grundriss der Grafikprobe (Klapperklippen, Vorlage A): ein Strand im Süden, eine schmale Landbrücke mit Steinplattenweg zwischen
Lagune (Westen) und Bucht (Osten), darüber zwei Grasterrassen mit Teich und Wasserfall, ein Hügel, eine Felsnadel und der Fuß des
Klapperfelsens. Alle Flächen sind Funktionen von (x, y): Abstandsfelder der Grundrisse (negativ = innen) und Höhen. Daraus bauen
gelaende.py die Netze und streuung.py den Bewuchs. Blender-Achsen: x Osten, y Norden, z oben; Meeresspiegel z = 0. Im Spiel wird y zu -Z."""
import numpy as np

from felder import capsule, ellipse, polyline, smin, step, to_line, wobble

SEA_FLOOR = -2.6
START = (-0.4, -15.2)                                    # dort steht die Figur zu Beginn (Knoten „Player“ der Szene): der Blick zum Weg bleibt frei
LIP = 0.30                                               # so weit steht die Grasdecke über die Felswand hinaus
WALL, SCREE = 0.09, 1.6                                  # Felswand: so viel wird sie je Meter nach unten breiter; an Geröllhängen kommt SCREE dazu
T1, T2, TIER, TOWER_TOP = 2.3, 5.4, 9.2, 19.0           # Höhen: untere Terrasse, obere Terrasse, Sims am Felsturm, Turm (über dem Bild)
RAMP_A, RAMP_B, RAMP_R, RAMP_TOP = (4.2, 5.6), (9.6, 12.6), 2.2, 0.76    # Rampe von T1 auf T2: Anfang, Ende, halbe Breite, Anteil der Strecke bis zur Kante von T2
TOWER, TOWER_R, TIER_R = (-5.5, 20.5), 7.0, 9.6          # Felsturm: Mitte, Radius oben, Radius des Absatzes mit dem Wendelpfad
RAMP2_A, RAMP2_B, RAMP2_R = (11.8, 16.4), (3.4, 20.7), 1.9   # Rampe von T2 auf den Absatz am Turm
SPIRAL_START, SPIRAL_ARC = -32.0, 316.0                  # Wendelpfad: Winkel am Turm, wo er zu steigen beginnt (Grad), und Bogen im Uhrzeigersinn bis zur Spitze
ALCOVE = (-3.2, 13.9, 13.2)                              # Nische im Turm für das große Messing-Zahnrad (Mitte)
POND, POND_R = (-3.4, 6.4), 1.9                          # Teich auf der unteren Terrasse, in den der Wasserfall fällt
FALL = (-3.6, 8.6)                                       # dort stürzt das Wasser über die Kante der oberen Terrasse
SPIRE, HILL = (16.5, 10.5), (-17.0, 12.5)                # Felsnadel im Osten, Grashügel im Westen
MILL, MILL_FACE = HILL, -62.0                            # Windmühle auf dem Hügel; die Flügel zeigen in diese Richtung (Grad)
TREE = (14.8, 21.2)                                      # Riesenbaum mit Baumhaus auf der oberen Terrasse
JETTY_A, JETTY_B, DECK = (9.0, -10.2), (16.6, -4.8), 0.78    # Hafensteg vom Strand in die Bucht: Anfang, Ende vor dem Kopf, Höhe der Bohlen
LIGHT, LIGHT_R = (23.8, 8.5), 3.9                        # Leuchtturm auf einem Felssockel an der Ostspitze
FLOATERS = [(-8.0, -5.5, 6.6, 1.5), (-11.5, -1.0, 7.4, 2.5), (-17.5, 3.5, 8.2, 2.0)]      # schwebende Inseln: x, y, Höhe, Radius (Höhen so, dass Brücken sie verbinden)
ANCHOR = (-9.6, -9.2)                                    # Pfosten am Strand, an dem die unterste Insel hängt
PATH_LOW = [(-0.6, -11.6), (0.2, -8.6), (1.9, -5.2), (1.5, -1.6), (0.4, 1.6), (1.4, 4.6), (5.4, 6.6), (7.6, 9.4), (9.6, 12.6), (10.9, 14.9), (11.8, 16.4), (7.6, 18.6),
            (3.6, 20.6)]                                 # Mittellinie des Wegs vom Strand bis auf den Absatz am Turm
BRIDGE = [(0.2, -8.2), (1.9, -5.2), (1.5, -1.6), (0.4, 2.4)]                                     # Rücken der Landbrücke
SITES = {  # kleine Szenen (szenen.py): Mitte (x, y) und Radius – dort bleibt der Boden ruhig und frei von Fels, Kuppen und Bewuchs
    "feuer": (-12.2, -13.4, 2.3), "matte": (11.0, -15.4, 1.9), "post": (-2.6, -9.9, 0.8), "garten": (8.4, 23.0, 2.3), "leine": (11.4, 25.4, 1.7),
    "werkbank": (14.3, 17.4, 1.5), "rast": (-9.4, 5.6, 1.6), "karren": (5.6, 2.6, 1.4)}
BOULDERS = [  # Felsbrocken: Mitte (x, y, z), Halbachsen
    ((8.4, -3.6, 0.25), (1.5, 1.25, 1.15)), ((11.6, -1.2, 0.15), (1.1, 0.95, 0.85)), ((6.2, -7.2, 0.45), (1.0, 0.85, 0.75)), ((8.6, -14.8, 0.95), (1.5, 1.25, 1.0)),
    ((-6.4, -3.4, 0.2), (1.25, 1.05, 0.95)), ((-9.4, -6.2, 0.1), (0.9, 0.8, 0.7)), ((16.2, -9.6, 0.05), (0.95, 0.85, 0.7)), ((-4.6, -7.8, 0.5), (0.75, 0.65, 0.55)),
    ((4.6, -9.2, 0.6), (0.65, 0.6, 0.5)), ((-13.0, -11.0, 0.55), (0.95, 0.8, 0.65)), ((5.0, -2.2, 0.5), (0.8, 0.7, 0.75)), ((-2.9, -0.6, 0.6), (0.7, 0.65, 0.7)),
    ((-12.5, 1.2, 0.3), (1.2, 1.0, 0.9)), ((14.6, 1.6, 0.3), (1.3, 1.1, 1.0))]


_MEMO = {}


def remembered(fn):
    """Merkt sich das letzte Ergebnis je Funktion: Beim Bauen fragen viele Stellen dieselben Punktfelder nacheinander ab."""
    def inner(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        key = (x.shape, y.shape, float(x.flat[0]), float(x.flat[-1]), float(y.flat[0]), float(y.flat[-1]), float(x.sum()), float(y.sum())) if x.size else None
        if _MEMO.get(fn.__name__, (None, None))[0] != key:
            _MEMO[fn.__name__] = (key, fn(x, y))
        return _MEMO[fn.__name__][1]
    return inner


def along(x, y, line, r):
    """Schlauch entlang eines Linienzugs mit Radius r."""
    d = None
    for a, b in zip(line[:-1], line[1:]):
        e = capsule(x, y, a, b, r)[0]
        d = e if d is None else np.minimum(d, e)
    return d


def land(x, y):
    """Küstenlinie: Strand, Landbrücke und das Land im Norden."""
    d = smin(ellipse(x, y, (0, -13.6), (19.5, 6.6)), along(x, y, BRIDGE, 4.3), 2.0)
    north = smin(ellipse(x, y, (-9, 12), (17, 11.5)), ellipse(x, y, (9, 12.5), (17, 11.0)), 3.0)
    return smin(d, north, 2.5) + 0.55 * wobble(x, y, 0.22, 3.0) + 0.3 * wobble(x, y, 0.6, 4.0)      # zerlappte Küste


def sand(x, y):
    """Höhe des Sandes: flacher Strand, der unter Wasser sanft abfällt; an Land Dünen."""
    d = -land(x, y)                                      # > 0 landeinwärts
    under = np.maximum(SEA_FLOOR, 0.20 * d - 0.012 * d * d * (d < 0))
    over = 0.95 * (1 - np.exp(-np.maximum(d, 0) / 3.0)) + 0.22 * wobble(x, y, 0.42, 7.0) * step(0.8, 4.0, d)
    dunes = 0.5 * wobble(x, y, 0.75, 9.0, 2) * step(1.5, 5.0, d) * step(0.5, 3.0, places(x, y)) * step(1.4, 3.6, path_distance(x, y))      # Dünen und Mulden
    return np.where(d < 0, under, over + dunes)


def lower(x, y):
    """Grasland 1: Rücken der Landbrücke und untere Terrasse (mit einer Landzunge nach Westen)."""
    terrace = smin(smin(ellipse(x, y, (-9.5, 8.5), (10.5, 6.6)), ellipse(x, y, (9.5, 8.0), (10.0, 6.4)), 2.5), ellipse(x, y, (-13.5, 3.4), (4.2, 3.4)), 1.6)
    foot = smin(along(x, y, BRIDGE, 3.3), terrace, 1.8) + 0.6 * wobble(x, y, 0.33, 11.0) + 0.35 * wobble(x, y, 0.8, 12.0)      # zerklüftete Kante
    tip = 0.62 * step(-8.6, -11.4, y)                    # zum Strand hin taucht der Rücken in den Sand ab: kein Absatz am Wegbeginn
    return foot, 1.05 - tip + (T1 - 1.05) * step(-8.4, 1.6, y) + 0.14 * wobble(x, y, 0.35, 5.0) * step(1.0, 4.0, y)


def upper(x, y):
    """Grasland 2: obere Terrasse mit der Rampe, die von der unteren heraufführt."""
    ramp, t = capsule(x, y, RAMP_A, RAMP_B, RAMP_R)
    terrace = smin(ellipse(x, y, (-7, 18.5), (15, 9.4)), ellipse(x, y, (11.5, 18.0), (10.5, 7.6)), 3.0) + 0.5 * wobble(x, y, 0.28, 17.0)
    top = np.where(terrace < -0.25, T2, T1 + (T2 - T1) * np.clip(t / RAMP_TOP, 0, 1))      # gleichmäßig steigend bis zur Kante der Terrasse
    return smin(terrace, ramp, 0.8), top + 0.10 * wobble(x, y, 0.4, 9.0) * step(0.0, -1.5, terrace)


def hill(x, y):
    """Grashügel im Westen der oberen Terrasse."""
    r = np.hypot(x - HILL[0], y - HILL[1])
    return r - 6.2 + 0.7 * wobble(x, y, 0.4, 51.0) + 0.3 * wobble(x, y, 0.9, 52.0), T2 + 3.4 * np.clip(1 - (r / 6.4) ** 2, 0, 1) ** 1.3


def spire(x, y):
    """Felsnadel im Osten: ein Klotz mit kleinem Grasdach."""
    r = np.hypot((x - SPIRE[0]) / 1.15, y - SPIRE[1])
    return r - 2.9 + 0.35 * wobble(x, y, 0.6, 61.0), np.full(np.shape(x), 10.8) + 0.5 * wobble(x, y, 0.5, 62.0)


def tower_bumps(x, y):
    """So weit weicht die Turmwand vom Kreis ab: große Beulen und kurze Vorsprünge statt einer glatten Walze."""
    return 0.6 * wobble(x, y, 0.33, 23.0) + 0.42 * wobble(x, y, 0.9, 29.0, 2)


def tower(x, y):
    """Felsturm: (Grundriss des oberen Teils, Grundriss des Absatzes darunter)."""
    r = np.hypot(x - TOWER[0], y - TOWER[1]) + tower_bumps(x, y)
    return r - TOWER_R, r - TIER_R


def spiral(x, y):
    """Absatz rund um den Felsturm mit dem Wendelpfad: flach, wo die Rampe von der oberen Terrasse ankommt, dann im Uhrzeigersinn
    ansteigend bis zur Turmspitze. Dazu die Rampe selbst. Gibt (Grundriss, Höhe der Oberseite) zurück."""
    ring = tower(x, y)[1]
    turn = (SPIRAL_START - np.degrees(np.arctan2(y - TOWER[1], x - TOWER[0]))) % 360.0
    top = TIER + (TOWER_TOP - TIER) * np.clip(turn / SPIRAL_ARC, 0, 1) * (turn <= SPIRAL_ARC)
    ramp, t = capsule(x, y, RAMP2_A, RAMP2_B, RAMP2_R)
    return smin(ring, ramp, 0.5), np.where(ring > 0, T2 + (TIER - T2) * np.clip(t / 0.9, 0, 1), top)


def spiral_line(radius=None, step_deg=12.0):
    """Mittellinie des Wendelpfads als Punktfolge (folgt der buckligen Turmwand)."""
    radius = (TOWER_R + TIER_R) / 2 if radius is None else radius
    out = []
    for deg in np.arange(-6.0, SPIRAL_START - SPIRAL_ARC + 4.0, -step_deg):
        a, r = np.radians(deg), radius
        for _ in range(3):                               # die Wand ist bucklig: Radius nachführen
            r = radius - float(tower_bumps(np.array([TOWER[0] + r * np.cos(a)]), np.array([TOWER[1] + r * np.sin(a)]))[0])
        out.append((TOWER[0] + r * np.cos(a), TOWER[1] + r * np.sin(a)))
    return out


PATH = PATH_LOW + spiral_line() + [(TOWER[0] + 3.6, TOWER[1] + 1.6)]      # ganzer Weg: Strand, Terrassen, Rampe, Wendelpfad, Turmspitze
PATH_POINTS = polyline(PATH, 0.25)[0]


def quiet(x, y):
    """0 am Teich und am Wasserfall (dort liegt der Boden auf fester Höhe), 1 ab gut 3 m Abstand."""
    return step(0.4, 3.2, np.hypot(x - POND[0], y - POND[1]) - POND_R) * step(0.4, 3.0, np.hypot(x - FALL[0], y - FALL[1] - 0.6) - 1.2)


def wild_land(x, y):
    """Das freie Gelände ohne Rücksicht auf den Weg: (lange Wellen, Hügel und Senken von gut 10 m Breite und bis über 1 m Höhe samt
    Schollen mit Stufen von etwa 1,5 m). Auf der Landbrücke nur die Wellen."""
    gentle = 0.55 * wobble(x, y, 0.30, 61.0, 3) + 0.20 * wobble(x, y, 0.62, 67.0, 2)
    wild = (1.0 * wobble(x, y, 0.55, 71.0, 2) + 0.75 * np.tanh(4.0 * wobble(x, y, 0.42, 83.0, 2))) * step(-2.0, 4.0, y)
    return gentle, wild


@remembered
def path_near(x, y):
    """(Abstand zum Weg, Auf und Ab des Wegs an der nächsten Stelle – weich gemittelt über die nahen Wegpunkte, damit in Kurven
    keine Streifen entstehen)."""
    d = path_distance(x, y)
    acc, tot = np.zeros(np.shape(x)), np.zeros(np.shape(x))
    for i in range(0, len(PATH_POINTS), 2):
        e = np.hypot(x - PATH_POINTS[i, 0], y - PATH_POINTS[i, 1])
        w = np.exp(-np.clip(e * e - d * d, 0, 60.0) / 1.6)
        acc, tot = acc + w * PATH_WAVES[i], tot + w
    return d, acc / np.maximum(tot, 1e-9)


def path_waves():
    """Auf und Ab des Wegs je Wegpunkt: Buckel und Mulden entlang der Mittellinie, in der Steigung begrenzt, damit der Weg
    begehbar bleibt. Am Strand beginnt er eben; auf den Rampen und zum Felsturm hin läuft das Auf und Ab aus."""
    x, y = PATH_POINTS[:, 0], PATH_POINTS[:, 1]
    s = np.arange(len(x)) * 0.25
    low = len(polyline(PATH_LOW, 0.25)[0]) * 0.25
    ramps = np.minimum(capsule(x, y, RAMP_A, RAMP_B, RAMP_R)[0], capsule(x, y, RAMP2_A, RAMP2_B, RAMP2_R)[0])
    h = 0.60 * np.sin(2 * np.pi * s / 17.0 + 4.3) + 0.38 * np.sin(2 * np.pi * s / 9.5 + 1.1)      # Buckel und Mulden von Hand gesetzt: bis 0,9 m
    h = h * step(4.0, 11.0, s) * step(low - 2.0, low - 9.0, s) * (0.35 + 0.65 * step(0.0, 3.5, ramps)) * quiet(x, y)
    for _ in range(3):                                                      # höchstens 0,28 m Anstieg je Meter aus dem Auf und Ab
        for i in list(range(1, len(h))) + list(range(len(h) - 2, -1, -1)):
            j = i - 1 if i > 0 and abs(h[i] - h[i - 1]) > 0.07 else None
            if j is not None:
                h[i] = h[j] + np.clip(h[i] - h[j], -0.07, 0.07)
    return h


def relief(x, y):
    """Unruhe des Bodens, damit keine Ebene flach ist: (sanft, alles). Abseits des Wegs das freie Gelände aus wild_land(); der Weg
    selbst folgt dessen geglättetem Auf und Ab (path_waves) – er liegt mal in einer Mulde, mal auf einem Rücken, mit Böschungen
    links und rechts. Ruhig bleibt es an den gebauten Orten und Szenen; am Teich und am Wasserfall liegt der Boden fest."""
    still, (dist, wave) = quiet(x, y), path_near(x, y)
    gentle, wild = wild_land(x, y)
    calm = step(0.0, 1.5, np.hypot(x - TREE[0], y - TREE[1]) - 4.3) * step(0.0, 1.4, np.hypot(x - MILL[0], y - MILL[1]) - 4.4) * step(0.0, 1.6, sites(x, y))
    away = step(1.5, 4.8, dist)
    return still * gentle * (0.45 + 0.55 * step(1.0, 5.0, dist)), still * (wave * (1 - away) + (gentle + calm * wild) * away)


def scree(x, y, seed):
    """Wo eine Felswand eingestürzt ist und als Geröllhang ausläuft (0 = senkrechte Wand, 1 = Hang von gut 30 Grad, den man
    hinaufsteigen kann). In großen Flecken von 10 bis 15 m, damit ein Hang von oben bis unten gleichmäßig fällt. Nicht am Weg, an
    den Rampen, am Teich, an den gebauten Orten, am Felsturm, an der Landbrücke und am Rand des Gebiets."""
    return step(-0.12, 0.12, wobble(x, y, 0.19, seed * 13.0 + 5.0, 2)) * scree_keep(x, y)


@remembered
def scree_keep(x, y):
    """Wo Geröll liegen darf (1) und wo nicht (0)."""
    keep = step(1.5, 3.5, np.hypot(x - POND[0], y - POND[1]) - POND_R) * step(2.5, 4.5, np.hypot(x - FALL[0], y - FALL[1])) * step(1.8, 3.2, path_distance(x, y))
    keep = keep * step(2.0, 3.5, capsule(x, y, RAMP_A, RAMP_B, RAMP_R)[0]) * step(2.0, 3.5, capsule(x, y, RAMP2_A, RAMP2_B, RAMP2_R)[0])
    return keep * step(0.8, 2.2, places(x, y)) * step(1.0, 2.5, tower(x, y)[1]) * step(-1.0, 1.5, y) * step(26.0, 24.5, y) * step(24.5, 23.0, np.abs(x))


def mesa(x, y, m):
    """Kuppe (Felsstufe mit Grasdach): (Grundriss, Höhe der Oberseite). m = (x, y, Halbachse x, Halbachse y, Höhe des Dachs, Kennzahl)."""
    cx, cy, rx, ry, top, seed = m
    foot = ellipse(x, y, (cx, cy), (rx, ry)) + 0.40 * wobble(x, y, 0.8, seed, 2) + 0.16 * wobble(x, y, 1.9, seed + 2.0, 2)
    return foot, top + 0.22 * wobble(x, y, 0.6, seed + 5.0, 2) + 0.05 * ((x - cx) * np.cos(seed) + (y - cy) * np.sin(seed))      # leicht gekippt


def base_bodies(x, y):
    """Die großen Graskörper ohne Kuppen: Terrassen, Hügel, Felsnadel, Wendelpfad (Aufbau wie bodies)."""
    gentle, total = relief(x, y)
    (f1, t1), (f2, t2), (f3, t3), (f4, t4), (f5, t5) = lower(x, y), upper(x, y), hill(x, y), spire(x, y), spiral(x, y)
    fade = 1.0 - step(0.75, 1.0, (t5 - TIER) / (TOWER_TOP - TIER))       # oben am Turm kommt der Wendelpfad genau auf der Spitze an
    wall = np.full(np.shape(x), WALL)
    return [(f1, t1 + np.maximum(total, -1.25), 1.0, WALL + SCREE * scree(x, y, 1.0)), (f2, t2 + total, 2.0, WALL + SCREE * scree(x, y, 2.0)),
            (f3, t3 + 0.6 * total, 4.0, WALL + SCREE * scree(x, y, 4.0)), (f4, t4 + 0.5 * (total - gentle), 5.0, wall), (f5, t5 + gentle * fade, 3.0, wall)]


def bodies(x, y):
    """Alle Graskörper: (Grundriss, Höhe der Oberseite, Kennzahl für das Zufallsmuster der Kante, Ausladung der Felswand je Meter
    nach unten). Die Oberseiten tragen die Unruhe aus relief(). Terrassen und Hügel haben stellenweise Geröllhänge statt Wänden.
    Dazu die Kuppen (MESAS): Felsstufen mit eigenem Grasdach auf vielen verschiedenen Höhen."""
    wall = np.full(np.shape(x), WALL)
    return base_bodies(x, y) + [mesa(x, y, m) + (m[5], wall) for m in MESAS]


def base_height(x, y):
    """Höhe der Lauffläche ohne Kuppen (darauf werden die Kuppen gesetzt)."""
    px, py = np.array([float(x)]), np.array([float(y)])
    h = sand(px, py)
    for foot, top, _seed, _flare in base_bodies(px, py):
        h = np.where(foot < 0, np.maximum(h, top + 0.07), h)
    return float(h[0])


def find_mesas(count=13):
    """Kuppen verteilen: auf Terrassen und Hügelflanke, abseits von Weg, Rampen, Teich, Orten und Szenen. Jede dritte bekommt eine
    kleinere zweite Stufe obendrauf. Höhen von 1,2 bis 2,1 m über dem Boden (mit einem Sprung zu schaffen), die zweite Stufe
    noch einmal 1,3 bis 1,9 m darüber. Dazu zwei Felsplatten am Strand."""
    rng, out = np.random.default_rng(31), []
    for _ in range(3000):
        if len([m for m in out if m[5] < 100]) >= count:
            break
        x, y, r = rng.uniform(-21, 21), rng.uniform(1.0, 26.5), rng.uniform(1.5, 3.4)
        px, py = np.array([x]), np.array([y])
        ramps = min(float(capsule(px, py, RAMP_A, RAMP_B, RAMP_R)[0][0]), float(capsule(px, py, RAMP2_A, RAMP2_B, RAMP2_R)[0][0]))
        free = min(float(path_distance(px, py)[0]) - 1.7, float(places(px, py)[0]) - 0.9, float(tower(px, py)[1][0]) - 0.4, ramps - 0.9,
                   np.hypot(x - POND[0], y - POND[1]) - POND_R - 1.2, np.hypot(x - FALL[0], y - FALL[1]) - 1.8, np.hypot(x - SPIRE[0], y - SPIRE[1]) - 3.4)
        on_land = min(float(lower(px, py)[0][0]), float(upper(px, py)[0][0]), float(hill(px, py)[0][0])) < -0.3 * r
        if free < r or not on_land or any(np.hypot(x - m[0], y - m[1]) < r + max(m[2], m[3]) + 0.7 for m in out):
            continue
        seed, ground_h = 10.0 + len(out), base_height(x, y)
        top = ground_h + rng.uniform(1.2, 2.1)
        out.append((x, y, r * rng.uniform(0.85, 1.15), r * rng.uniform(0.8, 1.1), top, seed))
        if r > 2.2 and len(out) % 3 != 1:                                # zweite Stufe
            a = rng.uniform(0, 2 * np.pi)
            out.append((x + 0.35 * r * np.cos(a), y + 0.35 * r * np.sin(a), 0.5 * r, 0.46 * r, top + rng.uniform(1.3, 1.9), seed + 100.0))
    for x, y, r, rise, seed in ((-16.6, -14.4, 2.3, 1.5, 41.0), (16.2, -15.6, 2.0, 1.2, 43.0)):
        out.append((x, y, r, r * 0.85, base_height(x, y) + rise, seed))
    for x, y, r, rise, seed in GATES:
        out.append((x, y, r, r * 0.9, base_height(x, y) + rise, seed))
    return out


@remembered
def path_distance(x, y):
    return to_line(x, y, PATH_POINTS[::2])


def ground(x, y):
    """Lauffläche (für Kollision und Bewuchs): die höchste begehbare Fläche an jeder Stelle."""
    h = sand(x, y)
    for foot, top, _seed, flare in bodies(x, y):
        h = np.where(foot < 0, np.maximum(h, top + 0.07), h)
        slope = top - (np.maximum(foot, 0) + LIP) / flare                 # Geröllhang: fällt von der Kante nach außen ab (wie gelaende.body)
        h = np.where((foot >= 0) & (flare > 0.3) & (slope > top - 4.0), np.maximum(h, slope), h)
    return np.where(tower(x, y)[0] < 0, TOWER_TOP, h)


def height(x, y):
    """Höhe der Lauffläche an einem Punkt."""
    return float(ground(np.array([float(x)]), np.array([float(y)]))[0])


def land_rocks(count=26, teeth=10):
    """Felsbrocken an Land: verstreut im Gras und am Strand, abseits des Wegs und der gebauten Orte, in sehr verschiedenen Größen.
    Die ersten sind Felszähne: schlanke, mehrere Meter hohe Klötze, die schief aus dem Boden ragen."""
    rng = np.random.default_rng(77)
    out = []
    for _ in range(600):
        x, y = rng.uniform(-22, 22), rng.uniform(-17, 26)
        size = rng.uniform(0.5, 1.0) ** 2 * 2.1 + 0.35
        if len(out) < teeth:
            size = rng.uniform(1.0, 1.5)
        ahead = np.hypot(x - START[0], y - START[1]) < 5.0 + size or (abs(x - START[0]) < 2.6 + size and START[1] < y < PATH_LOW[1][1])      # freier Blick vom Start auf den Weg
        if len(out) >= count or ahead or height(x, y) < 0.35 or float(path_distance(np.array([x]), np.array([y]))[0]) < 2.2 + size:
            continue
        clear = min(np.hypot(x - POND[0], y - POND[1]) - POND_R - 1.2, float(places(np.array([x]), np.array([y]))[0]) - 1.2, float(tower(np.array([x]), np.array([y]))[1][0]) - 0.5)
        if clear < size or any(np.hypot(x - c[0], y - c[1]) < size + r[0] + 0.6 for c, r in out):
            continue
        r = (size * rng.uniform(0.8, 1.25), size * rng.uniform(0.75, 1.1), size * rng.uniform(0.6, 1.15))
        if len(out) < teeth:
            r = (r[0] * 0.85, r[1] * 0.85, size * rng.uniform(2.4, 3.8))
            out.append(((x, y, height(x, y) + r[2] * 0.5), r))
            continue
        out.append(((x, y, height(x, y) + r[2] * rng.uniform(-0.1, 0.35)), r))
    return out


def sites(x, y):
    """Abstand zu den kleinen Szenen (SITES)."""
    return np.minimum.reduce([np.hypot(x - sx, y - sy) - r for sx, sy, r in SITES.values()])


def places(x, y):
    """Abstand zu den gebauten Orten (Mühle, Baum, Steg, Leuchtturm) und den kleinen Szenen: Bewuchs und Fels halten dort Abstand."""
    jetty = capsule(x, y, JETTY_A, (JETTY_B[0] + 0.82 * 3.8, JETTY_B[1] + 0.58 * 3.8), 2.0)[0]
    return np.minimum.reduce([jetty, np.hypot(x - MILL[0], y - MILL[1]) - 2.9, np.hypot(x - TREE[0], y - TREE[1]) - 3.3, np.hypot(x - LIGHT[0], y - LIGHT[1]) - LIGHT_R - 0.6,
                              sites(x, y)])


GATES = [  # von Hand gesetzte Felsen am Weg: Mitte (x, y), Radius, Höhe über dem Boden, Kennzahl
    (-2.2, 2.6, 1.3, 3.4, 51.0), (3.4, 1.6, 1.25, 2.8, 53.0),       # Felstor am Ende der Landbrücke: der Weg führt hindurch
    (7.0, 15.2, 1.9, 2.0, 55.0), (6.6, 14.7, 1.0, 3.9, 155.0),      # Stufenfels an der oberen Terrasse
    (15.6, 12.6, 1.3, 1.6, 59.0)]
MESAS = []
PATH_WAVES = np.zeros(len(PATH_POINTS))
PATH_WAVES = path_waves()                                # erst das Auf und Ab des Wegs, dann die Kuppen, dann die Brocken obendrauf
MESAS = find_mesas()
BOULDERS += land_rocks()                                 # die Brocken im Wasser stehen oben von Hand, die an Land kommen dazu
