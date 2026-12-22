"""2. Muschelhafen (Ost) mit Becken, Stegen, Pfahlhütten, Kran, Leuchtturm und Sandburg-Arena.
3. Windmühlenhügel (Nordost): vier Terrassen, Mühlen-Stufen, Flügel, Sandrutsche ins Meer."""
import math
from kk2_base import S, H, nodes, subs, group, inst, on_ground, script_node, paths, screw_path, xf, res
from kk2_res import G, C, K, PR, L, T, PL, LF, PZ, EN, GEAR, SCREW, KEY, OIL, HONEY, HIDDEN, vines, yaw_facing

DECK = 2.1


def ladder(name, parent, x, y, z, yaw, height, width=1.2):
    """Kletterbereich ohne eigenes Modell (z. B. Leiter am Kran)."""
    sid = f"ladder_{name}"
    subs.append(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = Vector3({width}, {height}, 1.6)\n')
    nodes.append(f'[node name="{name}" type="Area3D" parent="{parent}"]\ntransform = {xf(x, y, z, yaw)}\n'
                 f'script = ExtResource("{res("res://src/gameplay/traversal/climbable.gd", "Script")}")\nmode = 1\nheight = {height}\nradius = 0.2\nwidth = {width}\n')
    nodes.append(f'[node name="CollisionShape3D" type="CollisionShape3D" parent="{parent}/{name}"]\nshape = SubResource("{sid}")\n')


def build_hafen() -> int:
    n = 0
    group("Hafen")
    # Muschels Haus am Nordkai, Käfer-Vorgarten am Weg vom Hub
    on_ground("MuschelHaus", L + "shell_house.tscn", "Hafen", 46, -14, 120)
    on_ground("Muschel", G + "npcs/muschel.tscn", "Hafen", 44, -8.5, 150,
              'dialogue_ids = PackedStringArray("kk_muschel_1", "kk_muschel_2", "kk_muschel_3", "kk_muschel_4", "kk_muschel_5")\nrepeat_ids = PackedStringArray("kk_muschel_wieder_1")\n')
    gx, gz = 36, -2
    script_node("Kaeferplage", "res://src/puzzles/enemy_group.gd", "Hafen", "", gx, H(gx, gz), gz)
    for i in range(5):
        a = i * math.tau / 5
        x, z = gx + 3.2 * math.cos(a), gz + 3.2 * math.sin(a)
        inst(f"Kaefer{i}", EN + "rust_beetle.tscn", "Hafen/Kaeferplage", x - gx, H(x, z) - H(gx, gz) + 0.1, z - gz)
    inst("KaeferZahnrad", GEAR, "Hafen", gx, H(gx, gz) + 1.3, gz, 0, HIDDEN)
    script_node("KaeferZaehler", "res://src/puzzles/logic_counter.gd", "Hafen", f'sources = {paths("../Kaeferplage")}\nreward_target = NodePath("../KaeferZahnrad")\n')
    for i, (x, z, yaw) in enumerate([(30, -7, 90), (30, 3, 90), (34, 5, 0), (40, 5, 0), (42, -7, 90)]):
        on_ground(f"Zaun{i}", PR + "fence.tscn", "Hafen", x, z, yaw)
    # Stege und Pfahlhütten im Becken
    inst("StegNord", L + "pier.tscn", "Hafen", 60, DECK, -1.0, 0)
    inst("HuetteNord", L + "stilt_hut.tscn", "Hafen", 60, DECK, 6.5, 0)
    inst("StegSued", L + "pier.tscn", "Hafen", 52, DECK, 10.5, 180)
    inst("HuetteSued", L + "stilt_hut.tscn", "Hafen", 52, DECK, 3.0, 180)
    inst("StegOst", L + "pier.tscn", "Hafen", 79, DECK, 11.0, 180)
    inst("StegEnde", K + "platform_square.tscn", "Hafen", 79, DECK, 4.0)
    inst("Krabbe1", EN + "crab_cannon.tscn", "Hafen", 79, DECK + 0.1, 4.0, 90)
    inst("Roboter2", G + "windup_robot.tscn", "Hafen", 79.5, DECK, 9.0, 0)
    inst("Oeldose2", OIL, "Hafen", 79, DECK + 1.0, 2.4)
    n += screw_path("SchraubenSteg", "Hafen", [(79, DECK + 0.1, 15), (79, DECK + 0.1, 6)], 2, air=True)
    inst("Floss", PL + "moving_raft.tscn", "Hafen", 56.5, 0.05, 11, 0, "points = PackedVector3Array(18, 0, 0)\nspeed = 3.0\nwait = 1.2\n")
    n += screw_path("SchraubenDaecher", "Hafen", [(52, DECK + 3.5, 3)], 1, air=True)
    n += screw_path("SchraubenDachNord", "Hafen", [(60, DECK + 3.5, 6.5)], 1, air=True)
    on_ground("DachMuschel", T + "bounce_clam.tscn", "Hafen", 49.0, 16.5)
    # Hafenkran am Südkai: Leiter hoch, Ausleger übers Becken (Sprung ins Wasser)
    inst("Kran", L + "crane.tscn", "Hafen", 66, 2.0, 18, 0)
    ladder("KranLeiter", "Hafen", 66, 2.0, 16.95, 0, 10.2, 1.2)
    n += screw_path("SchraubenKran", "Hafen", [(66, 12.8, 15), (66, 12.8, 9)], 2, air=True)
    inst("KranHonig", HONEY, "Hafen", 66, 13.3, 8.2)
    # Kai: Kisten, Krüge, Laternen, Krabben-Kanone
    for i, (x, z) in enumerate([(56, 18.5), (59, 19), (72, 19.5)]):
        on_ground(f"Kiste{i}", G + "breakable_crate.tscn", "Hafen", x, z, i * 25, "amount = 1\n")
    n += 3
    for i, (x, z) in enumerate([(53, -8), (70, -8.5), (62, 20.5)]):
        on_ground(f"Fass{i}", PR + "barrel.tscn", "Hafen", x, z, i * 40)
    for i, (x, z) in enumerate([(50, -6.5), (74, -7), (58, 17), (74, 17)]):
        on_ground(f"Laterne{i}", PR + "lamp_post.tscn", "Hafen", x, z, 90)
    on_ground("Krabbe2", EN + "crab_cannon.tscn", "Hafen", 84, 21, 200, dy=0.1)
    n += screw_path("SchraubenHafen", "Hafen", [(26, None, 4), (36, None, 6), (46, None, 2), (50, None, -9.5), (66, None, -9)], 2)
    for i, (x, z) in enumerate([(66, 2), (72, 9)]):
        inst(f"Fisch{i}", LF + "fish_jumper.tscn", "Hafen", x, 0, z, i * 100)
    # Leuchtturm auf dem Felsen (Kurbel + ausklappende Stufen), Seilrutsche zum Hüttendach
    lx, lz, ly = S.LIGHTHOUSE[0], S.LIGHTHOUSE[1], S.LIGHTHOUSE[2]
    inst("Leuchtturm", L + "lighthouse.tscn", "Hafen", lx, ly, lz, 90)
    inst("LeuchtturmKurbel", PZ + "crank.tscn", "Hafen", lx - 6.0, ly, lz + 1.0, 90, 'reward_target = NodePath("../Stufen")\nunwind_time = 32.0\n')
    script_node("Stufen", "res://src/puzzles/timed_platforms.gd", "Hafen")
    for i in range(14):
        a = math.radians(200 + i * 38)
        r = 4.4 if i < 11 else 4.9
        inst(f"Stufe{i}", G + "lighthouse_step.tscn", "Hafen/Stufen", lx + r * math.cos(a), ly + 1.6 + i * 1.5, lz + r * math.sin(a), -math.degrees(a) - 90)
    inst("LeuchtturmZahnrad", GEAR, "Hafen", lx, ly + 22.4 + 1.1, lz - 2.9)
    inst("LeuchtturmKamera", "res://scenes/camera/camera_zone.tscn", "Hafen", lx, ly + 11.5, lz, 0, "size = Vector3(16, 30, 16)\nuse_yaw = false\npitch_deg = 22.0\ndistance = 12.0\n")
    inst("LeuchtSeil", T + "zipline.tscn", "Hafen", 60.5, ly + 2.4, -21.0, 0, f"end_point = Vector3(-0.5, {DECK + 3.4 + 1.9 - ly - 2.4:.2f}, 27.0)\n")
    # Sandburg-Arena
    ax, az = S.ARENA[0], S.ARENA[1]
    inst("Sandburg", L + "sandcastle.tscn", "Hafen", ax, 1.0, az)
    inst("BossZahnrad", GEAR, "Hafen", ax, 2.3, az, 0, HIDDEN)
    inst("Rostzange", EN + "boss_rostzange.tscn", "Hafen", ax, 1.0, az, 0, 'reward_target = NodePath("../BossZahnrad")\n')
    inst("ArenaKamera", "res://scenes/camera/camera_zone.tscn", "Hafen", ax, 4, az, 0, "size = Vector3(24, 10, 24)\nuse_yaw = false\npitch_deg = 38.0\ndistance = 13.0\n")
    return n


def build_muehle() -> int:
    n = 0
    group("Muehle")
    wx, wz, wy = S.WINDMILL
    inst("Windmuehle", L + "windmill.tscn", "Muehle", wx, wy, wz, 180)
    inst("Fluegel", G + "windmill_blades.tscn", "Muehle", wx, wy + 11.0, wz + 7.0, 0, "degrees_per_second = 16.0\n")
    steps = []
    for i in range(9):
        deg = 470 - i * 40
        h = 1.6 + i * 1.3
        r = 4.0 - 1.2 * min(h, 14) / 14 + 1.1
        a = math.radians(deg)
        x, z = wx + r * math.cos(a), wz + r * math.sin(a)
        inst(f"MuehlenStufe{i}", G + "lighthouse_step.tscn", "Muehle", x, wy + h, z, -deg - 90)
        steps.append((x, wy + h, z))
    n += screw_path("SchraubenMuehle", "Muehle", steps[1:8], 7, 0.8, air=True)
    inst("MuehlenSchluessel", KEY, "Muehle", steps[6][0], steps[6][1] + 1.0, steps[6][2])
    px, py, pz = wx - 6.6, wy + 14.3, wz + 2.4
    inst("Ausguck", K + "platform_round.tscn", "Muehle", px, py, pz)
    inst("MuehlenZahnrad", GEAR, "Muehle", px, py + 1.2, pz)
    # Terrassen: Muschel T2 -> T3, Bröckeltritte T3 -> T4, Ranken als Alternative
    inst("TerrassenMuschel", T + "bounce_clam.tscn", "Muehle", 46.5, 10.0, -37.6)
    for i, (x, y, z) in enumerate([(44.5, 16.8, -42.0), (47.0, 18.5, -43.2)]):
        inst(f"Broeckel{i}", PL + "crumble_slab.tscn", "Muehle", x, y, z)
    vines("T4Ranken", "Muehle", wx, wz, 200.0, 15.0, 20.0, 2.4)
    n += screw_path("SchraubenTerrassen", "Muehle", [(29, 5.1, -31), (34.5, 5.2, -28.3), (38.4, 7.6, -30.4), (42.4, 9.9, -32.6)], 3)
    on_ground("Moewe1", EN + "gull_drone.tscn", "Muehle", 38, -36, 0, "circle_height = 6.0\n", dy=0.5)
    on_ground("Moewe2", EN + "gull_drone.tscn", "Muehle", 45, -44, 0, "circle_height = 8.0\n", dy=0.5)
    for i, (x, z) in enumerate([(30, -36), (34, -44), (50, -30)]):
        on_ground(f"Tanne{i}", PR + "tree_pine.tscn", "Muehle", x, z)
    on_ground("TerrassenKiste", G + "breakable_crate.tscn", "Muehle", 52, -38, 30, "amount = 2\n")
    n += 2
    # Sandrutsche von der obersten Terrasse ins Meer
    ax, az, ay, bx, bz, by, w, _k = [r for r in S.ramp_list() if r[7] == "slide"][0]
    L_ = math.hypot(bx - ax, bz - az)
    inst("Rutsche", T + "slide_zone.tscn", "Muehle",
         (ax + bx) / 2, (ay + by) / 2 - 2, (az + bz) / 2, yaw_facing(bx - ax, bz - az), f"size = Vector3({w}, {abs(ay - by) + 6:.1f}, {L_:.1f})\n")
    for i, (x, y, z) in enumerate([(56, 26, -56), (40, 18, -48)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Muehle", x, y, z)
    return n
