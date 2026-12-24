"""Greift Linien der Vorlage am 3D-Kopf ab: Bildpunkte im 707er-Rahmen von docs/konzept/odette/gesicht_vorn_gross.png werden mit der
Kamera des Prüfbilds auf die Kopfform geworfen (vorlage_vorschau.cast) und als (x, z) in den Maßen von odette_body ausgegeben.
Daraus stammen die Tabellen BROWS, TOP und LOW in odette_paint.py – nach jeder Änderung an der Kopfform neu abgreifen.
Aufruf: python3 tools/blender/odette/vorlage_abgreifen.py"""
import sys

sys.argv = sys.argv[:1]
import numpy as np

import vorlage_vorschau as vv

LINES = {                                             # in stark vergrößerten Ausschnitten der Vorlage abgelesen
    "Kappe, ihre rechte Seite": [(437, 322), (425, 315), (400, 305), (375, 297), (350, 288), (325, 270), (300, 257), (275, 252), (250, 254), (235, 262), (220, 278), (205, 293)],
    "Kappe, ihre linke Seite": [(450, 315), (462, 305), (475, 298), (487, 290), (500, 283), (512, 276), (525, 270)],
    "Feldrand, ihre rechte Seite": [(198, 300), (185, 325), (172, 350), (160, 375), (150, 400), (138, 450), (128, 475), (120, 500), (127, 525), (135, 550), (150, 600), (164, 625), (178, 650),
                                    (199, 675), (220, 700), (245, 725), (270, 750), (290, 775), (310, 800), (326, 820)],
    "Braue rechts, Oberkante": [(190, 300), (200, 281), (225, 274), (250, 271.4), (275, 272), (300, 279), (325, 288), (337, 296), (345, 303)],
    "Braue rechts, Unterkante": [(190, 312), (200, 302), (225, 291.4), (250, 288), (275, 288.6), (300, 294), (325, 305), (337, 313.6), (345, 314)],
    "Braue links, Oberkante": [(528, 296), (537, 280), (550, 268), (562, 263), (575, 260.5), (585, 261), (597, 265), (606, 277)],
    "Braue links, Unterkante": [(535, 310), (545, 292), (550, 285.5), (562, 280), (575, 276), (585, 275), (597, 279), (605, 290)],
    "Umriss links, 4 Bildpunkte nach innen": [(x - 4, y) for x, y in vv.FAR],
}


def main():
    for name, pts in LINES.items():
        p = vv.cast(np.array([a for a, _b in pts], float), np.array([b for _a, b in pts], float))
        print(name)
        print("   " + " ".join(f"({q[0]:+.3f},{q[2]:.3f})" if abs(q[1]) < 0.3 else "(daneben)" for q in p))


if __name__ == "__main__":
    main()
