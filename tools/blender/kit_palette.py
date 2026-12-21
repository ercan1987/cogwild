"""Farbpalette und Farbverläufe für den Cogwild-Baukasten (sRGB, Rare-typisch warm & satt)."""
GRASS = (0.47, 0.8, 0.3)
GRASS_DARK = (0.36, 0.67, 0.24)
ROCK = (0.78, 0.64, 0.47)
ROCK_DARK = (0.64, 0.5, 0.38)
ROCK_RED = (0.74, 0.47, 0.36)
DIRT = (0.62, 0.43, 0.27)
WOOD = (0.66, 0.43, 0.24)
WOOD_DARK = (0.46, 0.29, 0.16)
LEAF = (0.3, 0.66, 0.28)
LEAF_LIGHT = (0.5, 0.82, 0.34)
PINE = (0.2, 0.52, 0.32)
STONE = (0.7, 0.7, 0.74)
STONE_DARK = (0.52, 0.52, 0.58)
CAVE = (0.12, 0.1, 0.14)
MUSH_RED = (0.92, 0.26, 0.2)
CREAM = (0.98, 0.93, 0.8)
METAL = (0.6, 0.62, 0.68)
GOLD = (1.0, 0.8, 0.25)
LAMP = (1.0, 0.92, 0.55)
ROPE = (0.85, 0.72, 0.45)
FLOWERS = [(0.98, 0.4, 0.5), (1.0, 0.85, 0.3), (0.65, 0.5, 0.95), (1.0, 1.0, 1.0)]


def top_grass(top_z: float, side=ROCK, top=GRASS):
    """Flächen oben = Gras, alles andere = Fels."""
    return lambda p: top if p.z > top_z - 0.02 else side


def strata(base_z: float = 0.0, band: float = 0.7, a=ROCK, b=ROCK_DARK):
    """Horizontale Gesteinsschichten."""
    return lambda p: a if int((p.z - base_z) / band) % 2 == 0 else b
