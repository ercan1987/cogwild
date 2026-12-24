"""Marlo gegen seine Vorlage prüfen (docs/konzept/stil_otter_moor_entdecker.png, Vorderansicht). Maßstab der Vorlage: 300 px = 1,
Mitte der Figur bei U0, Boden bei VG. Das Prüfbild tools/tests/figur_ortho.tscn zeigt denselben Ausschnitt ohne Perspektive, also
liegen Vorlage und Modell Punkt für Punkt übereinander.
Aufruf: python3 tools/blender/marlo/vorlage_marlo.py <ordner mit ganz.png und kopf.png> [ausgabeordner]
Ausgabe: Abweichung des Umrisses je Höhe (Bildpunkte der Vorlage) und Vergleichsbilder ganz.jpg, kopf.jpg (Vorlage | Modell | übereinander)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "../../../docs/konzept/stil_otter_moor_entdecker.png")
U0, VG, S = 291, 885, 300                             # Mitte (x = 0), Boden (z = 0), Bildpunkte je Einheit
BODY, HEAD = (0, 0, 560, 960), (60, 80, 520, 560)      # Ausschnitte der Vorlage: ganze Figur, Kopf


def px(x, z):
    """Modellmaße (x, z) -> Bildpunkt der Vorlage."""
    return U0 + np.asarray(x) * S, VG - np.asarray(z) * S


def model(u, v):
    """Bildpunkt der Vorlage -> Modellmaße (x, z) in der Ebene von vorn."""
    return (np.asarray(u) - U0) / S, (VG - np.asarray(v)) / S


def figure(img):
    """Maske der Figur: alles, was sich vom Hintergrund abhebt (größtes zusammenhängendes Stück)."""
    a = np.asarray(img, float)
    m = ndimage.binary_opening(np.abs(a - np.median(a[:40, :40].reshape(-1, 3), 0)).sum(2) > 55, iterations=2)
    lab, n = ndimage.label(m)
    return ndimage.binary_fill_holes(lab == 1 + int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))))


def grid(img, box, k):
    """Raster in Modellmaßen (alle 0,2) über einen k-fach vergrößerten Ausschnitt."""
    d = ImageDraw.Draw(img)
    for x in np.arange(-1.0, 1.01, 0.2):
        u = (px(x, 0)[0] - box[0]) * k
        d.line([(u, 0), (u, img.height)], fill=(255, 0, 0) if abs(x) < 0.01 else (0, 0, 0), width=1)
        d.text((u + 3, 3), f"{x:+.1f}", fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    for z in np.arange(0.0, 2.81, 0.2):
        v = (px(0, z)[1] - box[1]) * k
        d.line([(0, v), (img.width, v)], fill=(0, 0, 0), width=1)
        d.text((3, v + 3), f"{z:.1f}", fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    return img


def sheet(box, k):
    c = Image.open(SHEET).convert("RGB").crop(box)
    return c.resize((c.width * k, c.height * k), Image.LANCZOS)


def side_by_side(ref, shot, box, k, path):
    """Vorlage | Modell | Vorlage mit dem Umriss des Modells (rot), alle mit Raster."""
    edge = figure(shot)
    edge = edge & ~ndimage.binary_erosion(edge, iterations=2)
    over = np.asarray(ref).copy()
    over[edge] = (255, 0, 0)
    tiles = [grid(ref.copy(), box, k), grid(shot.copy(), box, k), grid(Image.fromarray(over), box, k)]
    out = Image.new("RGB", (sum(t.width for t in tiles) + 20, tiles[0].height), "white")
    for i, t in enumerate(tiles):
        out.paste(t, (i * (t.width + 10), 0))
    out.save(path, quality=88)


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else src
    ref = sheet(BODY, 1)
    shot = Image.open(f"{src}/ganz.png").convert("RGB").resize(ref.size, Image.LANCZOS)
    a, b = figure(ref), figure(shot)
    print(f"Deckung der Umrisse: {(a & b).sum() / (a | b).sum():.3f} (1 = gleich)")
    print("Höhe   Vorlage links/rechts   Modell links/rechts   Abweichung in Bildpunkten (+ = Modell weiter außen)")
    for z in np.arange(2.6, 0.0, -0.1):
        v = int(round(float(px(0, z)[1])))
        ra, rb = np.flatnonzero(a[v]), np.flatnonzero(b[v])
        if len(ra) and len(rb):
            print(f"{z:4.1f}   {model(ra[0], v)[0]:+.2f} {model(ra[-1], v)[0]:+.2f}          {model(rb[0], v)[0]:+.2f} {model(rb[-1], v)[0]:+.2f}          {ra[0] - rb[0]:+4d} {rb[-1] - ra[-1]:+4d}")
    side_by_side(sheet(BODY, 2), Image.open(f"{src}/ganz.png").convert("RGB"), BODY, 2, f"{out}/ganz.jpg")
    side_by_side(sheet(HEAD, 4), Image.open(f"{src}/kopf.png").convert("RGB"), HEAD, 4, f"{out}/kopf.jpg")


if __name__ == "__main__":
    main()
