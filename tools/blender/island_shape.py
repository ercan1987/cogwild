"""Höhenfunktion der Insel Klapperklippen (Godot-Koordinaten: x = Osten, z = Süden, Meeresspiegel y = 0).
Wird vom Terrain-Bau und vom Level-Generator gemeinsam benutzt, damit Objekte genau auf dem Boden stehen."""
import math

LAKE = (-56.0, -6.0, 19.0)          # Tiefer See: Mitte x, z, Radius
LAKE_SURFACE = 0.8
HILL = (-4.0, -6.0, 26.0, 16.0)     # Mittelhügel (Gezeitenhöhle): Mitte x, z, Radien x/z
CAVE_Z, CAVE_HALF, CAVE_X0, CAVE_X1 = -6.0, 3.5, -40.0, 22.0
WINDMILL = (48.0, -46.0, 24.0)
LIGHTHOUSE = (70.0, -20.0, 7.0)
ARENA = (50.0, 26.0, 13.0)


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def coast_radius(x: float, z: float) -> float:
    a = math.atan2(z, x)
    return 80.0 + 5.0 * math.sin(3.0 * a) + 3.0 * math.sin(7.0 * a + 1.0)


def land_factor(x: float, z: float) -> float:
    return smoothstep(coast_radius(x, z) + 8.0, coast_radius(x, z) - 4.0, math.hypot(x * 0.95, z))


def height(x: float, z: float) -> float:
    r = math.hypot(x * 0.95, z)
    coast = coast_radius(x, z)
    land = land_factor(x, z)
    beach = smoothstep(coast - 16.0, coast - 4.0, r)
    # Erhebungen (nur an Land): Steilklippe im Norden (steile Wand bis 24 m, Simse aus dem Baukasten),
    # Windmühlenhügel (Kuppe bis 6 m, Terrassen aus dem Baukasten), Mittelhügel bis 13 m.
    cliff = 22.0 * smoothstep(-40.0, -53.0, z) * smoothstep(40.0, 26.0, abs(x))
    mill = 4.0 * smoothstep(WINDMILL[2], 6.0, math.hypot(x - WINDMILL[0], z - WINDMILL[1]))
    e = ((x - HILL[0]) / HILL[2]) ** 2 + ((z - HILL[1]) / HILL[3]) ** 2
    hill = 11.0 * smoothstep(1.0, 0.35, e)
    h = -7.0 + 9.0 * land - 1.4 * beach * land + max(cliff, mill, hill) * land
    if abs(z - CAVE_Z) < CAVE_HALF and CAVE_X0 < x < CAVE_X1:
        h = min(h, 0.2)
    # Felsnase für den Leuchtturm
    if math.hypot(x - LIGHTHOUSE[0], z - LIGHTHOUSE[1]) < LIGHTHOUSE[2]:
        h = max(h, 4.5)
    # Sandburg-Arena: flacher Sandkreis
    if math.hypot(x - ARENA[0], z - ARENA[1]) < ARENA[2]:
        h = 1.0
    # Tiefer See: Schüssel bis -8 m
    d = math.hypot(x - LAKE[0], z - LAKE[1])
    if d < LAKE[2] + 3.0:
        bowl = 2.0 - 10.0 * smoothstep(LAKE[2] + 3.0, LAKE[2] * 0.45, d)
        h = min(h, bowl)
    return h


def region(x: float, z: float) -> str:
    if math.hypot(x - ARENA[0], z - ARENA[1]) < ARENA[2]:
        return "arena"
    if math.hypot(x - LAKE[0], z - LAKE[1]) < LAKE[2] + 2.0:
        return "lake"
    if abs(z - CAVE_Z) < CAVE_HALF and CAVE_X0 < x < CAVE_X1:
        return "cave"
    return "land"
