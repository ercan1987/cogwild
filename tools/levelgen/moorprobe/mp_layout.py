"""Gemeinsame Anordnung der Moorprobe (M0) in Godot-Koordinaten (x Ost, y hoch, z Süd).
Wird von den Blender-Skripten (Gelände, Bauten) und vom Level-Generator gelesen – eine Quelle für alle Maße."""

# ---------------------------------------------------------------- Wasser & Gelände
MOOR_LEVELS = [-2.5, 0.0, 1.8, 0.0]      # Morgen = Ebbe, Mittag, Abend = Flut, Nacht
MOOR_FLOOR = -4.0
DECK_Y = 3.0                              # Stege und Plattformen (über der Flut)
VILLAGE_ISLAND = (0.0, 34.0, 30.0, 14.0, 0.6)  # Mitte x, z, Radien, Oberkante
MUD_BANKS = [(-14.0, 0.0, 7.0, 4.0, -1.8), (14.0, -26.0, 8.0, 5.0, -1.8), (20.0, 8.0, 5.0, 4.0, -1.6)]
CLIFF_WEST_X = -44.0
CLIFF_NORTH_Z = -52.0
CLIFF_EAST_X = 48.0
CLIFF_SOUTH_Z = 52.0
BOUNDS = ((-62.0, -10.0, -100.0), (62.0, 42.0, 62.0))   # Volumen der Moor-Zelle

# ---------------------------------------------------------------- Versunkene Becken (Schleusen-Rätsel)
BASIN_X = (-44.0, -35.0)                  # innen; Westseite ist die Klippe
BASIN_Z = {"A": (-28.6, -19.6), "B": (-19.0, -10.0), "C": (-9.4, -0.4)}
BASIN_FLOOR = -6.5
BASIN_RIM = 3.0
BASIN_FULL_Y = -0.3
WALL_T = 0.6
WERKSTATT = ((-54.0, BASIN_FLOOR, -9.0), (-46.0, -2.5, -1.0))
PASSAGE = ((-46.2, BASIN_FLOOR, -6.5), (-43.8, -3.3, -3.5))   # Tor C -> Werkstatt
GATE_X = -44.4
RAMP = ((-53.0, -1.0), (-50.0, 28.0))     # Gang von der Werkstatt nach Süden (steigt auf DECK_Y)
EXIT = ((-50.0, 26.5), (-43.6, 30.0))     # Ausgang nach Osten zur Klippenwand
EXIT_DOOR_X = -44.6

# ---------------------------------------------------------------- Kletterweg, Felsbogen, Felsnadel
LEDGES = [(-42.5, 4.6 + i * 1.75, 37.0 - i * 3.4) for i in range(8)]   # Simse an der Westklippe
ARCH = (-44.0, -14.0, 8.0, 18.0)          # x von, x bis, z Mitte, Oberkante
PILLAR = (-14.0, 8.0, 4.2, 18.0)          # Felsnadel "Krähennest": x, z, Radius, Oberkante
UHRMACHER = (-8.0, 19.0)                  # Haus mit Uhr auf dem Dach
UHRMACHER_ROOF = 9.0

# ---------------------------------------------------------------- Kuckucksstumpf
STUMP = (32.0, -18.0)
STUMP_R_OUT, STUMP_R_BASE, STUMP_R_IN = 7.0, 8.5, 5.6
STUMP_FLOOR, STUMP_TOP = 2.5, 35.0
ROOT_MOUND_R = 14.0
F2_Y, F3_Y, F4_Y = 12.5, 20.0, 27.5
F2_ARC, F3_ARC, F4_ARC = (20.0, 160.0), (230.0, 310.0), (30.0, 150.0)
STUMP_WATER = [1.0, 1.0, 12.1, 1.0]
FUNGUS = [(5.0, 14.0), (-12.0, 15.5), (-29.0, 17.0), (-46.0, 18.5)]   # Winkel, Höhe (Nacht-Pilze)
ARMS_Y = [21.85, 23.7, 25.55]   # Oberkanten 22.0 / 23.85 / 25.7: Kopf passt unter den nächsten Arm
F3_R0 = 3.9                     # Etagen 3 und 4 liegen außerhalb des Schwenkbereichs der Arme
F4_R0 = 3.9
ARM_LEN = 3.6
NICHE = ((36.8, STUMP_FLOOR, -19.5), (39.6, 5.2, -16.5))
DUCT = ((39.4, STUMP_FLOOR, -18.6), (43.0, 3.7, -17.4))
GRILLE_X = 37.2

# ---------------------------------------------------------------- Tunnel und Berg (nachgeladene Zelle)
TUNNEL = ((-2.6, DECK_Y, -100.0), (2.6, 7.6, -50.0))
TUNNEL_NICHE = ((2.0, DECK_Y, -76.4), (6.4, DECK_Y + 2.3, -74.6))   # Geheimnische hinter sprengbarem Fels
MOUNTAIN = (0.0, -145.0)
MOUNTAIN_BOUNDS = ((-46.0, -6.0, -192.0), (46.0, 56.0, -100.0))
CAVE_R, CAVE_TOP_CYL, DOME_RY = 28.0, 30.0, 18.0
OUTER_R, OUTER_RY, OUTER_CY = 42.0, 62.0, -10.0
SKYLIGHT_R = 5.0
SPIRAL_PITCH = 10.0
SPIRAL_Y0, SPIRAL_Y1 = DECK_Y + 1.5, 40.0


def cave_radius(y: float) -> float:
    """Innenradius der Berghöhle in Höhe y (Zylinder, darüber Kuppel)."""
    if y <= CAVE_TOP_CYL:
        return CAVE_R
    k = (y - CAVE_TOP_CYL) / DOME_RY
    return CAVE_R * max(0.0, 1.0 - k * k) ** 0.5


def ground(X, Z):
    """Moorboden-Höhe (Zahl oder numpy-Feld): Grund, Dorfinsel, Schlammbänke, Rampe zum Tunnel."""
    import numpy as np
    X, Z = np.asarray(X, float), np.asarray(Z, float)
    h = np.full(np.broadcast(X, Z).shape, MOOR_FLOOR)
    cx, cz, rx, rz, top = VILLAGE_ISLAND
    k = np.sqrt(((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2)
    h = np.maximum(h, MOOR_FLOOR + (top - MOOR_FLOOR) * np.clip((1.25 - k) / 0.35, 0, 1))
    for (bx, bz, brx, brz, btop) in MUD_BANKS:
        k = np.sqrt(((X - bx) / brx) ** 2 + ((Z - bz) / brz) ** 2)
        h = np.maximum(h, MOOR_FLOOR + (btop - MOOR_FLOOR) * np.clip((1.3 - k) / 0.4, 0, 1))
    # Ebbe-Bucht östlich vom Dorfplatz: tiefer, damit der Schlammpfad nur bei Ebbe trocken liegt
    k = np.sqrt(((X - 21.0) / 8.5) ** 2 + ((Z - 43.5) / 7.0) ** 2)
    h = np.minimum(h, -3.0 + 3.6 * np.clip((k - 0.75) / 0.35, 0, 1))
    portal = np.clip((8.0 - np.abs(X)) / 3.0, 0, 1) * np.clip((Z + 44.0) / -4.0, 0, 1)
    h = np.maximum(h, MOOR_FLOOR + (DECK_Y - 0.1 - MOOR_FLOOR) * portal)
    return h + 0.25 * np.sin(X * 0.21 + np.cos(Z * 0.17) * 2.0) * np.sin(Z * 0.19)


# Nordsteg: gegliedert statt 80 m geradeaus (x0, x1, z0, z1, entlang x?)
NORTH_DECKS = [(-1.2, 1.2, 9.0, 29.0, False), (-1.2, 1.2, -4.0, 9.0, False),          # Lücke z -6.5..-4 (Sprung)
               (-5.0, 5.0, -15.0, -6.5, True), (5.0, 13.0, -12.2, -9.8, True), (13.0, 18.0, -20.0, -9.0, True),
               (14.3, 16.7, -36.0, -20.0, False), (12.0, 18.0, -50.0, -44.6, True), (-1.2, 12.0, -48.2, -45.8, True),
               (-1.2, 1.2, -52.0, -45.8, False)]
CRUMBLE_PLANKS = [(15.5, -38.3), (15.5, -42.5)]   # Bröckelplanken zwischen Steg und Plattform
FISHER_ISLAND = (0.0, -11.0)

# Einstieg am Dorfplatz: Schlammpfad (nur bei Ebbe trocken) zum Ausguck, oben das Einstiegs-Zahnrad
MUD_TOP = -1.4
MUD_PATH = [(14.6, 43.0), (17.6, 45.6), (20.2, 43.0), (21.0, 40.0)]   # Mittellinie, 2,4 m breit
AUSGUCK = [(23.5, 40.0, 4.4), (26.2, 42.6, 6.5), (24.0, 45.2, 8.6), (21.2, 43.6, 10.7)]   # x, z, Oberkante
DORF_TARGET = (15.0, 49.0)            # Übungs-Zielscheibe auf einem Pfahl im Wasser
