"""4. Steilklippe (Nord): Bank 7 -> Absatz 17 -> Kante 26, zwei Höhlen-Durchbrüche, Aufwinde, Wind, Zielscheiben.
5. Tiefer See (West) mit Wasserfall-Kaskade, Grotte, Seerosen und Wrack."""
import math
from kk2_base import S, H, nodes, group, inst, on_ground, script_node, paths, screw_path, xf
from kk2_res import G, C, K, PR, L, T, PL, LF, PZ, GEAR, SCREW, KEY, OIL, HONEY, HIDDEN, vines, face_z

FLAT = "Transform3D(1, 0, 0, 0, 0, 1, 0, -1, 0, {x:.2f}, {y:.2f}, {z:.2f})"


def fall(name, parent, x, top, z, drop, width=3.4):
    inst(name, G + "water/waterfall.tscn", parent, x, top, z, 0, f"width = {width}\nheight = {drop:.2f}\n")


def stream(name, parent, x, y, z_from, z_to, width=3.0):
    """Flach gelegter Wasserfall als Bach, fließt nach Süden (+z)."""
    nodes.append(f'[node name="{name}" parent="{parent}" instance=ExtResource("{_res(G + "water/waterfall.tscn")}")]\n'
                 f'transform = {FLAT.format(x=x, y=y + 0.06, z=z_from)}\nwidth = {width}\nheight = {z_to - z_from:.2f}\nsplash = false\n')


def _res(p):
    from kk2_base import res
    return res(p)


def build_klippe() -> int:
    n = 0
    group("Klippe")
    # Bank (7): zwei Aufwinde zum Absatz, Ranken als Alternative, Höhle 1 mit Rahmen
    for i, x in enumerate((-6.0, 9.0)):
        inst(f"Aufwind{i}", T + "updraft.tscn", "Klippe", x, 7.0, -47.3, 0, "size = Vector3(3.5, 14, 3.5)\n")
    vines("BankRanken", "Klippe", 15.0, -60.0, 90.0, 7.0, 17.0, 3.0)
    z1 = face_z(-20, 12.4, -44, -70)
    inst("Hoehle1Rahmen", L + "mine_frame.tscn", "Klippe", -20, 7.0, z1 + 0.2, 0)
    inst("Hoehle1Kamera", "res://scenes/camera/camera_zone.tscn", "Klippe", -20, 9.4, -63, 0, "size = Vector3(6, 4.8, 22)\nuse_yaw = false\npitch_deg = 12.0\ndistance = 6.0\n")
    n += screw_path("SchraubenBank", "Klippe", [(-24, 7.1, -47), (-10, 7.1, -47), (4, 7.1, -47), (12, 7.1, -48.5)], 4)
    inst("BankKiste", G + "breakable_crate.tscn", "Klippe", -14, 7.0, -48, 20, "amount = 1\n")
    n += 1
    # Zielscheiben (Muttern-Spucker): über der Bank, in Höhle 1, neben dem Wasserfall
    targets = []
    for i, (x, y, z, yaw) in enumerate([(0, 13.5, -50.2, 0), (-20, 7.0, -71.0, 0), (-26, 21.5, -59.6, 0)]):
        inst(f"Scheibe{i}", PZ + "hit_target.tscn", "Klippe", x, y, z, yaw, 'accepts = PackedStringArray("nut")\n')
        targets.append(f"../Scheibe{i}")
    inst("KlippenZahnrad", GEAR, "Klippe", 0, 26 + 1.3, -63, 0, HIDDEN)
    script_node("ScheibenZaehler", "res://src/puzzles/logic_counter.gd", "Klippe", f'sources = {paths(*targets)}\nreward_target = NodePath("../KlippenZahnrad")\n')
    on_ground("Schild", G + "npcs/sign.tscn", "Klippe", 21, -46, -60, 'dialogue_ids = PackedStringArray("kk_schild_klippe")\nrepeat_ids = PackedStringArray("kk_schild_klippe")\n')
    # Absatz (17): Wind, Felstritte zur Kante, Höhle 2, Roboter
    inst("Wind", G + "wind_zone.tscn", "Klippe", -9, 21, -55, 180, "size = Vector3(16, 10, 6)\npush_speed = 3.0\ngust_time = 1.5\ncalm_time = 3.0\n")
    inst("Roboter4", G + "windup_robot.tscn", "Klippe", 12, 17.0, -55, 180)
    inst("Oeldose1", OIL, "Klippe", 6.5, 17.8, -74.5)
    z2 = face_z(6.5, 22.0, -50, -75)
    inst("Hoehle2Rahmen", L + "mine_frame.tscn", "Klippe", 6.5, 17.0, z2 + 0.2, 0)
    inst("Hoehle2Kamera", "res://scenes/camera/camera_zone.tscn", "Klippe", 6.5, 19.2, -67, 0, "size = Vector3(6, 4.4, 18)\nuse_yaw = false\npitch_deg = 12.0\ndistance = 6.0\n")
    n += screw_path("SchraubenAbsatz", "Klippe", [(-22, 17.1, -55.5), (-12, 17.1, -55), (0, 17.1, -55), (12, 17.1, -57)], 4)
    n += screw_path("SchraubenTritte", "Klippe", [(x, t + 0.1, z) for (x, z, r, t) in S.LEDGES[S.SPIRAL + 3:S.SPIRAL + 6]], 3, air=True)
    # Kante (26): Kiefern, Schlüssel, Start der Seilrutsche zum Klapperfels
    inst("KlippenSchluessel", KEY, "Klippe", -20, 27.0, -67)
    inst("Seilrutsche", T + "zipline.tscn", "Klippe", 2.0, 28.4, -61.0, 0, "end_point = Vector3(1, -3.4, 39.5)\n")
    n += screw_path("SchraubenKante", "Klippe", [(-28, 26.1, -64), (-14, 26.1, -66), (0, 26.1, -65), (12, 26.1, -64)], 3)
    for i, (x, z) in enumerate([(-24, -68), (-8, -69), (8, -68), (-30, -62)]):
        on_ground(f"Kiefer{i}", PR + "tree_pine.tscn", "Klippe", x, z, i * 40)
    for i, (x, y, z) in enumerate([(-10, 32, -50), (20, 24, -58)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Klippe", x, y, z)
    return n


def build_see() -> int:
    n = 0
    group("See_Zone")
    lx, lz = S.LAKE[0], S.LAKE[1]
    # Wasserfall-Kaskade Kante -> Absatz -> Bank -> Boden -> See
    x = S.WATERFALL
    za, zb, zc = face_z(x, 26, -30, -80), face_z(x, 17, -30, -80), face_z(x, 7, -30, -80)
    shore = lz - math.sqrt(max(0.0, S.LAKE[2] ** 2 - (x - lx) ** 2)) + 1.0
    fall("FallOben", "See_Zone", x, 26.3, za + 0.3, 9.3)
    stream("BachAbsatz", "See_Zone", x, 17.0, za + 0.3, zb + 0.3)
    fall("FallMitte", "See_Zone", x, 17.3, zb + 0.3, 10.3)
    stream("BachBank", "See_Zone", x, 7.0, zb + 0.3, zc + 0.3)
    fall("FallUnten", "See_Zone", x, 7.3, zc + 0.3, 5.6, 4.6)
    stream("BachUfer", "See_Zone", x, H(x, zc + 1.5) - 0.02, zc + 0.3, shore, 3.4)
    inst("GrottenHonig", HONEY, "See_Zone", x, 1.8, zc - 8.0)
    inst("GrottenKamera", "res://scenes/camera/camera_zone.tscn", "See_Zone", x, 2.8, zc - 12, 0, "size = Vector3(5.5, 3.2, 26)\nuse_yaw = false\npitch_deg = 10.0\ndistance = 5.0\n")
    n += screw_path("SchraubenGrotte", "See_Zone", [(x, 1.3, zc - 3), (x, 1.3, zc - 14)], 3)
    # Seerosen-Kette vom Südufer zum Wasserfall, Wrack mit Truhe, Seegras
    for i, (px, pz) in enumerate([(-35, -12), (-33, -17), (-32, -22), (-32.5, -27), (-33.5, -31.5)]):
        inst(f"Seerose{i}", PL + "lily_pad.tscn", "See_Zone", px, S.LAKE_SURFACE, pz)
    n += screw_path("SchraubenSeerosen", "See_Zone", [(-35, 1.3, -12), (-33.5, 1.3, -31.5)], 2, air=True)
    wrx, wrz = lx - 2, lz
    inst("Wrack", L + "wreck.tscn", "See_Zone", wrx, H(wrx, wrz) + 0.3, wrz, 30)
    inst("WrackZahnrad", GEAR, "See_Zone/Wrack", 0, 2.0, 2.6, 0, HIDDEN)
    inst("Truhe", PZ + "treasure_chest.tscn", "See_Zone/Wrack", 0, 0.45, 2.6, 0, 'reward = NodePath("../WrackZahnrad")\n')
    for i in range(12):
        if i in (2, 7):
            continue
        a = i * math.tau / 12
        kx, kz = wrx + 9.0 * math.cos(a), wrz + 9.0 * math.sin(a)
        on_ground(f"Seegras{i}", "res://scenes/landmarks/kelp.tscn", "See_Zone", kx, kz, i * 47, scale=round(max(0.3, min(1.0, (S.LAKE_SURFACE - 0.6 - H(kx, kz)) / 8.0)), 2))
    on_ground("Luft1", G + "water/air_bubbles.tscn", "See_Zone", lx + 7, lz - 7)
    on_ground("Luft2", G + "water/air_bubbles.tscn", "See_Zone", lx - 6, lz + 6)
    n += screw_path("SchraubenSeegrund", "See_Zone", [(lx + 10, -3.0, lz + 3), (lx + 6, -5.5, lz + 2), (wrx + 3.5, -6.5, wrz)], 3, air=True)
    n += screw_path("SchraubenSeeufer", "See_Zone", [(lx + 19 * math.cos(a), None, lz + 19 * math.sin(a)) for a in (1.2, 1.8, 2.4, 3.0)], 1)
    for i, (fx, fz) in enumerate([(lx - 4, lz - 6), (lx + 5, lz + 7)]):
        inst(f"Fisch{i}", LF + "fish_jumper.tscn", "See_Zone", fx, S.LAKE_SURFACE, fz, i * 120)
    return n
