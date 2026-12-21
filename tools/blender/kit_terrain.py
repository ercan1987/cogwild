"""Terrain-Bausteine (Raster 1 m / 2 m / 4 m). Jede Funktion füllt das Sicht-Mesh v und die Kollision c.
Ursprung jeweils unten mittig (Boden = z 0), Vorderseite zeigt nach +Y (in Godot -Z)."""
from kit_palette import *  # noqa: F401,F403


def _layered_block(v, c, w, d, h, x=0.0, y=0.0, grass=True):
    """Felsblock aus versetzten Gesteinsschichten mit Graskappe – der typische Klippen-Look."""
    layers = max(1, round(h / 1.3))
    lh = h / layers
    for i in range(layers):
        inset = 0.06 * ((i * 7) % 3)
        col = ROCK if i % 2 == 0 else ROCK_DARK
        v.box((x, y, lh * (i + 0.5)), (w - inset, d - inset, lh), col, bevel=0.06, jitter=0.03)
    if grass:
        v.box((x, y, h + 0.08), (w + 0.16, d + 0.16, 0.22), top_grass(h + 0.19, GRASS_DARK, GRASS), bevel=0.05)
    c.box((x, y, h * 0.5 + 0.095), (w, d, h + 0.19), None)


def cliff_straight(v, c):
    _layered_block(v, c, 4.0, 2.0, 4.0)


def cliff_round(v, c):
    for i, (r, z0, z1) in enumerate(((2.0, 0, 1.4), (1.9, 1.4, 2.7), (1.95, 2.7, 4.0))):
        v.cone((0, 0, (z0 + z1) / 2), r, r - 0.05, z1 - z0, ROCK if i % 2 == 0 else ROCK_DARK, seg=10, jitter=0.03)
    v.cone((0, 0, 4.08), 2.1, 2.1, 0.22, top_grass(4.19, GRASS_DARK), seg=10)
    c.cone((0, 0, 2.095), 2.0, 2.0, 4.19, None, seg=10)


def terrace_block(v, c):
    _layered_block(v, c, 4.0, 4.0, 1.0)


def terrace_block_tall(v, c):
    _layered_block(v, c, 4.0, 4.0, 2.0)


def terrace_round(v, c):
    v.cone((0, 0, 0.5), 2.0, 1.95, 1.0, ROCK, seg=12, jitter=0.03)
    v.cone((0, 0, 1.08), 2.1, 2.1, 0.22, top_grass(1.19, GRASS_DARK), seg=12)
    c.cone((0, 0, 0.595), 2.0, 2.0, 1.19, None, seg=12)


def ramp_grass(v, c):
    """4 m breit, 4 m lang, steigt auf 2 m (ca. 27°) – bequem begehbar."""
    v.box((0, 0, 1.0), (4.0, 4.47, 0.3), top_grass(-99, GRASS, GRASS), rot=(26.57, 0, 0))
    v.box((2.0, 0, 0.6), (0.3, 4.0, 1.2), ROCK, rot=(0, 0, 0), bevel=0.05)
    v.box((-2.0, 0, 0.6), (0.3, 4.0, 1.2), ROCK, bevel=0.05)
    c.box((0, 0, 1.0), (4.0, 4.47, 0.3), None, rot=(26.57, 0, 0))


def stairs_stone(v, c):
    """2 m breit, 4 Stufen à 0.5 m hoch und 0.75 m tief."""
    for i in range(4):
        h = 0.5 * (i + 1)
        y = 1.5 - 0.75 * i - 0.375
        v.box((0, y, h / 2), (2.0, 0.75, h), STONE if i % 2 == 0 else STONE_DARK, bevel=0.04, jitter=0.02)
        c.box((0, y, h / 2), (2.0, 0.75, h), None)


def rock_arch(v, c):
    for s in (-1, 1):
        v.cone((1.6 * s, 0, 1.5), 0.75, 0.6, 3.0, strata(0, 0.75), seg=8, jitter=0.05)
        c.cone((1.6 * s, 0, 1.5), 0.7, 0.6, 3.0, None, seg=8)
    v.box((0, 0, 3.35), (4.6, 1.3, 0.9), ROCK_RED, bevel=0.15, jitter=0.06)
    v.box((0, 0, 3.86), (4.6, 1.4, 0.16), GRASS, bevel=0.04)
    c.box((0, 0, 3.4), (4.6, 1.3, 1.0), None)


def cave_entrance(v, c):
    """Felswand 6 × 2 × 5 m mit 2.4 × 3 m Höhlenöffnung (dunkle Rückwand)."""
    for s in (-1, 1):
        v.box((2.1 * s, 0, 2.5), (1.8, 2.0, 5.0), strata(0, 1.25), bevel=0.08, jitter=0.04)
        c.box((2.1 * s, 0, 2.5), (1.8, 2.0, 5.0), None)
    v.box((0, 0, 4.0), (2.6, 2.0, 2.0), ROCK_DARK, bevel=0.08, jitter=0.04)
    v.box((0, -0.8, 1.5), (2.5, 0.2, 3.0), CAVE)
    v.box((0, 0, 5.08), (6.2, 2.2, 0.2), GRASS, bevel=0.04)
    c.box((0, 0, 4.05), (2.6, 2.0, 2.1), None)
    c.box((0, -0.8, 1.5), (2.5, 0.2, 3.0), None)


def platform_round(v, c):
    """Schwebende Plattform, Durchmesser 3 m, Oberkante 0."""
    v.cone((0, 0, -0.15), 1.5, 1.5, 0.3, top_grass(0, ROCK), seg=10)
    v.cone((0, 0, -0.75), 1.4, 0.3, 0.9, ROCK_DARK, seg=8, jitter=0.05)
    c.cone((0, 0, -0.15), 1.5, 1.5, 0.3, None, seg=10)


def platform_square(v, c):
    v.box((0, 0, -0.2), (3.0, 3.0, 0.4), top_grass(0, WOOD), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            v.box((1.3 * sx, 1.3 * sy, -0.2), (0.3, 0.3, 0.5), WOOD_DARK)
    c.box((0, 0, -0.2), (3.0, 3.0, 0.4), None)


def bridge_plank(v, c):
    """Hängebrücke 6 m lang (entlang Y), 2 m breit; Oberkante 0."""
    for i in range(10):
        y = -2.7 + 0.6 * i
        v.box((0, y, -0.06), (1.8, 0.5, 0.12), WOOD if i % 2 == 0 else WOOD_DARK, rot=(0, 0, (i % 3 - 1) * 2.0))
    for s in (-1, 1):
        for y in (-3.0, 3.0):
            v.cone((1.0 * s, y, 0.4), 0.09, 0.08, 1.0, WOOD_DARK, seg=6)
        v.box((1.0 * s, 0, 0.8), (0.05, 6.0, 0.05), ROPE)
    c.box((0, 0, -0.06), (1.8, 6.0, 0.12), None)


def stepping_stone(v, c):
    v.cone((0, 0, 0.15), 0.62, 0.55, 0.3, top_grass(0.3, STONE_DARK, STONE), seg=8, jitter=0.03)
    c.cone((0, 0, 0.15), 0.6, 0.6, 0.3, None, seg=8)


def pillar_rock(v, c):
    v.cone((0, 0, 3.0), 0.8, 0.7, 6.0, strata(0, 1.0), seg=8, jitter=0.04)
    v.cone((0, 0, 6.06), 0.85, 0.85, 0.16, GRASS, seg=8)
    c.cone((0, 0, 3.07), 0.75, 0.75, 6.14, None, seg=8)


PIECES = {
    "cliff_straight": cliff_straight, "cliff_round": cliff_round, "terrace_block": terrace_block,
    "terrace_block_tall": terrace_block_tall, "terrace_round": terrace_round, "ramp_grass": ramp_grass,
    "stairs_stone": stairs_stone, "rock_arch": rock_arch, "cave_entrance": cave_entrance,
    "platform_round": platform_round, "platform_square": platform_square, "bridge_plank": bridge_plank,
    "stepping_stone": stepping_stone, "pillar_rock": pillar_rock,
}
