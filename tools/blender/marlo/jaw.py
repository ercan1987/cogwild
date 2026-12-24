"""Marlos Kiefer: Formschlüssel „Mund_zu“ (Kopfmaße, pose.py). Der Unterkiefer dreht um eine Achse quer durch den Kopf nach oben, bis
die Unterlippe hinter den Schnauzenpolstern liegt. Zunge und untere Zähne gehen mit, die oberen Zähne ziehen sich hinter die Polster
zurück. Im Spiel bewegt src/visual/otter_look.gd den Mund (mouth_open)."""
import math

import numpy as np

from body import MOUTH, MOUTH_R, SMILE

KEY = "Mund_zu"
HINGE, CLOSE = (-0.06, 1.70), math.radians(-22)       # Achse (y, z); Drehung bis zum geschlossenen Mund
RETRACT = (0.0, 0.03, 0.075)                           # Weg der oberen Zähne hinter die Polster


def lip(x):
    """Höhe der Unterlippe (untere Kante der Mundhöhle) über die Breite."""
    t = np.clip(np.abs(x) / MOUTH_R[0], 0, 1)
    return MOUTH[2] + SMILE * x * x - MOUTH_R[2] * np.sqrt(1 - t * t)


def span(q):
    """Bereich des Kiefers zur Seite und nach hinten (ohne oben/unten): 1 vorn in der Mitte, 0 an den Wangen."""
    return np.clip(1 - (np.abs(q[:, 0]) / 0.30) ** 2, 0, 1) * np.clip((-q[:, 1] - 0.16) / 0.14, 0, 1)


def weight(q):
    """Wie stark ein Punkt der Oberfläche dem Unterkiefer folgt: 1 an Unterlippe und Kinn, 0 an Polstern, Wangen und Hals."""
    below = np.clip((lip(q[:, 0]) + 0.03 - q[:, 2]) / 0.03 + 0.5, 0, 1)
    return below * span(q) * np.clip((q[:, 2] - 1.42) / 0.10, 0, 1)


def closed(q, w):
    """Punkte q, mit Gewicht w um die Kieferachse gedreht."""
    a = CLOSE * w
    y, z = q[:, 1] - HINGE[0], q[:, 2] - HINGE[1]
    return np.column_stack([q[:, 0], HINGE[0] + y * np.cos(a) - z * np.sin(a), HINGE[1] + y * np.sin(a) + z * np.cos(a)])


def skin(q):
    """Fell bei geschlossenem Mund."""
    return closed(q, weight(q))


def teeth_and_tongue(q):
    """Mundteile bei geschlossenem Mund: Obere Zähne (über der Zunge) fahren zurück, alles andere folgt dem Kiefer."""
    upper = q[:, 2] > 1.685
    return np.where(upper[:, None], q + np.array(RETRACT), closed(q, span(q)))
