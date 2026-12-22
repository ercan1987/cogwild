"""Himmels-Etagen über der Insel: Uhrwerk-Krone mit Glockenturm (Runde 1–2), weitere Runden folgen hier."""
import math
from kk2_base import S, H, nodes, group, inst, on_ground, script_node, paths, screw_path, xf
from kk2_res import G, PR, L, T, PL, LF, PZ, GEAR, KEY, OIL, HONEY, HIDDEN, vines
from kk2_osten import ladder


def _float(name):
    return next(f for f in S.FLOATS if f[0] == name)


def build() -> int:
    n = 0
    group("Himmel")
    # Uhrwerk-Krone: eine Schraube pro schwebendem Fels, Honig auf halber Höhe
    crown = [(f[1], f[5] + 0.1, f[2]) for f in S.FLOATS if f[0][5:].isdigit() and f[0].startswith("Krone")]
    n += screw_path("SchraubenKrone", "Himmel", crown, 7, 0.7, air=True)
    inst("KronenHonig", HONEY, "Himmel", crown[4][0], crown[4][1] + 0.5, crown[4][2])
    # Kronen-Plateau (52) mit Glockenturm; Leiter an der Vorderseite, oben die Glockenstube (59.3)
    _, px, pz, prx, prz, ptop, *_ = _float("KronenPlateau")
    inst("Glockenturm", L + "bell_tower.tscn", "Himmel", px, ptop, pz, 0)
    ladder("TurmLeiter", "Himmel", px, ptop, pz - 2.6, 0, 7.3, 1.2)
    inst("GlockenSchluessel", KEY, "Himmel", px + 1.2, ptop + 7.3 + 1.0, pz + 1.0)
    inst("GlockenKamera", "res://scenes/camera/camera_zone.tscn", "Himmel", px, ptop + 8.5, pz, 0, "size = Vector3(5, 3.2, 5)\nuse_yaw = false\npitch_deg = 30.0\ndistance = 8.0\n")
    for i, (x, y, z) in enumerate([(px + 4, 62, pz - 4), (px - 8, 58, pz + 6)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Himmel", x, y, z)
    # Runde 3: Adlerhorst (Felsnadel 26 -> 44) – Simse im Wind, Ranken bis oben, Seilrutsche von der Krone
    n += screw_path("SchraubenHorst", "Himmel", [(x, t + 0.1, z) for (x, z, r, t) in S.EYRIE], 5, 0.7, air=True)
    vines("HorstRanken", "Himmel", -20.0, -66.0, -110.0, S.EYRIE[-1][3], 44.0, 2.4)
    inst("HorstWind", G + "wind_zone.tscn", "Himmel", -17, 31, -66, 90, "size = Vector3(12, 8, 12)\npush_speed = 2.5\ngust_time = 1.2\ncalm_time = 3.2\n")
    inst("KlippenSchluessel", KEY, "Himmel", -20, 45.0, -66)
    inst("HorstHonig", HONEY, "Himmel", -18.5, 44.6, -64.5)
    sx, sz = px - 0.54 * 4.5, pz - 0.84 * 4.5
    inst("KronenSeil", T + "zipline.tscn", "Himmel", sx, ptop + 2.4, sz, 0, f"end_point = Vector3({-19 - sx:.1f}, {46.0 - ptop - 2.4:.1f}, {-64.5 - sz:.1f})\n")
    # Runde 4: Himmels-Archipel (30 -> 68): Tritte, Sprungpilz, Aufwind, Felstreppe, Himmelsgarten mit Zahnrad
    def top(name, dy=0.0):
        f = _float(name)
        return (f[1], f[5] + dy, f[2])
    n += screw_path("SchraubenHimmelstritte", "Himmel", [top(f"Himmelstritt{i}", 0.1) for i in range(3)], 3, 0.7, air=True)
    inst("WeidenPilz", T + "bounce_mushroom.tscn", "Himmel", -55.0, 38.0, 40.0)
    for i, (x, z) in enumerate([(-49, 46), (-53, 48)]):
        inst(f"WeidenBlumen{i}", PR + "flower_patch.tscn", "Himmel", x, 38.0, z, i * 70)
    inst("WeidenHonig", HONEY, "Himmel", -50.0, 38.6, 42.0)
    inst("PilzAufwind", T + "updraft.tscn", "Himmel", -55.5, 46.0, 30.5, 0, "size = Vector3(3.5, 15, 3.5)\n")
    n += screw_path("SchraubenTreppe", "Himmel", [top(f"Himmelstreppe{i}", 0.1) for i in range(4)], 3, 0.7, air=True)
    gx, gy, gz = top("Himmelsgarten")
    inst("InselZahnrad", GEAR, "Himmel", gx + 1.5, gy + 1.3, gz - 1.0)
    n += screw_path("SchraubenGarten", "Himmel", [(gx - 3, gy + 0.1, gz + 2), (gx + 3, gy + 0.1, gz + 3)], 2, 0.7, air=True)
    for i, (x, z, sc) in enumerate([(gx - 3.5, gz - 2.5, 1.0), (gx + 3.5, gz + 1.0, 0.8)]):
        inst(f"GartenBaum{i}", PR + "tree_round.tscn", "Himmel", x, gy, z, i * 90, "", sc)
    d = math.hypot(px - gx, pz - gz)
    ux, uz = (px - gx) / d, (pz - gz) / d
    sx2, sz2 = gx + ux * 4.8, gz + uz * 4.8
    ex2, ez2 = px - ux * 3.5, pz - uz * 3.5
    inst("GartenSeil", T + "zipline.tscn", "Himmel", sx2, gy + 3.0, sz2, 0, f"end_point = Vector3({ex2 - sx2:.1f}, {ptop + 1.9 - gy - 3.0:.1f}, {ez2 - sz2:.1f})\n")
    for i, (x, y, z) in enumerate([(-45, 52, 30), (-40, 74, 14)]):
        inst(f"MoeweH{i}", LF + "gull.tscn", "Himmel", x, y, z)
    # Runde 5: vom Mühlen-Ausguck über Bröckelplatten zum Wetterfels (41.6), Kanone zur Krone
    ax, ay, az = S.WINDMILL[0] - 6.6, S.WINDMILL[2] + 14.3, S.WINDMILL[1] + 2.4
    wx2, wy2, wz2 = top("Wetterfels")
    slabs = []
    for i, t in enumerate((0.2, 0.4, 0.6)):
        x, z, y = ax + (wx2 - ax) * t, az + (wz2 - az) * t, 36.0 + 1.8 * i
        inst(f"WetterBroeckel{i}", PL + "crumble_slab.tscn", "Himmel", x, y, z)
        slabs.append((x, y + 0.2, z))
    n += screw_path("SchraubenWetter", "Himmel", slabs, 2, 0.7, air=True)
    nodes.append(f'[node name="KanonenZielKrone" type="Marker3D" parent="Himmel"]\ntransform = {xf(px + 2.5, ptop + 0.4, pz + 1.5)}\n')
    inst("WetterKanone", T + "barrel_cannon.tscn", "Himmel", wx2 - 1.0, wy2, wz2 + 1.0, 0, 'target = NodePath("../KanonenZielKrone")\nflight_time = 2.0\n')
    inst("WetterHonig", HONEY, "Himmel", wx2 + 1.2, wy2 + 0.6, wz2 - 0.8)
    # Runde 6: Hafen-Hochweg – Kran (12.3) -> Hängebrücke -> Molenturm -> Felstritte -> Möwenfels (20) mit Ölkanne;
    # vom Leuchtturm-Umgang (30.4) eine Seilrutsche hinüber
    br = [r for r in S.RAMPS if len(r) == 8 and r[7] == "bridge"][0]
    n += screw_path("SchraubenBruecke", "Himmel", [(br[0], br[2] + 0.1, br[1]), (br[3], br[5] + 0.1, br[4])], 2, 0.7, air=True)
    n += screw_path("SchraubenMoewe", "Himmel", [top(f"Moewentritt{i}", 0.1) for i in range(3)], 2, 0.7, air=True)
    inst("Oeldose2", OIL, "Himmel", 86.0, 21.0, -13.0)
    for i, (x, y, z) in enumerate([(88, 27, -15), (82, 24, -8)]):
        inst(f"MoeweM{i}", LF + "gull.tscn", "Himmel", x, y, z)
    lx, lz, ly = S.LIGHTHOUSE[0], S.LIGHTHOUSE[1], S.LIGHTHOUSE[2]
    sx3, sz3 = lx + 3.0, lz + 0.4
    inst("LeuchtSeilMoewe", T + "zipline.tscn", "Himmel", sx3, ly + 22.4 + 2.8, sz3, 0, f"end_point = Vector3({85.0 - sx3:.1f}, {20.0 + 1.9 - ly - 22.4 - 2.8:.1f}, {-11.5 - sz3:.1f})\n")
    # Runde 7: mittlere Etage – Hochweg (Brückenfels -> Felssockel), Seequerung (über den See zur Klippenbank),
    # Klettersimse an der Klippe (Bank 7 -> Scheiben-Sims 13.5 -> Absatz 17)
    n += screw_path("SchraubenHochweg", "Himmel", [top(f"Hochweg{i}", 0.1) for i in range(4)], 1, 0.7, air=True)
    sq = [top(f"Seequerung{i}", 0.1) for i in range(9)]
    n += screw_path("SchraubenSeequerung", "Himmel", [sq[1], sq[4], sq[7]], 3, 0.7, air=True)
    inst("SeequerungHonig", HONEY, "Himmel", sq[5][0], sq[5][1] + 0.5, sq[5][2])
    for i, (x, z) in enumerate([(-31, -14), (-28, -27)]):
        inst(f"FischS{i}", LF + "fish_jumper.tscn", "Himmel", x, S.LAKE_SURFACE, z, i * 80)
    # Runde 8: Unterwelt – Schmugglerhalle unter der Steilklippe (zum Meer offen), Schacht aus Klippenhöhle 1
    group("Unterwelt")
    hy = H(-19, -67, below=5.0)
    inst("Roboter4", G + "windup_robot.tscn", "Unterwelt", -14.5, H(-14.5, -70, below=5.0), -70, 200)
    for i, (x, z) in enumerate([(-24.5, -61.5), (-23.5, -64), (-13.5, -62)]):
        inst(f"Schmuggelkiste{i}", G + "breakable_crate.tscn", "Unterwelt", x, H(x, z, below=5.0), z, i * 30, "amount = 1\n")
    n += 3
    inst("HallenHonig", HONEY, "Unterwelt", -16, H(-16, -64, below=5.0) + 0.6, -64)
    inst("SchachtRanken", T + "vine_wall.tscn", "Unterwelt", -19.0, H(-19.6, -62.5, below=5.0), -62.5, 90, f"height = {7.0 - H(-19.6, -62.5, below=5.0):.2f}\nwidth = 2.4\nair_grab = false\n")
    inst("HallenKamera", "res://scenes/camera/camera_zone.tscn", "Unterwelt", -19, 3.0, -68, 0, "size = Vector3(15, 5, 18)\nuse_yaw = false\npitch_deg = 16.0\ndistance = 7.0\n")
    for i, (x, z) in enumerate([(-22, -74), (-16, -76)]):
        inst(f"HallenKrabbe{i}", LF + "beach_crab.tscn", "Unterwelt", x, H(x, z, below=5.0), z, i * 90)
    # Runde 10: Abkürzung nach unten – Seilrutsche vom Adlerhorst über den See (Absprung ins Wasser)
    inst("HorstSeil", T + "zipline.tscn", "Himmel", -22.5, 46.4, -63.5, 0, f"end_point = Vector3({-36.0 + 22.5:.1f}, {4.5 - 46.4:.1f}, {-27.0 + 63.5:.1f})\n")
    # Runde 9: Baumkronen-Dorf – zwei weitere Riesenbäume, Hängebrücken zwischen den Baumhäusern
    shelves = [(0, 2.2), (75, 4.6), (150, 7.0), (225, 9.4), (300, 11.8), (15, 14.2), (90, 16.6)]
    for k, (tx, tz) in enumerate(S.TREES[1:], start=2):
        ty = H(tx, tz, ramps=False)
        inst(f"Riesenbaum{k}", L + "giant_tree.tscn", "Himmel", tx, ty, tz, 0)
        pts = []
        for (deg, h) in shelves:
            a = math.radians(deg)
            pts.append((tx + 4.8 * math.cos(a), ty + h + 0.1, tz - 4.8 * math.sin(a)))
        n += screw_path(f"SchraubenBaum{k}", "Himmel", pts[1:6], 3, 0.7, air=True)
        inst(f"BaumPilz{k}", T + "bounce_mushroom.tscn", "Himmel", pts[-1][0], pts[-1][1] - 0.1, pts[-1][2])
        inst(f"DeckHonig{k}", HONEY, "Himmel", tx + 1.0, ty + S.TREE_DECK + 0.6, tz)
    for i, r in enumerate([r for r in S.RAMPS if len(r) == 8 and r[7] == "bridge"][:2]):
        mx, my, mz = (r[0] + r[3]) / 2, (r[2] + r[5]) / 2, (r[1] + r[4]) / 2
        inst(f"BrueckenSchraube{i}", "res://scenes/gameplay/collectibles/screw.tscn", "Himmel", mx, my + 0.8, mz)
    n += 2
    return n
