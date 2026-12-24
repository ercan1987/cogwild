"""Schnelle Vorschau des Kopfes ohne Blender und Godot: zeichnet Form (odette_body), Bemalung (odette_paint) und Augen
aus der Kamera des Prüfbilds "gesicht" und stellt sie neben die Vorlage. Fehlen: Fell, Federn, Wimpern, Augenglas.
Aufruf: python3 tools/blender/odette/vorlage_vorschau.py [ordner] [weit]  ->  <ordner>/vorschau.png (Vorlage | Vorschau | halb/halb)"""
import math
import os
import sys

import bpy  # noqa: F401 – macht mathutils für odette_dress verfügbar
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../marlo")]
import odette_body as body
import odette_dress as dress
import odette_paint as paint
import vorlage_messen as vm
from sdf import cut, union

WIDE = "weit" in sys.argv                             # ganzer Kopf statt Augen und Schnabel
BOX, K, SUN = (20, 130, 700, 770) if WIDE else (117, 250, 683, 733), 1.0 if WIDE else 1.4, (0.527, 0.574, 0.627)      # Ausschnitt im 707er-Bild, Vergrößerung, Richtung zur Sonne (Godot)


def to_model(v, point):
    """Godot-Welt -> Modell: Drehteller und Kopfhaltung zurückdrehen."""
    c, s = math.cos(vm.ANGLE), math.sin(vm.ANGLE)
    q = np.stack([v[:, 0] * c - v[:, 2] * s, -(v[:, 0] * s + v[:, 2] * c), v[:, 1]], 1)
    rx = np.array([[math.cos(vm.ROLL), 0, math.sin(vm.ROLL)], [0, 1, 0], [-math.sin(vm.ROLL), 0, math.cos(vm.ROLL)]])
    rz = np.array([[math.cos(vm.YAW), -math.sin(vm.YAW), 0], [math.sin(vm.YAW), math.cos(vm.YAW), 0], [0, 0, 1]])
    rp = np.array([[1, 0, 0], [0, math.cos(vm.PITCH), -math.sin(vm.PITCH)], [0, math.sin(vm.PITCH), math.cos(vm.PITCH)]])
    t = rx @ rz @ rp
    return (q - vm.PIVOT) @ t + vm.PIVOT if point else q @ t


def scene(p):
    """Kopf mit Augenöffnungen und Augäpfeln; darunter Hals und Rumpf, die im Maßstab des Gesichts größer erscheinen."""
    g = body.Points(p)
    w = body.Settled(g)
    d = union(body.torso(w) / w.s, body.head(g), 0.040)
    ball = None
    for s in (-1, 1):
        d = cut(d, np.maximum(body.almond(g, s), np.maximum(g.Y - body.EYE[1], 0.02 - g.X * s)), 0.004)
        e = np.sqrt((g.X - s * body.EYE[0]) ** 2 + (g.Y - body.EYE[1]) ** 2 + (g.Z - body.EYE[2]) ** 2) - body.EYE_R
        ball = e if ball is None else np.minimum(ball, e)
    return d, ball


# Umriss der Vorlage im 707er-Bild, abgelesen in stark vergrößerten Ausschnitten: Außenkante des Gefieders auf ihrer rechten Seite,
# Gesichtskante auf ihrer linken (im Bild rechts), Grenze zwischen Gesichtsfeld und Gefieder
NEAR = [(167, 250), (152, 275), (140, 300), (128, 325), (115, 350), (108, 375), (100, 400), (92, 425), (82, 450), (72, 475), (63, 500), (59, 525), (58, 550), (60, 575), (63, 600), (70, 625), (78, 650), (95, 675), (122, 700), (155, 725), (190, 750), (212, 775), (228, 800)]
FAR = [(613, 285), (615, 300), (617, 320), (622, 340), (650, 430), (653, 470), (656, 500), (660, 540), (661, 570), (657, 600), (647, 625), (630, 650), (610, 670), (590, 690), (565, 712), (545, 735), (525, 760), (512, 790)]
CROWN = [(450, 187), (475, 193), (500, 202), (525, 210), (550, 221), (575, 236), (590, 248), (600, 258), (608, 270)]      # Oberkante der Kappe rechts vom Schopf: (x, y)
FIELD = [(198, 300), (185, 325), (172, 350), (160, 375), (150, 400), (138, 450), (128, 475), (120, 500), (135, 550), (150, 600), (178, 650), (220, 700), (270, 750), (310, 800)]
FUR = 2                                               # so viele Bildpunkte trägt das kurze Kopfgefieder im fertigen Bild zum Umriss bei (gemessen)


def outline():
    """Vergleicht den Umriss des nackten Kopfes mit der Vorlage: Abweichung in Bildpunkten (+ = Modell zu breit bzw. zu hoch)."""
    rows = sorted({y for _x, y in NEAR + FAR})
    xs = np.arange(0, 707, 1.5)
    u, v = np.meshgrid(xs, np.array(rows, float))
    p = cast(u.ravel(), v.ravel())
    hit = (np.minimum(*scene(p)) < 0.004).reshape(len(rows), len(xs))
    edge = {y: (xs[np.argmax(hit[i])], xs[len(xs) - 1 - np.argmax(hit[i][::-1])]) for i, y in enumerate(rows)}
    print("Zeile  nah: Vorlage Modell+Fell Abw. | fern: Vorlage Modell Abw.")
    for y in rows:
        n, f = dict((b, a) for a, b in NEAR).get(y), dict((b, a) for a, b in FAR).get(y)
        left, right = edge[y][0] - FUR, edge[y][1] + (FUR if y < 290 else 0)
        print(f"{y:5d}  " + (f"{n:7d} {left:9.0f} {n - left:+5.0f}" if n else " " * 23) + " | " + (f"{f:7d} {right:6.0f} {right - f:+5.0f}" if f else ""))
    ys = np.arange(120, 330, 1.5)
    u, v = np.meshgrid(np.array([x for x, _y in CROWN], float), ys, indexing="ij")
    hit = (np.minimum(*scene(cast(u.ravel(), v.ravel()))) < 0.004).reshape(u.shape)
    print("Spalte  Oberkante: Vorlage Modell+Fell Abw.")
    for i, (x, y) in enumerate(CROWN):
        top = ys[np.argmax(hit[i])] - FUR
        print(f"{x:5d}  {y:17d} {top:9.0f} {y - top:+5.0f}")


def cast(u, v):
    """Sehstrahlen durch Bildpunkte (u, v) des 707er-Vergleichsbilds: Treffpunkt auf dem Kopf in Modellkoordinaten."""
    f = vm.VIEW / 2 / math.tan(math.radians(vm.FOV / 2))
    px, py = (u + 130) * vm.VIEW / 1000, v * vm.VIEW / 1000
    d = np.stack([(px - vm.VIEW / 2) / f, -(py - vm.VIEW / 2) / f, -np.ones(len(px))], 1)
    d = to_model(d / np.linalg.norm(d, axis=1)[:, None], False)
    o = to_model(np.array([[0.0, vm.LOOK, vm.DIST]]), True)
    t = np.full(len(d), vm.DIST - 0.42)
    for _ in range(90):
        a, b = scene(o + d * t[:, None])
        t += np.clip(0.55 * np.minimum(a, b), -0.01, 0.03)
    return o + d * t[:, None]


def pick(points):
    """Modellkoordinaten zu Bildpunkten des vergrößerten Ausschnitts (so, wie man sie in vorschau.png abliest)."""
    q = np.asarray(points, float)
    return cast(BOX[0] + q[:, 0] / K, BOX[1] + q[:, 1] / K)


def render():
    x0, y0, x1, y1 = BOX
    nx, ny = int((x1 - x0) * K), int((y1 - y0) * K)
    u, v = np.meshgrid(x0 + (np.arange(nx) + 0.5) / K, y0 + (np.arange(ny) + 0.5) / K)
    p = cast(u.ravel(), v.ravel())
    a, b = scene(p)
    hit, eye = np.minimum(a, b) < 0.004, b < a
    e = 0.0015
    n = np.stack([np.minimum(*scene(p + np.eye(3)[i] * e)) - np.minimum(*scene(p - np.eye(3)[i] * e)) for i in range(3)], 1)
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    col = paint.body_maps(p, n, np.array([[9.0, 9.0, 9.0]]))[0] ** (1 / 2.2)
    tex = dress.eye_image(256)
    for s in (-1, 1):
        c = np.array((s * body.EYE[0], body.EYE[1], body.EYE[2]))
        g = np.array((s * dress.TOE + dress.LOOK, -1.0, 0.0))
        g /= np.linalg.norm(g)
        ax = np.array((1.0, 0, 0)) - g * g[0]
        ax /= np.linalg.norm(ax)
        az = np.cross(g, ax)
        r = (p - c) / body.EYE_R
        ij = np.clip(((np.stack([r @ ax, r @ az], 1) * 0.5 + 0.5) * 256).astype(int), 0, 255)
        mine = eye & ((p[:, 0] * s) > 0)
        col[mine] = tex[ij[mine, 1], ij[mine, 0]]
    sun = to_model(np.array([SUN]), False)[0]
    ao = np.clip(np.minimum(*scene(p + n * 0.012)) / 0.012, 0.25, 1)
    col = col * (0.62 + 0.50 * np.clip(n @ sun, 0, 1))[:, None] * (0.55 + 0.45 * ao)[:, None]
    col = np.where(hit[:, None], np.clip(col, 0, 1), np.array((0.984, 0.933, 0.847)))
    return Image.fromarray((col.reshape(ny, nx, 3) * 255).astype(np.uint8))


def main():
    if "umriss" in sys.argv:
        return outline()
    out = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "weit" else "/tmp/od"
    ref = Image.open(os.path.join(HERE, "../../../docs/konzept/odette/gesicht_vorn_gross.png")).convert("RGB").resize((707, 1000), Image.LANCZOS).crop(BOX)
    b = render()
    a = ref.resize(b.size, Image.LANCZOS)
    w, h = a.size
    s = Image.new("RGB", (w * 3 + 20, h), "white")
    for i, im in enumerate((a, b, Image.blend(a, b, 0.5))):
        g = ImageDraw.Draw(im)
        for x in range(0, w, 70):
            g.line([(x, 0), (x, h)], fill=(0, 160, 255) if (x // 70) % 2 else (255, 60, 60), width=1)
        for y in range(0, h, 70):
            g.line([(0, y), (w, y)], fill=(0, 160, 255) if (y // 70) % 2 else (255, 60, 60), width=1)
        s.paste(im, (i * (w + 10), 0))
    s.save(os.path.join(out, "vorschau_weit.png" if WIDE else "vorschau.png"))


if __name__ == "__main__":
    main()
