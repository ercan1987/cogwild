"""6. Brunos Wiese (Südwest): Käfig, Schatzsuche, Wiesenstufe, Riesenbaum -> Wolken -> schwebende Insel -> Seilrutsche."""
import math
from kk2_base import S, H, group, inst, on_ground, screw_path
from kk2_res import G, PR, L, T, PL, LF, PZ, GEAR, KEY, HONEY, HIDDEN

TREE_SHELVES = [(0, 2.2), (75, 4.6), (150, 7.0), (225, 9.4), (300, 11.8), (15, 14.2), (90, 16.6)]
TREE_TOP, TREE_R = 20.0, 2.6


def build() -> int:
    n = 0
    group("Wiese")
    on_ground("BrunosKaefig", G + "bruno_cage.tscn", "Wiese", -42, 40, -45)
    # Schatzsuche: das richtige X liegt neben dem großen roten Pilz
    digs = [(-52, 46), (-60, 31), (-36, 51), (-46, 4), (-26, 34)]
    inst("SchatzZahnrad", GEAR, "Wiese", digs[2][0], H(*digs[2]) + 1.3, digs[2][1], 0, HIDDEN)
    for i, (x, z) in enumerate(digs):
        on_ground(f"Buddel{i}", PZ + "dig_spot.tscn", "Wiese", x, z, 0, 'reward = NodePath("../SchatzZahnrad")\n' if i == 2 else "", dy=0.02)
    on_ground("RoterPilz", PR + "mushroom_big.tscn", "Wiese", -33.5, 53, 0, "", scale=1.6)
    # Wiesenstufe (7): Sprungpilz hoch, oben Roboter, Honig, Schrauben
    on_ground("StufenPilz", T + "bounce_mushroom.tscn", "Wiese", -48.6, 33.5)
    inst("Roboter3", G + "windup_robot.tscn", "Wiese", -63, 7.0, 27, 30)
    inst("StufenHonig", HONEY, "Wiese", -56, 7.6, 24)
    n += screw_path("SchraubenStufe", "Wiese", [(-54, 7.1, 32), (-60, 7.1, 35), (-66, 7.1, 30)], 3)
    # Riesenbaum: Pilz-Simse rundherum, Sprungpilz zum Baumhaus, Wolken zur Insel
    tx, tz = S.TREE
    ty = H(tx, tz, ramps=False)
    inst("Riesenbaum", L + "giant_tree.tscn", "Wiese", tx, ty, tz)
    shelf = []
    for (deg, h) in TREE_SHELVES:
        a = math.radians(deg)
        r = TREE_R + 2.2
        shelf.append((tx + r * math.cos(a), ty + h + 0.1, tz - r * math.sin(a)))
    n += screw_path("SchraubenBaum", "Wiese", shelf[1:-1], 5, 0.7, air=True)
    sx, sy, sz = shelf[-1]
    inst("BaumPilz", T + "bounce_mushroom.tscn", "Wiese", sx, sy - 0.1, sz)
    deck = ty + TREE_TOP + 0.5
    inst("BaumHonig", HONEY, "Wiese", tx - 1.0, deck + 0.6, tz)
    fx, fy, fz = S.FLOAT
    clouds = []
    d = math.hypot(fx - tx, fz - tz)
    ux, uz = (fx - tx) / d, (fz - tz) / d
    sx0, sz0 = tx + ux * 4.2, tz + uz * 4.2
    ex, ez = fx - ux * 8.0, fz - uz * 8.0
    for i in range(5):
        t = i / 4
        side = 1.4 if i % 2 else -1.4
        x = sx0 + (ex - sx0) * t - uz * side
        z = sz0 + (ez - sz0) * t + ux * side
        clouds.append((x, deck + 1.0 + (fy - 1.2 - deck - 1.0) * t, z))
    for i, (x, y, z) in enumerate(clouds):
        inst(f"Wolke{i}", G + "cloud.tscn", "Wiese", x, y, z)
    n += screw_path("SchraubenWolken", "Wiese", [(x, y + 0.1, z) for (x, y, z) in clouds[1:4]], 3, 0.8, air=True)
    inst("Insel", L + "floating_island.tscn", "Wiese", fx, fy, fz)
    inst("InselZahnrad", GEAR, "Wiese", fx - 1.0, fy + 1.3, fz + 1.0)
    inst("InselSeil", T + "zipline.tscn", "Wiese", fx + 3.0, fy + 2.4, fz + 2.5, 0, f"end_point = Vector3({-5 - fx - 3.0:.1f}, {H(-5, 50) + 3.0 - fy - 2.4:.1f}, {50 - fz - 2.5:.1f})\n")
    # Wiese: Bäume, Blumen, Büsche, Pilze, Wegschrauben
    for i, (x, z) in enumerate([(-66, 44), (-30, 22), (-40, 30), (-58, 52), (-22, 46)]):
        on_ground(f"Baum{i}", PR + "tree_round.tscn", "Wiese", x, z, i * 50)
    for i, (x, z) in enumerate([(-48, 44), (-40, 58), (-56, 40), (-32, 40), (-44, 24), (-26, 28)]):
        on_ground(f"Blumen{i}", PR + "flower_patch.tscn", "Wiese", x, z, i * 60)
    for i, (x, z) in enumerate([(-36, 46), (-62, 48), (-50, 2)]):
        on_ground(f"Busch{i}", PR + "bush.tscn", "Wiese", x, z, i * 90)
    for i, (x, z, s) in enumerate([(-44, 12, 1.2), (-56, 10, 0.9), (-38, 20, 1.0)]):
        on_ground(f"Pilz{i}", PR + "mushroom_big.tscn", "Wiese", x, z, i * 40, "", scale=s)
    n += screw_path("SchraubenWiese", "Wiese", [(-14, None, 24), (-28, None, 30), (-38, None, 38), (-48, None, 40), (-46, None, 50), (-30, None, 46)], 5)
    on_ground("WiesenKrug", G + "clay_pot.tscn", "Wiese", -40, 44)
    for i, (x, y, z) in enumerate([(-44, 18, 34), (-56, 26, 12)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Wiese", x, y, z)
    return n
