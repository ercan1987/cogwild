"""Klapperfels (Hub-Wahrzeichen in der Mitte) mit Wendelpfad, Geysir, Gipfel-Kanone und Gezeitenhöhle."""
from kk2_base import S, H, nodes, group, inst, on_ground, script_node, paths, screw_path, xf
from kk2_res import G, C, K, PR, L, T, PL, LF, PZ, GEAR, SCREW, KEY, HONEY, HIDDEN, vines


def marker(name, parent, x, y, z):
    nodes.append(f'[node name="{name}" type="Marker3D" parent="{parent}"]\ntransform = {xf(x, y, z)}\n')


def build() -> int:
    n = 0
    group("Turm")
    # Wendelpfad: eine Schraube pro Sims
    sp = [(x, t, z) for (x, z, r, t) in S.LEDGES[:S.SPIRAL]]
    n += screw_path("SchraubenWendel", "Turm", sp, S.SPIRAL, 0.7, air=True)
    inst("WendelHonig", HONEY, "Turm", sp[5][0], sp[5][1] + 0.6, sp[5][2])
    # Mittelteil (23): Geysir zum Sims an der Spitze, Kanone zur Klippenkante, Ende der Seilrutsche
    inst("TurmGeysir", T + "geyser.tscn", "Turm", -4.2, 23.0, -14.6, 0, "height = 7.0\noffset = 0.5\n")
    lx, lz, lr, lt = S.LEDGES[S.SPIRAL]
    vines("SpitzenRanken", "Turm", 2.0, -17.0, 180.0, lt, 37.0, 2.6)
    marker("KanonenZielKante", "Turm", 6, 26.4, -63)
    inst("TurmKanone", T + "barrel_cannon.tscn", "Turm", 9.0, 23.0, -20.5, 0, 'target = NodePath("../KanonenZielKante")\nflight_time = 1.9\n')
    # Gipfel (37): Schlüssel, Honig, Kanone zur schwebenden Insel
    inst("GipfelSchluessel", KEY, "Turm", 2.0, 38.0, -18.5)
    inst("GipfelHonig", HONEY, "Turm", 4.0, 37.6, -16.0)
    marker("KanonenZielInsel", "Turm", S.FLOAT[0], S.FLOAT[1] + 0.5, S.FLOAT[2])
    inst("GipfelKanone", T + "barrel_cannon.tscn", "Turm", 1.0, 37.0, -15.0, 0, 'target = NodePath("../KanonenZielInsel")\nflight_time = 2.3\n')
    for i, (x, y, z) in enumerate([(2, 42, -16), (14, 30, -8)]):
        inst(f"Moewe{i}", LF + "gull.tscn", "Turm", x, y, z)
    # Sockel (9): Gezeiten-Schalter über der Höhle
    inst("GezeitenSchalter", PZ + "pound_switch.tscn", "Turm", -6.0, 9.0 + 0.69, -6.5)
    n += screw_path("SchraubenSockel", "Turm", [(12, 9.1, -10), (2, 9.1, -3.5)], 2)
    on_ground("SockelKrug", G + "clay_pot.tscn", "Turm", -8.5, -16)
    # ---------------------------------------------------------------- Gezeitenhöhle
    group("Hoehle")
    cz = (S.CAVE[2] + S.CAVE[3]) / 2
    inst("GezeitenWasser", G + "water/water_volume.tscn", "Hoehle", 2, 1.5, cz, 0, f"size = Vector3({S.CAVE[1] - S.CAVE[0] + 13:.1f}, 6, {S.CAVE[3] - S.CAVE[2] - 0.2:.1f})\n")
    nodes.append(f'[node name="Gezeiten" type="Node3D" parent="Hoehle"]\ntransform = {xf(0, 0, 0)}\nscript = ExtResource("{_res_tide()}")\n'
                 'water = NodePath("../GezeitenWasser")\nlevels = PackedFloat32Array(1.5, -0.4)\nduration = 3.5\n')
    script_node("GezeitenZaehler", "res://src/puzzles/logic_counter.gd", "Hoehle", f'sources = {paths("../../Turm/GezeitenSchalter")}\nreward_target = NodePath("../Gezeiten")\n')
    inst("HoehlenSchluessel", KEY, "Hoehle", -6, 0.9, cz - 1.2)
    inst("Roboter5", G + "windup_robot.tscn", "Hoehle", 8, 2.1, cz, 90)
    n += screw_path("SchraubenHoehle", "Hoehle", [(-13, 0.3, cz), (-2, 0.3, cz + 1.2), (12, 0.3, cz)], 3)
    for i, x in enumerate((S.CAVE[0], S.CAVE[1])):
        inst(f"Rahmen{i}", L + "mine_frame.tscn", "Hoehle", x, S.CAVE_FLOOR, cz, 90, "", 0.86)
    inst("HoehlenKamera", "res://scenes/camera/camera_zone.tscn", "Hoehle", 2, 2.5, cz, 0, f"size = Vector3({S.CAVE[1] - S.CAVE[0]:.1f}, 5, 5)\nuse_yaw = false\npitch_deg = 14.0\ndistance = 5.5\n")
    on_ground("HoehlenSchild", G + "npcs/sign.tscn", "Hoehle", S.CAVE[0] - 6, cz + 4.5, 90, 'dialogue_ids = PackedStringArray("kk_schild_gezeiten")\nrepeat_ids = PackedStringArray("kk_schild_gezeiten")\n')
    return n


def _res_tide():
    from kk2_base import res
    return res("res://src/puzzles/tide_controller.gd", "Script")
