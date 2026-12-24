"""Schnelle Vorschau von Marlos Umriss gegen die Vorlage, ohne Blender und Godot (ca. 15 s): Fellkörper, Hände, Füße, Ohren, Nase und
Hut werden gerade von vorn auf die Bildebene geworfen und über die Vorderansicht gelegt.
Aufruf: python3 tools/blender/marlo/vorschau_marlo.py [ordner]   ->   vorschau.jpg (Vorlage mit Umriss des Modells | Modell mit Umriss der Vorlage)"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import body
import cloth
import limbs
import pose
import vorlage_marlo as vm
from sdf import Grid

W, H = vm.BODY[2], vm.BODY[3]
COLORS = {"Fell": (176, 100, 52), "Hut": (118, 104, 66), "Hand": (88, 48, 30), "Nase": (70, 40, 30)}


def shadow(d, g, fur=0.020):
    """Schattenriss einer Skulptur von vorn als Maske im Bild der Vorlage."""
    hit = (d.min(axis=1) < fur).T[::-1]                # Zeilen von oben nach unten
    im = Image.fromarray(hit).resize((int(round(hit.shape[1] * g.h * vm.S)), int(round(hit.shape[0] * g.h * vm.S))), Image.NEAREST)
    out = Image.new("1", (W, H))
    out.paste(im, (int(round(vm.U0 + float(g.lo[0]) * vm.S)), int(round(vm.VG - (float(g.lo[2]) + hit.shape[0] * g.h) * vm.S))))
    return np.asarray(out)


def splat(v, f):
    """Schattenriss eines Netzes (Punkte, Flächen) von vorn."""
    im = Image.new("1", (W, H))
    d = ImageDraw.Draw(im)
    u, w = vm.px(v[:, 0], v[:, 2])
    for q in f:
        d.polygon([(float(u[i]), float(w[i])) for i in q], fill=1)
    return np.asarray(im)


def parts():
    g = Grid((-1.0, -0.75, -0.04), (1.0, 1.0, 2.45), 0.014)
    yield "Fell", shadow(body.field(g), g)
    ang = [i / 56 * math.tau for i in range(56)]
    rows = [[cloth.brim(a, 1 - i / cloth.BRIM) for a in ang] for i in range(cloth.BRIM)] + [[cloth.place(a, r, h) for a in ang] for r, h in cloth.CROWN]
    v = pose.turn(np.array([p for row in rows for p in row]))
    yield "Hut", splat(v, [(i * 56 + j, i * 56 + (j + 1) % 56, (i + 1) * 56 + (j + 1) % 56, (i + 1) * 56 + j) for i in range(len(rows) - 1) for j in range(56)])
    for s in (-1, 1):
        yield "Hand", splat(*limbs.paw(s, 0.008))
        v, f = limbs.foot(0.008)
        yield "Hand", splat(v * np.array((s, 1, 1)), f)
        v, f = body.ear(0.006)
        yield "Fell", splat(pose.turn(v * np.array((s, 1, 1))), f)
    v, f = body.nose(0.006)
    yield "Nase", splat(pose.turn(v), f)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ot"
    ref = vm.sheet(vm.BODY, 1)
    pic, mask = np.full((H, W, 3), 251, np.uint8), np.zeros((H, W), bool)
    for name, m in parts():
        pic[m] = COLORS[name]
        mask |= m
    a = vm.figure(ref)
    print(f"Deckung der Umrisse: {(a & mask).sum() / (a | mask).sum():.3f}")
    edge = lambda m: m & ~ndimage.binary_erosion(m, iterations=1)
    over = np.asarray(ref).copy()
    over[edge(mask)] = (255, 0, 0)
    pic[edge(a)] = (255, 220, 0)
    tiles = [vm.grid(Image.fromarray(x).resize((W * 2, H * 2), Image.NEAREST), vm.BODY, 2) for x in (over, pic)]
    sheet = Image.new("RGB", (W * 4 + 10, H * 2), "white")
    sheet.paste(tiles[0], (0, 0))
    sheet.paste(tiles[1], (W * 2 + 10, 0))
    sheet.save(f"{out}/vorschau.jpg", quality=88)


if __name__ == "__main__":
    main()
