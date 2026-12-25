"""Grundriss der Grafikprobe (Klapperklippen, Vorlage A): ein Strand im Süden, eine schmale Landbrücke mit Steinplattenweg zwischen
Lagune (Westen) und Bucht (Osten), darüber zwei Grasterrassen mit Teich und Wasserfall, ein Hügel, eine Felsnadel und der Fuß des
Klapperfelsens. Alle Flächen sind Funktionen von (x, y): Abstandsfelder der Grundrisse (negativ = innen) und Höhen. Daraus bauen
gelaende.py die Netze und streuung.py den Bewuchs. Blender-Achsen: x Osten, y Norden, z oben; Meeresspiegel z = 0. Im Spiel wird y zu -Z."""
import numpy as np

from felder import capsule, ellipse, polyline, smin, step, to_line, wobble

SEA_FLOOR = -2.6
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
BOULDERS = [  # Felsbrocken: Mitte (x, y, z), Halbachsen
    ((8.4, -3.6, 0.25), (1.5, 1.25, 1.15)), ((11.6, -1.2, 0.15), (1.1, 0.95, 0.85)), ((6.2, -7.2, 0.45), (1.0, 0.85, 0.75)), ((8.6, -14.8, 0.95), (1.5, 1.25, 1.0)),
    ((-6.4, -3.4, 0.2), (1.25, 1.05, 0.95)), ((-9.4, -6.2, 0.1), (0.9, 0.8, 0.7)), ((16.2, -9.6, 0.05), (0.95, 0.85, 0.7)), ((-4.6, -7.8, 0.5), (0.75, 0.65, 0.55)),
    ((4.6, -9.2, 0.6), (0.65, 0.6, 0.5)), ((-13.0, -11.0, 0.55), (0.95, 0.8, 0.65)), ((5.0, -2.2, 0.5), (0.8, 0.7, 0.75)), ((-2.9, -0.6, 0.6), (0.7, 0.65, 0.7)),
    ((-12.5, 1.2, 0.3), (1.2, 1.0, 0.9)), ((14.6, 1.6, 0.3), (1.3, 1.1, 1.0))]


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
    return smin(d, north, 2.5) + 0.55 * wobble(x, y, 0.22, 3.0)


def sand(x, y):
    """Höhe des Sandes: flacher Strand, der unter Wasser sanft abfällt; an Land Dünen."""
    d = -land(x, y)                                      # > 0 landeinwärts
    under = np.maximum(SEA_FLOOR, 0.20 * d - 0.012 * d * d * (d < 0))
    over = 0.95 * (1 - np.exp(-np.maximum(d, 0) / 3.0)) + 0.22 * wobble(x, y, 0.42, 7.0) * step(0.8, 4.0, d)
    return np.where(d < 0, under, over)


def lower(x, y):
    """Grasland 1: Rücken der Landbrücke und untere Terrasse (mit einer Landzunge nach Westen)."""
    terrace = smin(smin(ellipse(x, y, (-9.5, 8.5), (10.5, 6.6)), ellipse(x, y, (9.5, 8.0), (10.0, 6.4)), 2.5), ellipse(x, y, (-13.5, 3.4), (4.2, 3.4)), 1.6)
    foot = smin(along(x, y, BRIDGE, 3.3), terrace, 1.8) + 0.45 * wobble(x, y, 0.33, 11.0)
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
    return r - 6.2 + 0.5 * wobble(x, y, 0.4, 51.0), T2 + 3.4 * np.clip(1 - (r / 6.4) ** 2, 0, 1) ** 1.3


def spire(x, y):
    """Felsnadel im Osten: ein Klotz mit kleinem Grasdach."""
    r = np.hypot((x - SPIRE[0]) / 1.15, y - SPIRE[1])
    return r - 2.9 + 0.35 * wobble(x, y, 0.6, 61.0), np.full(np.shape(x), 10.8) + 0.5 * wobble(x, y, 0.5, 62.0)


def tower(x, y):
    """Felsturm: (Grundriss des oberen Teils, Grundriss des Absatzes darunter)."""
    r = np.hypot(x - TOWER[0], y - TOWER[1]) + 0.6 * wobble(x, y, 0.33, 23.0)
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
            r = radius - 0.6 * float(wobble(np.array([TOWER[0] + r * np.cos(a)]), np.array([TOWER[1] + r * np.sin(a)]), 0.33, 23.0)[0])
        out.append((TOWER[0] + r * np.cos(a), TOWER[1] + r * np.sin(a)))
    return out


PATH = PATH_LOW + spiral_line() + [(TOWER[0] + 3.6, TOWER[1] + 1.6)]      # ganzer Weg: Strand, Terrassen, Rampe, Wendelpfad, Turmspitze
PATH_POINTS = polyline(PATH, 0.25)[0]


def bodies(x, y):
    """Alle Graskörper: (Grundriss, Höhe der Oberseite, Kennzahl für das Zufallsmuster der Kante)."""
    return [lower(x, y) + (1.0,), upper(x, y) + (2.0,), hill(x, y) + (4.0,), spire(x, y) + (5.0,), spiral(x, y) + (3.0,)]


def path_distance(x, y):
    return to_line(x, y, PATH_POINTS[::2])


def ground(x, y):
    """Lauffläche (für Kollision und Bewuchs): die höchste begehbare Fläche an jeder Stelle."""
    h = sand(x, y)
    for foot, top, _seed in bodies(x, y):
        h = np.where(foot < 0, np.maximum(h, top + 0.07), h)
    return np.where(tower(x, y)[0] < 0, TOWER_TOP, h)


def height(x, y):
    """Höhe der Lauffläche an einem Punkt."""
    return float(ground(np.array([float(x)]), np.array([float(y)]))[0])


def places(x, y):
    """Abstand zu den gebauten Orten (Mühle, Baum, Steg, Leuchtturm): Bewuchs hält dort Abstand."""
    jetty = capsule(x, y, JETTY_A, (JETTY_B[0] + 0.82 * 3.8, JETTY_B[1] + 0.58 * 3.8), 2.0)[0]
    return np.minimum.reduce([jetty, np.hypot(x - MILL[0], y - MILL[1]) - 2.9, np.hypot(x - TREE[0], y - TREE[1]) - 3.3, np.hypot(x - LIGHT[0], y - LIGHT[1]) - LIGHT_R - 0.6])
