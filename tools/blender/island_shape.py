"""Form der Insel Klapperklippen 2.0 (Godot-Koordinaten: x = Osten, z = Süden, Meeresspiegel y = 0).

Zwei Schichten: ein flaches Grundgelände (Höhenfunktion base) und darauf Felsmassive in Etagen
(Mesas mit Gesteinsschichten, Simsen, Höhlen-Durchbrüchen) plus Rampen. Terrain-Bau und Level-Generator
benutzen dieselben Daten, damit Objekte genau auf dem Boden stehen.
Etagen: Strand/Höhle 0 · Land 2 · Mühlenterrassen 5/10/15/20 · Klippenbank 7/17/26 · Felsturm 9/23/37."""
import math

LAKE = (-42.0, -24.0, 14.0)            # Tiefer See: Mitte x, z, Radius
LAKE_SURFACE = 0.8
HARBOR = (47.0, 96.0, -5.0, 15.0)      # Hafenbecken x0, x1, z0, z1 (Boden -4, offen zum Meer)
WINDMILL = (49.0, -50.0, 20.0)         # Mühle auf der obersten Terrasse: x, z, Höhe
LIGHTHOUSE = (64.0, -27.0, 8.0)        # Leuchtturm-Fels: x, z, Höhe
ARENA = (44.0, 38.0, 13.0)             # Sandburg-Arena: Mitte x, z, Radius
TOWER = (2.0, -14.0)                   # Klapperfels (Hub-Wahrzeichen)
CAVE = (-17.0, 21.0, -16.6, -11.4)     # Gezeitenhöhle: Rechteck x0, x1, z0, z1 (Boden 0.2, Decke 4.6)
CAVE_FLOOR, CAVE_ROOF = 0.2, 4.6
FLOAT = (-33.0, 30.0, 33.0)            # Schwebende Insel: x, y, z
TREE = (-50.0, 16.0)                   # Riesenbaum auf Brunos Wiese
WATERFALL = -31.0                      # x der Wasserfall-Kaskade (Kante 26 -> Absatz 17 -> Bank 7 -> See)


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


# ----------------------------------------------------------------------------- Grundgelände
def coast_radius(x: float, z: float) -> float:
    a = math.atan2(z, x)
    return 70.0 + 4.0 * math.sin(3.0 * a) + 3.0 * math.sin(7.0 * a + 1.0)


def land_factor(x: float, z: float) -> float:
    return smoothstep(coast_radius(x, z) + 8.0, coast_radius(x, z) - 4.0, math.hypot(x * 0.95, z))


def harbor_edge(x: float, z: float) -> float:
    """Abstand in Metern ins Hafenbecken hinein (> 0 = Wasser). Becken abgerundet, nach Osten offen."""
    cx, cz = (HARBOR[0] + 22.0), (HARBOR[2] + HARBOR[3]) / 2
    rx, rz = 22.0, (HARBOR[3] - HARBOR[2]) / 2
    dx = min(0.0, x - cx) / rx
    dz = (z - cz) / rz
    q = (abs(dx) ** 4 + abs(dz) ** 4) ** 0.25
    return (1.0 - q) * min(rx, rz)


def in_cave(x: float, z: float, pad: float = 0.0) -> bool:
    return CAVE[0] - pad < x < CAVE[1] + pad and CAVE[2] < z < CAVE[3]


def base(x: float, z: float) -> float:
    r = math.hypot(x * 0.95, z)
    coast = coast_radius(x, z)
    land = land_factor(x, z)
    beach = smoothstep(coast - 15.0, coast - 4.0, r)
    roll = 0.7 * math.sin(x * 0.09 + 1.0) * math.cos(z * 0.08)
    dunes = 0.9 * beach * max(0.0, math.sin(x * 0.35) * math.sin(z * 0.3)) * smoothstep(20.0, 40.0, z)
    meadow = 2.4 * smoothstep(1.0, 0.15, ((x + 46.0) / 22.0) ** 2 + ((z - 20.0) / 18.0) ** 2)
    h = -7.0 + 9.0 * land - 1.5 * beach * land + (roll + meadow) * land * (1.0 - beach) + dunes * land
    # Hafenbecken: steile Kaimauer, Boden -4, nach Osten offen (abgerundetes Becken)
    e = harbor_edge(x, z)
    if e > -3.0:
        h = min(h, 2.0 - 6.0 * smoothstep(-2.5, 0.5, e))
    # Graben der Gezeitenhöhle (läuft an beiden Enden flach aus)
    if CAVE[2] - 0.5 < z < CAVE[3] + 0.5 and CAVE[0] - 7.0 < x < CAVE[1] + 7.0:
        out = max(CAVE[0] - x, x - CAVE[1], 0.0)
        h = min(h, CAVE_FLOOR + 1.9 * smoothstep(0.0, 7.0, out))
    # Sandburg-Arena: flacher Sandkreis
    if math.hypot(x - ARENA[0], z - ARENA[1]) < ARENA[2]:
        h = 1.0
    # Tiefer See: Schüssel bis -8 m
    d = math.hypot(x - LAKE[0], z - LAKE[1])
    if d < LAKE[2] + 3.0:
        h = min(h, 2.0 - 10.0 * smoothstep(LAKE[2] + 3.0, LAKE[2] * 0.45, d))
    return h


# ----------------------------------------------------------------------------- Polygone
def blob(cx, cz, rx, rz, seed, n=18):
    pts = []
    for i in range(n):
        a = i * math.tau / n
        k = _blob_k(a, seed)
        pts.append((cx + rx * k * math.cos(a), cz + rz * k * math.sin(a), False))
    return pts


def _clip(poly, nx, nz, d):
    """Behält den Teil mit nx*x + nz*z <= d. Punkte auf der Schnittlinie werden als fest markiert."""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        da, db = nx * a[0] + nz * a[1] - d, nx * b[0] + nz * b[1] - d
        if da <= 0:
            out.append(a)
        if (da < 0) != (db < 0) and abs(da - db) > 1e-9:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, True))
    return out


def _area(poly):
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))))


def inside(poly, x, z):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, zi, xj, zj = poly[i][0], poly[i][1], poly[j][0], poly[j][1]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / (zj - zi) + xi:
            c = not c
        j = i
    return c


# ----------------------------------------------------------------------------- Felsmassive
# (Name, Mitte x, z, Radius x, z, Fuß y, Oberkante y, Oberfläche, Überhang, Seed, Punkte)
MESAS = [
    # Klapperfels: Sockel (Gezeitenhöhle quer hindurch), Mittelteil, Spitze
    ("FelsSockel", 2, -14, 15, 12, -1, 9, "grass", 0.0, 1, 22),
    ("FelsMitte", 3, -16, 9, 7.5, 8, 23, "grass", 0.0, 2, 18),
    ("FelsSpitze", 2, -17, 5, 4.5, 22, 37, "grass", 0.0, 3, 14),
    # Steilklippe im Norden: Bank 7, Absatz 17, Kante 26
    ("KlippeBank", -10, -52, 34, 8, -8, 7, "grass", 0.0, 4, 30),
    ("KlippeMitte", -10, -59, 31, 8, -8, 17, "grass", 0.0, 5, 28),
    ("KlippeKante", -8, -65.5, 27, 7, -8, 26, "grass", 0.0, 6, 26),
    # Windmühlenhügel: vier Terrassen
    ("Terrasse1", 40, -38, 17, 13, -1, 5, "grass", 0.0, 7, 22),
    ("Terrasse2", 44, -43, 12, 10, 4, 10, "grass", 0.0, 8, 18),
    ("Terrasse3", 47, -47, 8.5, 7.5, 9, 15, "grass", 0.0, 9, 16),
    ("Terrasse4", 49, -50, 6, 5.5, 14, 20, "grass", 0.06, 10, 14),
    # Leuchtturm-Fels an der Hafeneinfahrt
    ("LeuchtturmFels", 64, -27, 8, 7, -7, 8, "grass", 0.05, 11, 16),
    # Strand: Brandungsfelsen mit Überhang und der Felsbogen
    ("Brandungsfels", -22, 64, 5, 4.5, -7, 9, "sand", 0.25, 12, 14),
    ("Kurbelfels", 20, 42, 6, 5, -1, 4.5, "grass", 0.08, 18, 14),
    ("Duenenfels", -7, 46, 3.4, 3, -1, 3.2, "sand", 0.12, 19, 12),
    ("Wiesenstufe", -60, 30, 10, 8, -1, 7, "grass", 0.05, 21, 16),
    # Kleine Felsen in den Übergängen (Hüpfsteine, Aussichtsfelsen)
    ("Huepfstein1", 3, -36.5, 2.3, 2.0, -1, 3.6, "grass", 0.12, 22, 10),
    ("Huepfstein2", 8.5, -40.2, 2.1, 1.9, -1, 5.3, "grass", 0.12, 23, 10),
    ("Rundfels", -14, 8, 3.6, 3.2, -1, 4.2, "grass", 0.15, 24, 12),
    ("Brueckenfels", 22, 22, 4.2, 3.0, -1, 3.6, "grass", 0.1, 25, 12),
    ("Duenenkamm", 24, 32, 5.5, 2.8, -1, 3.6, "sand", 0.1, 26, 12),
    ("Pilzfels", -25, 8, 4.0, 3.4, -1, 5.0, "grass", 0.1, 27, 12),
    ("Seefels", -21, -33, 3.4, 3.0, -1, 4.4, "grass", 0.12, 28, 12),
    ("Wegfels", 22, -27, 3.0, 2.6, -1, 3.4, "grass", 0.1, 29, 12),
    ("Trittfels", -13, 69, 3.2, 2.8, -7, 4.5, "sand", 0.15, 13, 12),
    ("Fasskanzel", 22, 68, 4.5, 4, -7, 7, "sand", 0.2, 14, 14),
    ("BogenWest", 33, 60, 2.6, 2.6, -7, 8, "rock", 0.0, 15, 12),
    ("BogenOst", 41, 63, 2.6, 2.6, -7, 8, "rock", 0.0, 16, 12),
    ("Bogen", 37, 61.5, 6.5, 2.4, 6, 9, "grass", 0.1, 17, 14),
    # Hafen-Hochweg: Molenturm an der Hafeneinfahrt, Möwenfels draußen im Meer
    ("Molenturm", 84, 6, 3.2, 3.2, -7, 12.3, "rock", 0.05, 32, 12),
    ("Moewenfels", 86, -13, 4.5, 4.0, -7, 20, "grass", 0.12, 31, 14),
    # Adlerhorst: Felsnadel auf der Klippenkante (26 -> 44)
    ("Adlerhorst", -20, -66, 4.5, 4.0, -8, 44, "grass", 0.06, 30, 14),
]

# Durchbrüche: Rechteck x0, x1, z0, z1 und Höhe von/bis, die aus allen Massiven darin herausgeschnitten wird.
CUTS = [
    (CAVE[0], CAVE[1], CAVE[2], CAVE[3], -2.0, CAVE_ROOF),     # Gezeitenhöhle (Ost-West durch den Klapperfels)
    (-23.0, -17.0, -75.0, -50.0, 7.0, 11.8),                   # Klippenhöhle 1 (Bank -> Meeresbalkon)
    (3.5, 9.5, -80.0, -57.0, 17.0, 21.4),                      # Klippenhöhle 2 (Absatz -> Ausguck über dem Meer)
    (-34.0, -28.5, -75.0, -43.0, 1.2, 4.4),                    # Grotte hinter dem Wasserfall
    (-27.0, -11.0, -80.0, -59.0, -3.0, 5.4),                   # Schmugglerhalle unter der Klippe (zum Meer offen)
    (-21.6, -19.0, -64.0, -61.0, 5.0, 7.5),                    # Schacht: Loch im Boden von Klippenhöhle 1 -> Halle
]

# Kleine Felssimse (Mitte x, z, Radius, Oberkante): Wendelpfad um den Klapperfels und Kletterhilfen.
LEDGES = []
SPIRAL = 9   # Anzahl Simse im Wendelpfad (danach folgen Spitzen-Sims und Klippen-Simse)


def _blob_k(a, seed):
    return (1.0 + 0.08 * math.sin(2 * a + 0.7 * seed) + 0.07 * math.sin(3 * a + seed) + 0.05 * math.sin(5 * a + 1.7 * seed)
            + 0.035 * math.sin(9 * a + 2.3 * seed))


def _spiral():
    """Wendelpfad: Simse sitzen außen an der Wand des Mittelteils (Form des Felsens mitgerechnet)."""
    cx, cz, rx, rz, seed = 3.0, -16.0, 9.0, 7.5, 2
    for i in range(SPIRAL):
        a = math.radians(70 - i * 28)
        k = _blob_k(a, seed)
        LEDGES.append((cx + (rx * k + 1.5) * math.cos(a), cz + (rz * k + 1.5) * math.sin(a), 1.9, 10.3 + i * 1.34))
    LEDGES.append((2.0 - 7.2, -17.0 + 0.0, 1.8, 30.5))   # Sims an der Spitze (Geysir-Ziel)


_spiral()


def _eyrie():
    """Simse um den Adlerhorst: 5 Stück von der Kante (26) bis 33.2, danach Ranken bis oben."""
    cx, cz, rx, rz, seed = -20.0, -66.0, 4.5, 4.0, 30
    out = []
    for i in range(5):
        a = math.radians(90 - i * 50)
        k = _blob_k(a, seed)
        out.append((cx + (rx * k + 1.4) * math.cos(a), cz + (rz * k + 1.4) * math.sin(a), 1.7, 27.6 + i * 1.4))
    return out


EYRIE = _eyrie()
LEDGES += [
    (0.0, -50.2, 1.8, 13.5),       # Sockel für Zielscheibe 1 (über der Klippenbank)
    (-26.0, -59.6, 1.8, 21.5),     # Sockel für Zielscheibe 3 (neben dem Wasserfall)
    (-4.0, -57.6, 1.7, 19.2),      # Felstritte vom Absatz zur Kante (im Wind)
    (-9.0, -57.4, 1.7, 21.4),
    (-14.0, -57.6, 1.7, 23.6),
    (7.5, -49.7, 1.7, 9.2),        # Klettersimse Bank (7) -> Scheiben-Sims (13.5) -> Absatz (17)
    (3.6, -49.6, 1.6, 11.4),
    (-3.6, -50.5, 1.7, 15.6),
    (8.0, -14.0, 1.5, 2.1),        # Felsinsel in der Gezeitenhöhle (bleibt bei Flut trocken)
] + EYRIE

# Rampen (x0, z0, x1, z1, Breite, Art): Höhen kommen automatisch vom Gelände an beiden Enden.
# ----------------------------------------------------------------------------- Himmels-Etagen
# Schwebende Felsen: (Name, x, z, Radius x, Radius z, Oberkante, Dicke, Tiefe des Kegels darunter, Oberfläche)
FLOATS = []
CROWN = 9   # schwebende Felsen der Kronen-Wendel


def add_float(name, x, z, r, top, thick=1.2, depth=None, rz=None, kind="grass"):
    FLOATS.append((name, x, z, r, rz if rz is not None else r * 0.85, top, thick, depth if depth is not None else r * 1.3, kind))


def _crown():
    """Uhrwerk-Krone: Wendel aus schwebenden Felsen vom Gipfel (37) zum Kronen-Plateau (52) über dem Klapperfels."""
    cx, cz = 2.0, -17.0
    for i in range(CROWN):
        a = math.radians(20 - i * 40)
        add_float(f"Krone{i}", cx + 8.2 * math.cos(a), cz + 8.2 * math.sin(a), 1.9, 38.6 + i * 1.4, 1.0, 3.0)
    a = math.radians(20 - CROWN * 40 + 8)
    add_float("KronenPlateau", cx + 16.0 * math.cos(a), cz + 16.0 * math.sin(a), 6.5, 52.0, 2.5, 9.0, 5.8)


_crown()


def _archipelago():
    """Himmels-Archipel über Brunos Wiese: schwebende Insel (30) -> Himmelsweide (38) -> Pilzwolke (46)
    -> Windturm-Insel (58) -> Felstreppe -> Himmelsgarten (68), höchster Punkt der Welt."""
    ax, az, bx, bz = -38.5, 34.5, -46.6, 40.3
    for i in range(3):
        t = (i + 1) / 4
        add_float(f"Himmelstritt{i}", ax + (bx - ax) * t, az + (bz - az) * t, 1.6, 32.0 + 2.0 * i, 1.0, 3.0)
    add_float("Himmelsweide", -52, 44, 7.0, 38.0, 2.0, 8.0, 6.0)
    add_float("Pilzwolke", -58, 34, 4.0, 46.0, 1.6, 5.0)
    add_float("Windturm", -50, 24, 4.5, 58.0, 1.8, 6.0)
    for i in range(4):
        a = math.radians(175 + 30 * i)
        add_float(f"Himmelstreppe{i}", -38 + 8.8 * math.cos(a), 18 + 8.8 * math.sin(a), 1.6, 60.0 + 2.0 * i, 1.0, 3.0)
    add_float("Himmelsgarten", -38, 18, 6.5, 68.0, 2.4, 9.0, 5.8)


_archipelago()
add_float("Wetterfels", 27, -60, 3.5, 41.6, 1.2, 6.0)   # über dem Windmühlenhügel, Kanone zur Krone
for _i, (_x, _z) in enumerate(((83.0, 0.2), (87.0, -3.0), (83.5, -6.2))):   # Felstritte Molenturm (12.3) -> Möwenfels (20)
    add_float(f"Moewentritt{_i}", _x, _z, 1.6, 14.3 + 2.0 * _i, 1.0, 3.0)
# Mittlere Etage: Hochweg Brückenfels -> Felssockel, Seequerung zur Klippenbank, Klettersimse an der Klippe
for _i, (_x, _z, _t) in enumerate(((21.0, 16.0, 5.4), (18.0, 11.0, 6.8), (14.5, 6.0, 8.0), (10.5, 1.5, 9.2))):
    add_float(f"Hochweg{_i}", _x, _z, 1.8, _t, 1.0, 3.0)
for _i, _t in enumerate((3.4, 5.0, 6.2, 6.0, 6.8, 7.4, 6.9, 7.6, 8.2)):
    add_float(f"Seequerung{_i}", -28.5 + 2.0 * math.sin(_i * 1.3), 1.0 - 5.3 * _i, 1.8, _t, 1.0, 3.0)
FLOAT_DEPTH = {f[0]: f[7] for f in FLOATS}

# Baumkronen-Dorf: Riesenbäume (x, z); Deck = Boden + 20.5, Hängebrücken zwischen den Decks
TREES = [(-50.0, 16.0), (-58.0, 35.0), (-44.0, 47.0)]
TREE_DECK = 20.5


def _tree_bridges():
    out = []
    for (a, b) in ((0, 1), (1, 2)):
        (ax, az), (bx, bz) = TREES[a], TREES[b]
        ay = base(ax, az) if a != 1 else 7.0
        by = base(bx, bz) if b != 1 else 7.0
        d = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / d, (bz - az) / d
        out.append((ax + ux * 3.0, az + uz * 3.0, ay + TREE_DECK, bx - ux * 3.0, bz - uz * 3.0, by + TREE_DECK, 2.6, "bridge"))
    return out


RAMPS = _tree_bridges() + [
    (67.4, 18.5, 12.3, 81.2, 7.6, 12.3, 3.0, "bridge"),   # Hängebrücke Kranplattform -> Molenturm (feste Höhen)
    (24.0, 7.0, 11.0, -7.0, 4.5, "path"),        # Hub -> Felssockel
    (33.0, -15.0, 38.5, -27.5, 4.5, "path"),     # Hafen -> Terrasse 1
    (31.0, -40.0, 16.0, -50.0, 4.0, "path"),     # Terrasse 1 -> Klippenbank
    (34.0, -28.0, 46.0, -34.5, 3.6, "path"),     # Terrasse 1 -> Terrasse 2
    (51.5, -12.5, 60.5, -23.5, 4.0, "path"),     # Kai -> Leuchtturm-Fels
    (53.5, -50.0, 84.0, -50.0, 4.0, "slide"),    # Sandrutsche von der Mühle: Absprung übers Meer
]

PATHS = [
    [(0, 56), (0, 40), (2, 24), (12, 10), (24, 7)],
    [(26, -14), (32, -15)],
    [(2, 24), (20, 14), (36, 4), (40, -8), (33, -15)],
    [(36, 4), (52, -4), (53.5, -14.5)],
    [(2, 24), (-16, 22), (-34, 18), (-44, 8), (-30, -6), (-24, -14)],
    [(-16, 22), (-24, 40), (-12, 50), (0, 56)],
    [(26, -14), (32, -15)],
]

_PIECES = None


def _cut_pieces(poly, y0, y1, cut):
    """Zerlegt (poly, y0, y1) an einem Durchbruch in Teile außerhalb und Teile ober-/unterhalb der Lücke."""
    x0, x1, z0, z1, ylo, yhi = cut
    outs = [_clip(poly, -1, 0, -x1), _clip(poly, 1, 0, x0)]
    mid = _clip(_clip(poly, 1, 0, x1), -1, 0, -x0)
    outs += [_clip(mid, 0, 1, z0), _clip(mid, 0, -1, -z1)]
    res = [(p, y0, y1, False) for p in outs if len(p) >= 3 and _area(p) > 0.05]
    ins = _clip(_clip(mid, 0, -1, -z0), 0, 1, z1)
    if len(ins) >= 3 and _area(ins) > 0.05:
        if ylo > y0:
            res.append((ins, y0, min(ylo, y1), False))
        if yhi < y1:
            res.append((ins, max(yhi, y0), y1, True))   # Decke: braucht eine Unterseite
    return res


def pieces():
    """Alle Felsteile: (Name, Polygon, Fuß, Oberkante, Oberfläche, Überhang, braucht Unterseite)."""
    global _PIECES
    if _PIECES is not None:
        return _PIECES
    out = []
    for (name, cx, cz, rx, rz, y0, y1, top, flare, seed, n) in MESAS:
        parts = [(blob(cx, cz, rx, rz, seed, n), y0, y1, False)]
        for cut in CUTS:
            nxt = []
            for (p, a, b, under) in parts:
                if cut[4] < b and cut[5] > a and any(cut[0] < q[0] < cut[1] and cut[2] < q[1] < cut[3] for q in _probe(p)):
                    nxt += [(pp, aa, bb, under or u2) for (pp, aa, bb, u2) in _cut_pieces(p, a, b, cut)]
                else:
                    nxt.append((p, a, b, under))
            parts = nxt
        for (p, a, b, under) in parts:
            out.append((name, p, a, b, top, flare, under))
    for i, (x, z, r, t) in enumerate(LEDGES):
        out.append((f"Sims{i}", blob(x, z, r, r * 0.8, 20 + i, 10), t - 1.3, t, "grass", 0.15, True))
    for (name, x, z, rx, rz, top, thick, depth, kind) in FLOATS:
        out.append((name, blob(x, z, rx, rz, 40 + len(name) + int(top), 12 if rx < 4 else 18), top - thick, top, kind, 0.1, True))
    _PIECES = out
    return out


def _probe(poly):
    """Stichproben im Polygon (für den groben Test, ob ein Durchbruch es trifft)."""
    xs = [q[0] for q in poly]
    zs = [q[1] for q in poly]
    pts = []
    for i in range(9):
        for j in range(9):
            x = min(xs) + (max(xs) - min(xs)) * i / 8
            z = min(zs) + (max(zs) - min(zs)) * j / 8
            if inside(poly, x, z):
                pts.append((x, z))
    return pts


def ramp_height(x, z, ignore_ramps=False):
    best = None
    if ignore_ramps:
        return None
    for r in ramp_list():
        (ax, az, ay, bx, bz, by, w, _kind) = r
        if _kind == "bridge":  # Hängebrücken hoch oben zählen nicht als Boden für Bodenobjekte
            continue
        dx, dz = bx - ax, bz - az
        L2 = dx * dx + dz * dz
        t = ((x - ax) * dx + (z - az) * dz) / L2
        if -0.02 <= t <= 1.02:
            px, pz = ax + dx * t, az + dz * t
            if math.hypot(x - px, z - pz) <= w * 0.5:
                y = ay + (by - ay) * max(0.0, min(1.0, t))
                best = y if best is None else max(best, y)
    return best


_RAMPS = None


def _fit_end(ax, az, bx, bz, top):
    """Verschiebt das obere Rampenende genau an die Felskante (plus 0.6 m auf die Fläche), damit keine Stufe bleibt."""
    L = math.hypot(bx - ax, bz - az)
    dx, dz = (bx - ax) / L, (bz - az) / L
    d = L
    while d > 0.5 and solid(ax + dx * d, top - 0.3, az + dz * d):
        d -= 0.1
    d = min(L, d + 0.6)
    return ax + dx * d, az + dz * d


def ramp_list():
    """Rampen mit berechneten Endhöhen: (x0, z0, y0, x1, z1, y1, Breite, Art)."""
    global _RAMPS
    if _RAMPS is None:
        _RAMPS = []
        for r in RAMPS:
            if len(r) == 8:  # Brücke mit festen Höhen
                _RAMPS.append(r)
                continue
            (ax, az, bx, bz, w, kind) = r
            ay = height(ax, az, ramps=False)
            by = height(bx, bz, ramps=False)
            if kind == "slide":
                by = 3.0
            elif by > ay + 1.0:
                bx, bz = _fit_end(ax, az, bx, bz, by)
            _RAMPS.append((ax, az, ay, bx, bz, by, w, kind))
    return _RAMPS


def height(x: float, z: float, ramps: bool = True, below: float = 999.0, floats: bool = False) -> float:
    """Oberste begehbare Fläche bei (x, z) unterhalb von 'below' (für Höhlenböden: below = Decke).
    Schwebende Felsen zählen nur mit floats=True (sonst landen Bodenobjekte auf ihnen)."""
    h = base(x, z)
    for (_n, p, a, b, _t, _f, _u) in pieces():
        if not floats and _n in FLOAT_DEPTH:
            continue
        if b <= below and b > h and inside(p, x, z):
            h = b
    if ramps:
        r = ramp_height(x, z)
        if r is not None and r <= below:
            h = max(h, r)
    return h


def solid(x: float, y: float, z: float) -> bool:
    """Liegt der Punkt in einem Felsmassiv?"""
    return any(a <= y <= b and inside(p, x, z) for (_n, p, a, b, _t, _f, _u) in pieces())


def mesa_top(name: str) -> float:
    for m in MESAS:
        if m[0] == name:
            return m[6]
    raise KeyError(name)


def region(x: float, z: float) -> str:
    if math.hypot(x - ARENA[0], z - ARENA[1]) < ARENA[2]:
        return "arena"
    if math.hypot(x - LAKE[0], z - LAKE[1]) < LAKE[2] + 2.0:
        return "lake"
    if in_cave(x, z, 6.0):
        return "cave"
    if harbor_edge(x, z) > -3.0:
        return "harbor"
    return "land"


def on_path(x: float, z: float, w: float = 1.7) -> bool:
    for line in PATHS:
        for (ax, az), (bx, bz) in zip(line, line[1:]):
            dx, dz = bx - ax, bz - az
            t = max(0.0, min(1.0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)))
            if math.hypot(x - ax - dx * t, z - az - dz * t) < w:
                return True
    return False
