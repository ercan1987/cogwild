"""Pfade und Platzierungs-Helfer für Klapperklippen 2.0."""
import math
from kk2_base import S, H, inst, xf

G = "res://scenes/gameplay/"
C = G + "collectibles/"
K = "res://scenes/modular_kit/terrain/"
PR = "res://scenes/modular_kit/props/"
L = "res://scenes/landmarks/"
T = G + "traversal/"
PL = G + "platforms/"
LF = G + "life/"
PZ = G + "puzzles/"
EN = G + "enemies/"
GEAR, SCREW, KEY, OIL, HONEY = C + "gear.tscn", C + "screw.tscn", C + "clock_key.tscn", C + "oil_can.tscn", C + "honey_pot.tscn"
HIDDEN = "start_hidden = true\n"


def yaw_facing(ox: float, oz: float) -> float:
    """Drehung (Grad), mit der die lokale -Z-Seite eines Prefabs in Richtung (ox, oz) zeigt."""
    return math.degrees(math.atan2(-ox, -oz))


def edge_point(cx: float, cz: float, deg: float, y: float, start: float = 0.0, pad: float = 0.4):
    """Außenkante eines Felsens in Höhe y, vom Punkt (cx, cz) in Richtung deg gesucht (0° = +x, 90° = +z)."""
    a = math.radians(deg)
    ox, oz = math.cos(a), math.sin(a)
    r = start
    while r < 60.0:
        if not S.solid(cx + ox * r, y, cz + oz * r):
            break
        r += 0.1
    return cx + ox * (r + pad), cz + oz * (r + pad), ox, oz


def vines(name, parent, cx, cz, deg, y0, y1, width=3.0, start=0.0):
    """Ranken-Wand an der Felskante von y0 bis y1 (oben geht es über die Kante)."""
    x, z, ox, oz = edge_point(cx, cz, deg, y0 + (y1 - y0) * 0.5, start)
    x2, z2, _, _ = edge_point(cx, cz, deg, y1 - 0.8, start)
    if (x2 - cx) * ox + (z2 - cz) * oz > (x - cx) * ox + (z - cz) * oz:
        x, z = x2, z2
    inst(name, T + "vine_wall.tscn", parent, x, y0, z, yaw_facing(ox, oz), f"height = {y1 - y0:.2f}\nwidth = {width}\n")
    return x, z


def face_z(x: float, y: float, z_from: float, z_to: float) -> float:
    """z, an dem von Süden (z_from) nach Norden (z_to) gesucht zuerst Fels der Höhe y beginnt."""
    z = z_from
    while z > z_to and not S.solid(x, y, z):
        z -= 0.1
    return z
