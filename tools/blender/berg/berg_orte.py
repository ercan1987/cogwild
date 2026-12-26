"""Orte der ersten Zone (Ankunftsbucht und Muschelhafen) in Spielachsen (x Ost, y hoch, z Süd): eine Quelle für die Modelle
(berg_bauten.py) und für die Stationen im Level (tools/levelgen/berg/zone_hafen.py)."""
import math

import berg_form as F
import berg_weg as W


def polar(th, rho, y=0.0):
    return (rho * math.cos(math.radians(th)), y, rho * math.sin(math.radians(th)))


def strand(th, innen, hoch=0.0):
    """Ort auf dem Strand: innen Meter landeinwärts vom Ufer (negativ = im Meer), auf Bodenhöhe + hoch."""
    x, _y, z = polar(th, float(F.ufer(th)) - innen)
    return (x, float(F.grund(x, z)) + hoch, z)


def hafen():
    """Pfahlhafen: Decks (Mitte, Radius, Hütte mit Dachspitze), Kran auf dem Hauptdeck."""
    rb = float(F.ufer(50.0))
    orte = [(polar(50.0, rb + 15.0, 2.6), 8.5)] + [(polar(50.0 + da, rb + dr, 2.6 + dh), r)
                                                  for da, dr, dh, r in ((-9.0, 10.0, 0.8, 5.0), (7.0, 27.0, 0.4, 5.5), (-5.0, 31.0, 1.4, 4.6), (10.0, 9.0, 1.0, 4.4))]
    decks = []
    for k, ((x, y, z), r) in enumerate(orte):
        hr = r * 0.42
        decks.append({"ort": (x, y, z), "r": r, "haus": (x + r * 0.25, y, z - r * 0.2), "haus_r": hr, "haus_yaw": k * 1.7 + 3.4, "dach": y + 2.6 + hr * 1.3})
    mx, my, mz = orte[0][0]
    return {"decks": decks, "kran": (mx - 4.5, my, mz - 5.0), "kran_yaw": 2.2, "kran_s": 1.7, "kran_hoch": 3.8 * 1.7 - 0.3}


def leuchtturm():
    """Leuchtturm auf dem Leuchtfels: Fuß, Größe, Höhe des Umgangs; radius(h) = Turmradius in der Höhe h über dem Fuß."""
    fels = next(k for k in W.KLOETZE if k.zweck == "leuchtturm")
    s = 2.3
    hoch = 8.4 * s
    fuss = float(fels.oben(fels.x, fels.z)) - 0.5
    return {"x": fels.x, "z": fels.z, "fuss": fuss, "s": s, "hoch": hoch, "umgang": fuss + hoch + 0.16 * s, "umgang_r": 1.85 * s, "laterne_r": 0.98 * s,
            "radius": lambda h: (1.8 - 0.6 * min(max(h / hoch, 0.0), 1.0)) * s, "fels": fels}


def wrack():
    """Gesunkenes Schiff in der Bucht zwischen Steg und Hafen: steht aufrecht auf dem Grund, der Mast ragt aus dem Wasser."""
    x, _y, z = polar(73.0, float(F.ufer(73.0)) + 36.0)
    grund = float(F.grund(x, z))
    yaw, lang, mast = 0.6, 17.0, 1.8

    def lokal(dx, dy=0.0):
        """Ort (x, z) der Welt zu einem Punkt im Schiff: dx Meter zum Bug, dy Meter nach Backbord."""
        return (x + dx * math.cos(yaw) - dy * math.sin(yaw), z - dx * math.sin(yaw) - dy * math.cos(yaw))

    return {"x": x, "z": z, "grund": grund, "yaw": yaw, "lang": lang, "breit": 5.4, "kiel": grund - 0.2, "korb": 3.4, "mast_lokal": mast, "mast": lokal(mast),
            "truhe": lokal(-3.2), "loch": lokal(-1.9, 5.0), "lokal": lokal}      # das Loch klafft an Backbord (dy > 0), die Truhe steht unter dem Achterdeck
