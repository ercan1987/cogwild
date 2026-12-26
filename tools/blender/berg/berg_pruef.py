"""Prüft den Hauptweg des Bergs gegen die geformten Körper, ohne etwas zu bauen: Steht die Lauffläche dort, wo der Weg sie
erwartet, ist über jedem Wegpunkt Platz für die Figur (2,6 m), und ist die Fahrt jedes Aufzugs frei?
Aufruf: python3 tools/blender/berg/berg_pruef.py"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "umwelt"), os.path.join(HERE, "..", "welt1"), os.path.join(HERE, "..")]
import berg_fels as fels  # noqa: E402
import berg_weg as W  # noqa: E402


def saeule(x, y, z):
    """Feldwerte (Fels oder Gras, negativ = fest) in einer Säule von 1 m unter bis 3 m über dem Wegpunkt."""
    g = fels.Gitter((x - 0.5, -z - 0.5, y - 1.5), (x + 0.5, -z + 0.5, y + 3.0), 0.5)
    fe, gr = fels.felder(g)
    i, j = len(g.ax[0]) // 2, len(g.ax[1]) // 2
    return g.ax[2], np.minimum(fe, gr)[i, j]


def main():
    zu, loch = [], []
    for n, (x, y, z) in enumerate([p[:3] for p in W.WEG]):
        hoch, feld = saeule(x, y, z)
        if feld[(hoch > y + 0.9) & (hoch < y + 2.7)].min() < -0.05:
            zu.append(n)
        if y > 6.0 and feld[(hoch > y - 1.3) & (hoch < y + 0.2)].min() > 0.1:      # darunter ist Strand – der gehört nicht zum Fels
            loch.append(n)
    print(f"Wegpunkte {len(W.WEG)}: verschüttet {len(zu)} {zu[:60]}, ohne Boden {len(loch)} {loch[:60]}")
    return len(zu) + len(loch)


def aufzuege():
    """Ist die Fahrt jedes Aufzugs frei? Geprüft wird der Raum der Figur über der Plattform: hinauf, über die Kante, absetzen."""
    schlecht = 0
    for a in W.AUFZUEGE:
        oben = a["y1"] + 1.0
        fahrt = [(a["x"], y, a["z"]) for y in np.arange(a["y0"] + 1.0, oben, 1.0)]
        fahrt += [(a["x"] + (a["ox"] - a["x"]) * t, oben, a["z"] + (a["oz"] - a["z"]) * t) for t in np.linspace(0, 1, 14)]
        eng = []
        for x, y, z in fahrt:
            g = fels.Gitter((x - 1.0, -z - 1.0, y + 0.5), (x + 1.0, -z + 1.0, y + 2.0), 0.5)
            fe, gr = fels.felder(g)
            if float(np.minimum(fe, gr).min()) < 0.3:
                eng.append((round(x, 1), round(y, 1), round(z, 1)))
        schlecht += len(eng)
        print(f"Aufzug {a['stufe']} am Winkel {a['winkel'] % 360:.0f}: hält oben {'auf der Schulter' if a['auf_schulter'] else 'vor der Kante'}, Fahrt {'frei' if not eng else 'versperrt bei ' + str(eng[:4])}")
    return schlecht


if __name__ == "__main__":
    sys.exit(1 if main() + aufzuege() else 0)
