"""Greift Linien der Vorlage am 3D-Kopf ab: Bildpunkte im 707er-Rahmen von docs/konzept/odette/gesicht_vorn_gross.png werden mit der
Kamera des Prüfbilds auf die Kopfform geworfen (vorlage_vorschau.cast) und als (x, z) in den Maßen von odette_body ausgegeben.
Daraus stammen die Tabellen BROWS, TOP und LOW in odette_paint.py – nach jeder Änderung an der Kopfform neu abgreifen.
Zum Schluss die Gegenprobe für Schnabel und Brille: Mundlinie, Nasenloch, Grübchen und Brillenringe des Modells im Bild gegen die Vorlage.
Aufruf: python3 tools/blender/odette/vorlage_abgreifen.py"""
import sys

sys.argv = sys.argv[:1]
import numpy as np

import vorlage_vorschau as vv  # richtet auch den Suchpfad ein

import odette_beak as beak  # noqa: E402
import odette_glasses as glasses  # noqa: E402
import odette_body as body  # noqa: E402
import vorlage_messen as vm  # noqa: E402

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


MOUTH = [(308, 565), (320, 573), (330, 582), (340, 590), (350, 598), (360, 606), (370, 611), (380, 615), (390, 620), (400, 624), (410, 628), (420, 633),
         (430, 639), (440, 646), (450, 655)]                                         # Mitte des Strichs, vom Mundwinkel zur Hakenspitze
SPOTS = {"Nasenloch": ((414, 500), (-beak.NOSTRIL[0], beak.NOSTRIL[1])), "Sommersprosse": ((384, 520), beak.FRECKLE), "Grübchen links": ((556, 566), beak.DIMPLE)}


RIMS = {-1: [(185, 480), (200, 508), (220, 518), (240, 529), (260, 531), (280, 531), (300, 530), (320, 519), (350, 480)],
        1: [(550, 511), (560, 520), (580, 530), (600, 530), (620, 521), (640, 510), (650, 485)]}                 # Brillenringe: dunkelste Linie in den Helligkeitsprofilen


def rims():
    """Brille: wie weit liegen die Punkte der Vorlage vom Ring des Modells entfernt (im Bild)."""
    for s, pts in RIMS.items():
        uv = vm.project(glasses.rim(s, lambda x, z: vm.surface(x, z)[:, 1], 160))
        print(f"Brille {'rechts' if s < 0 else 'links'}: Abstand zur Vorlage " + " ".join(f"{np.linalg.norm(uv - np.array(q), axis=1).min():.0f}" for q in pts) + " Bildpunkte")


def beak():
    """Schnabel: wo erscheint die Mundlinie des Modells im Bild, verglichen mit dem Strich der Vorlage (Höhe an derselben Stelle)."""
    line = vm.project(body.mouth_line(240))
    near = line[: int(np.argmax(line[:, 1]))]                                        # bis zur Hakenspitze
    print("Mundlinie: Vorlage → Modell (Abweichung der Höhe in Bildpunkten)")
    print("   " + " ".join(f"{u}:{np.interp(u, near[:, 0], near[:, 1]) - v:+.0f}" for u, v in MOUTH))
    print(f"   Mundwinkel im Modell bei ({line[0, 0]:.0f},{line[0, 1]:.0f}), Hakenspitze bei ({near[-1, 0]:.0f},{near[-1, 1]:.0f})")
    for name, ((u, v), (x, z)) in SPOTS.items():
        q = np.array([[x, -0.60, z]])
        for _ in range(200):                                                        # Fläche mit Schnabel, aber ohne das Nasenloch – sonst läge der Punkt im Loch
            q[:, 1] += 0.45 * body.face(body.Pushed(body.Points(q)))
        q = vm.project(q)[0]
        print(f"{name}: Vorlage ({u},{v}), Modell ({q[0]:.0f},{q[1]:.0f})")


def main():
    for name, pts in LINES.items():
        p = vv.cast(np.array([a for a, _b in pts], float), np.array([b for _a, b in pts], float))
        print(name)
        print("   " + " ".join(f"({q[0]:+.3f},{q[2]:.3f})" if abs(q[1]) < 0.3 else "(daneben)" for q in p))
    beak()
    rims()


if __name__ == "__main__":
    main()
