"""Erzeugt scenes/levels/moorprobe.tscn (Meilenstein M0) und scenes/moorprobe/berg_cell.tscn (nachgeladenes Gebiet).
Rätselkette: Schleusen -> Werkstatt/Notiz -> drei Uhren -> Tresor -> Hemmung -> Zielscheibe über dem Gitter -> Kuckucksstumpf (4 Etagen).
Aufruf: python3 tools/levelgen/moorprobe/gen_moorprobe.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import mp_base as B  # noqa: E402
from mp_base import G, M, inst, node, group, paths, floats, ints, strs, screw, screw_line, res, subs, nodes  # noqa: E402
import mp_layout as L  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MOD = "res://assets/models/moorprobe/"
TOON = "res://assets/shaders/toon_kit_material.tres"
GLOW = "res://assets/shaders/glow_material.tres"
C = G + "collectibles/"
HIDDEN = "start_hidden = true\n"
D = L.DECK_Y
SX, SZ = L.STUMP


def yaw_to(ox, oz):
    """Drehung (Grad), mit der die -Z-Vorderseite eines Modells in Richtung (ox, oz) zeigt."""
    return math.degrees(math.atan2(-ox, -oz))


def model(name, glb, parent, x, y, z, ry=0.0, rx=0.0, rz=0.0, s=1.0, mat=TOON, no_fade=False, vis_end=0.0):
    inst(name, MOD + glb + ".glb", parent, x, y, z, ry, rx=rx, rz=rz, s=s)
    p = name if parent == "." else f"{parent}/{name}"
    extra = ("no_fade = true\n" if no_fade else "") + (f"visibility_end = {vis_end}\n" if vis_end else "")
    nodes.append(f'[node name="Mat" type="Node" parent="{p}"]\nscript = ExtResource("{res("res://src/core/material_applier.gd", "Script")}")\n'
                 f'material = ExtResource("{res(mat, "Material")}")\n{extra}')


def polar(r, deg, y):
    a = math.radians(deg)
    return SX + r * math.cos(a), y, SZ + r * math.sin(a)


def environment(fog_begin=60.0, fog_end=210.0):
    subs.append('[sub_resource type="ProceduralSkyMaterial" id="skymat"]\nsky_top_color = Color(0.2, 0.48, 0.95, 1)\n'
                'sky_horizon_color = Color(0.7, 0.88, 1, 1)\nground_bottom_color = Color(0.2, 0.3, 0.25, 1)\nground_horizon_color = Color(0.7, 0.88, 1, 1)\n')
    subs.append('[sub_resource type="Sky" id="sky"]\nsky_material = SubResource("skymat")\n')
    subs.append(f'[sub_resource type="Environment" id="env"]\nbackground_mode = 2\nsky = SubResource("sky")\nambient_light_source = 3\n'
                f'ambient_light_energy = 0.85\nfog_enabled = true\nfog_mode = 1\nfog_light_color = Color(0.7, 0.88, 1, 1)\nfog_density = 0.7\n'
                f'fog_depth_begin = {fog_begin}\nfog_depth_end = {fog_end}\n')
    nodes.append('[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = SubResource("env")\n')
    nodes.append('[node name="Sonne" type="DirectionalLight3D" parent="."]\ntransform = Transform3D(0.8192, 0.4698, -0.329, 0, 0.5736, 0.8192, 0.5736, -0.671, 0.4698, 0, 40, 0)\nlight_energy = 1.1\n')
    node("Zeit", "Node", ".", 'environment = NodePath("../WorldEnvironment")\nsun = NodePath("../Sonne")\n', script="res://src/world/time_environment.gd")


def timed(name, parent, phases, invert=False):
    """Gruppe, die nur zu bestimmten Tageszeiten da ist (Bewohner mit Tagesablauf)."""
    group(name, parent, script="res://src/world/time_visibility.gd", extra=f"phases = {ints(*phases)}\n" + ("invert = true\n" if invert else ""))


def zipline(name, parent, a, b):
    """Seilrutsche von a (Standfläche) nach b (Landefläche) – Höhen sind Oberkanten."""
    inst(name, G + "traversal/zipline.tscn", parent, a[0], a[1] + 2.4, a[2], 0,
         f"end_point = Vector3({b[0] - a[0]:.2f}, {b[1] + 1.9 - a[1] - 2.4:.2f}, {b[2] - a[2]:.2f})\n")


def water(name, parent, x0, x1, z0, z1, y, depth):
    inst(name, G + "water/water_volume.tscn", parent, (x0 + x1) / 2, y, (z0 + z1) / 2, 0, f"size = Vector3({x1 - x0:.2f}, {depth:.2f}, {z1 - z0:.2f})\n")


def moor_water():
    group("Moor")
    x0, x1 = L.BASIN_X[0], L.BASIN_X[1] + L.WALL_T
    za, zc = L.BASIN_Z["A"][0] - L.WALL_T, L.BASIN_Z["C"][1] + L.WALL_T
    lv = L.MOOR_LEVELS[1]
    water("WasserSued", "Moor", L.CLIFF_WEST_X, 58, zc, L.CLIFF_SOUTH_Z, lv, 8)
    water("WasserNord", "Moor", L.CLIFF_WEST_X, 58, L.CLIFF_NORTH_Z, za, lv, 8)
    water("WasserOst", "Moor", x1, 58, za, zc, lv, 8)
    node("Gezeiten", "Node", "Moor", f'targets = {paths("../WasserSued", "../WasserNord", "../WasserOst")}\nlevels = {floats(*L.MOOR_LEVELS)}\n',
         script="res://src/world/tide_follower.gd")
    for i, (x, z, ry) in enumerate(((-20, 24, 20), (22, 14, 140), (-12, -3, 70), (16, -30, 200), (40, 20, 10))):
        model(f"Mangrove{i}", "mangrove", "Moor", x, float(L.ground(x, z)) - 0.2, z, ry, s=1.1, vis_end=120.0)


def village():
    group("Dorf")
    model("Stege", "village", "Dorf", 0, 0, 0)
    inst("Kurbel", M + "clock_crank.tscn", "Dorf", 4.0, D, 37.0, 180)
    einstieg()
    # Uhr 1 (rot, 4 Uhr) im Schlamm nordöstlich vom Dorfplatz
    cx, cz = 16.0, 25.5
    gy = float(L.ground(cx, cz))
    model("UhrRot", "clock_r", "Dorf", cx, gy + 0.08, cz, 180, rx=90)
    model("UhrRotZeiger", "hand", "Dorf", cx, gy + 0.08, cz, 180, rx=90, rz=4 * 30)
    inst("Schlammdeckel", M + "mud_lid.tscn", "Dorf", cx, gy + 0.05, cz)
    # Uhr 2 (grün, 9 Uhr) flach auf dem Dach des Uhrmacherhauses
    ux, uz = L.UHRMACHER
    model("UhrGruen", "clock_g", "Dorf", ux, L.UHRMACHER_ROOF + 0.06, uz, 180, rx=90)
    model("UhrGruenZeiger", "hand", "Dorf", ux, L.UHRMACHER_ROOF + 0.06, uz, 180, rx=90, rz=9 * 30)
    # Uhr 3 (blau, 2 Uhr) an der Westwand der Hütte; Zeiger aus Glühholz nur nachts sichtbar
    model("UhrBlau", "clock_b", "Dorf", -7.15, D + 2.0, 42.0, 90)
    group("NachtZeiger", "Dorf", script="res://src/world/time_visibility.gd", extra=f"phases = {ints(3)}\n")
    model("Zeiger", "hand_glow", "Dorf/NachtZeiger", -7.2, D + 2.0, 42.0, 90, rz=2 * 30, mat=GLOW)
    for (x, z) in ((-10, 31), (-4, 35), (2, 39), (8, 31), (12, 43), (-12, 44)):
        screw("Dorf", x, D, z)
    timed("Nachtleben", "Dorf", [3])
    inst("Motte", M + "npc_motte.tscn", "Dorf/Nachtleben", -10.0, D, 39.5, 135,
         f'dialogue_ids = {strs("motte_1", "motte_2", "motte_3")}\nrepeat_ids = {strs("motte_wieder")}\n')
    for i, (x, z) in enumerate(((-13.4, 33), (13.4, 40), (-2, 45.4))):
        inst(f"Frosch{i}", G + "life/frog.tscn", "Dorf/Nachtleben", x, D, z)
    timed("Tagleben", "Dorf", [3], invert=True)
    for i, (x, z) in enumerate(((-6, 36), (6, 44))):
        inst(f"Falter{i}", G + "life/butterfly.tscn", "Dorf/Tagleben", x, D + 1.5, z)
    model("Flutmarke", "tide_gauge", "Dorf", 15.5, L.MOOR_FLOOR, 31.0)


def einstieg():
    """Abholen und Einleiten: Dorf-Kurbel -> erste Ebbe -> Schlammpfad mit Schraubenspur -> Ausguck mit
    Einstiegs-Zahnrad, Übungs-Zielscheibe und Seil Richtung Becken."""
    node("ErsteEbbe", "Node3D", "Dorf", "phase = 0\n", 4.0, D, 37.0, script="res://src/puzzles/phase_reached.gd")
    tip("TippKurbel", "Dorf", "tip_kurbel", 4.0, D, 37.0, 3.5, until="../ErsteEbbe")
    for (x, z) in ((2.0, 41.0), (7.0, 40.0), (10.0, 41.5), (12.6, 42.8)):   # Spur vom Start über die Kurbel zur Kante
        screw("Dorf", x, D, z)
    pts = L.MUD_PATH
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        for k in range(2):
            f = (k + 0.5) / 2
            screw("Dorf", x0 + (x1 - x0) * f, L.MUD_TOP, z0 + (z1 - z0) * f)
    a0x, a0z, a0top = L.AUSGUCK[0]
    inst("AusguckRanken", G + "traversal/vine_wall.tscn", "Dorf", a0x - 1.35, L.MUD_TOP - 0.6, a0z, yaw_to(-1, 0),
         f"height = {a0top - L.MUD_TOP + 0.6:.1f}\nwidth = 1.6\nair_grab = true\n")
    tip("TippRanken", "Dorf", "tip_ranken", a0x - 2.4, L.MUD_TOP, a0z, 2.5)
    tip("TippFlattern", "Dorf", "tip_flattern", a0x, a0top, a0z, 1.8)
    inst("PlatzAusstieg", G + "traversal/vine_wall.tscn", "Dorf", 14.05, L.MOOR_FLOOR, 44.5, yaw_to(1, 0),
         f"height = {D - L.MOOR_FLOOR:.1f}\nwidth = 1.4\nair_grab = true\n")
    for (x, z, top) in L.AUSGUCK[1:-1]:
        screw("Dorf", x, top, z)
    tx, tz, ttop = L.AUSGUCK[-1]
    inst("ZahnradAusguck", C + "gear.tscn", "Dorf", tx + 0.2, ttop + 1.2, tz + 0.2, 0, f'quip_ids = {strs("quip_ausguck")}\n')
    node("ErreichtAusguck", "Node3D", "Dorf", "radius = 1.8\nheight = 1.6\n", tx, ttop, tz, script="res://src/puzzles/reach_marker.gd")
    # Übungs-Zielscheibe: frei, ohne Druck; Treffer lässt Honig auf dem Ausguck erscheinen
    dx, dz = L.DORF_TARGET
    inst("UebungsScheibe", G + "puzzles/hit_target.tscn", "Dorf", dx, 6.2, dz, yaw_to(tx - dx, tz - dz), 'accepts = PackedStringArray("nut")\n')
    group("ScheibenLohn", "Dorf", script="res://src/gameplay/reveal.gd")
    inst("Honig", C + "honey_pot.tscn", "Dorf/ScheibenLohn", tx + 0.6, ttop + 0.1, tz + 0.6)
    node("ScheibenSchnur", "Node3D", "Dorf", f'sources = {paths("../UebungsScheibe")}\nrequired_count = 1\nreward_target = NodePath("../ScheibenLohn")\n',
         script="res://src/puzzles/logic_counter.gd")
    tip("TippZielen", "Dorf", "tip_zielen", tx, ttop, tz, 2.2, after="../ErreichtAusguck")
    zipline("AusguckSeil", "Dorf", (tx - 0.9, ttop, tz - 0.9), (-6.0, D, 10.0))


def tip(name, parent, tip_id, x, y, z, radius, after="", until=""):
    extra = f'tip_id = "{tip_id}"\nradius = {radius}\n'
    extra += f'after = NodePath("{after}")\n' if after else ""
    extra += f'until = NodePath("{until}")\n' if until else ""
    node(name, "Node3D", parent, extra, x, y, z, script="res://src/ui/context_tip.gd")


def basins():
    group("Becken")
    model("Ruinen", "basins", "Becken", 0, 0, 0)
    bx = (L.BASIN_X[0] + L.BASIN_X[1]) / 2
    w, depth = L.BASIN_X[1] - L.BASIN_X[0], L.BASIN_FULL_Y - L.BASIN_FLOOR + 0.5
    for n, (z0, z1) in L.BASIN_Z.items():
        zc = (z0 + z1) / 2
        group(f"Becken{n}", "Becken", bx, 0, zc, "res://src/puzzles/water_basin.gd", f"full_y = {L.BASIN_FULL_Y}\nempty_y = {L.BASIN_FLOOR - 1.2}\n")
        inst("Water", G + "water/water_volume.tscn", f"Becken/Becken{n}", 0, L.BASIN_FULL_Y, 0, 0, f"size = Vector3({w:.2f}, {depth:.2f}, {z1 - z0:.2f})\n")
        inst(f"Ranken{n}", G + "traversal/vine_wall.tscn", "Becken", L.BASIN_X[1] - 0.4, L.BASIN_FLOOR, zc + 2.0, 90,
             f"height = {L.BASIN_RIM - L.BASIN_FLOOR:.2f}\nwidth = 3.0\n")
        for k in range(3):
            screw("Becken", bx - 2.5 + k * 2.0, L.BASIN_FLOOR, zc - 1.5)
    rim = L.BASIN_RIM + 0.16
    zab, zbc = L.BASIN_Z["B"][0] - L.WALL_T / 2, L.BASIN_Z["C"][0] - L.WALL_T / 2
    inst("PumpeA", M + "pump.tscn", "Becken", bx + 2.0, rim, zab, 0, 'source = NodePath("../BeckenA")\ntarget = NodePath("../BeckenB")\n')
    inst("PumpeB", M + "pump.tscn", "Becken", bx + 2.0, rim, zbc, 0, 'source = NodePath("../BeckenB")\ntarget = NodePath("../BeckenC")\n')
    inst("PumpeC", M + "pump.tscn", "Becken", L.BASIN_X[1] + L.WALL_T / 2, rim, -5.0, 90, 'source = NodePath("../BeckenC")\nmoor_phase = 0\n')
    inst("Schleuse", M + "lever.tscn", "Becken", -41.5, rim, L.BASIN_Z["C"][1] + L.WALL_T / 2, 0,
         f'need_empty = {paths("../BeckenA", "../BeckenB", "../BeckenC")}\nneed_phase = 2\nfail_basin_id = "schleuse_becken_voll"\n'
         f'fail_phase_id = "schleuse_kein_druck"\nreward_targets = {paths("../Tor", "../ZahnradSchleuse")}\n')
    inst("Tor", M + "gate.tscn", "Becken", L.GATE_X, L.BASIN_FLOOR, -5.0, 0, "showcase = 3.0\n")
    inst("ZahnradSchleuse", C + "gear.tscn", "Becken", bx, L.BASIN_FLOOR + 1.2, -5.0, 0, HIDDEN + f'quip_ids = {strs("quip_schleuse")}\n')
    model("Flutmarke", "tide_gauge", "Becken", -32.0, L.MOOR_FLOOR, 8.0)
    inst("Schleusenschild", M + "sign.tscn", "Becken", -30.0, D, 11.6, 180,
         f'dialogue_ids = {strs("schleuse_schild_1", "schleuse_schild_2", "schleuse_schild_3")}\n')
    inst("Kurbel", M + "clock_crank.tscn", "Becken", -27.0, D, 9.6, 0)
    # Belohnung für das erste Becken: Truhe am Grund von C (erst trocken gut zu erreichen)
    inst("Truhe", G + "puzzles/treasure_chest.tscn", "Becken", -37.2, L.BASIN_FLOOR, -1.8, 180, 'reward = NodePath("../TruheInhalt")\n')
    group("TruheInhalt", "Becken", script="res://src/gameplay/reveal.gd")
    for k in range(3):
        screw("Becken/TruheInhalt", -38.6 + k * 1.2, L.BASIN_FLOOR, -3.4)
    tip("TippTruhe", "Becken", "tip_truhe", -37.2, L.BASIN_FLOOR, -1.8, 3.0)
    for i, x in enumerate((-18.0, -26.0)):   # Kisten auf dem langen Steg zu den Becken
        inst(f"Kiste{i}", G + "breakable_crate.tscn", "Becken", x, D, 10.0, i * 25, f'contents = ExtResource("{res(C + "honey_pot.tscn", "PackedScene")}")\nkind = &"honey"\namount = 1\n')


def werkstatt():
    group("Werkstatt")
    (wx0, wy, wz0), (wx1, _wy1, wz1) = L.WERKSTATT
    inst("Tresor", M + "tresor.tscn", "Werkstatt", wx0 + 1.1, wy, -5.0, -90,
         f'code = {ints(4, 9, 2)}\nreward_targets = {paths("Door", "../ZahnradTresor", "../Hemmung")}\n')
    inst("Hemmung", M + "hemmung.tscn", "Werkstatt", wx0 + 3.2, wy, -6.2, 0, HIDDEN)
    inst("ZahnradTresor", C + "gear.tscn", "Werkstatt", wx0 + 3.2, wy + 1.0, -3.2, 0, HIDDEN + f'quip_ids = {strs("quip_tresor_1", "quip_tresor_2")}\n')
    inst("Notiz", M + "sign.tscn", "Werkstatt", wx1 - 2.5, wy, wz0 + 0.4, 180,
         f'dialogue_ids = {strs("notiz_1", "notiz_2", "notiz_3", "notiz_4", "notiz_5")}\n')
    (rx0, rz0), (rx1, rz1) = L.RAMP
    for z in (4.0, 10.0, 16.0, 22.0):
        screw("Werkstatt", (rx0 + rx1) / 2, L.BASIN_FLOOR + (D - L.BASIN_FLOOR) * (z - rz0) / (rz1 - rz0), z)
    ez = (L.EXIT[0][1] + L.EXIT[1][1]) / 2
    inst("Ausgang", M + "exit_door.tscn", "Werkstatt", L.EXIT_DOOR_X, D, ez)
    inst("Riegel", M + "lever.tscn", "Werkstatt", L.EXIT_DOOR_X - 2.6, D, ez - 1.2, 90, f'reward_targets = {paths("../Ausgang")}\n')


def climb():
    group("Kletterweg")
    for i in (1, 3, 5):
        x, top, z = L.LEDGES[i]
        screw("Kletterweg", x - 1.2, top, z)
    ax0, ax1, az, atop = L.ARCH
    screw_line("Kletterweg", (ax0 + 6, atop, az), (ax1 - 4, atop, az), 4)
    px, pz, _pr, ptop = L.PILLAR
    screw("Kletterweg", px, ptop, pz - 2.0)
    screw("Kletterweg", px + 1.5, ptop, pz + 1.5)
    model("Laterne", "lantern", "Kletterweg", px + 1.6, ptop, pz - 1.4)
    zipline("NadelSeil", "Kletterweg", (px - 0.8, ptop, pz + 0.6), (-6.0, D, 33.0))
    inst("Moewe", G + "enemies/gull_drone.tscn", "Kletterweg", (ax0 + ax1) / 2, atop + 0.5, az, 0, "circle_radius = 6.0\ncircle_height = 5.0\nswoop_depth = 4.0\n")
    for k in range(3):   # Ebbe-Grotte in der Ostklippe
        screw("Kletterweg", 47.0 + k * 1.6, -2.6, 6.0)


def stump():
    group("Stumpf")
    # Uhrwerk: drehende Wendeltreppe aus drei Armen (je 35° versetzt), läuft erst mit eingesetzter Hemmung
    arms = []
    for i, (y, ry) in enumerate(zip(L.ARMS_Y, (-135.0, -100.0, -65.0))):
        inst(f"Arm{i + 1}", M + "rot_arm.tscn", "Stumpf", SX, y, SZ, ry)
        arms.append(f"../Arm{i + 1}")
    model("Achse", "axle", "Stumpf", SX, L.F3_Y, SZ)
    # Leitpunkt: große Uhr außen am Stumpf, Blick zum Dorf; ihr Zeiger steht, bis das Uhrwerk läuft
    ux, uz = SX - 0.48 * 7.6, SZ + 0.88 * 7.6
    uyaw = yaw_to(-0.48, 0.88)
    model("StumpfUhr", "clock_big", "Stumpf", ux, 22.0, uz, uyaw, s=4.5)
    node("StumpfZeiger", "AnimatableBody3D", "Stumpf", "axis = Vector3(0, 0, 1)\ndegrees_per_second = 0.0\n", ux, 22.0, uz,
         script="res://src/gameplay/rotator.gd", ry=uyaw)
    model("Zeiger", "hand", "Stumpf/StumpfZeiger", 0, 0, -0.05, 0, rz=-120, s=4.5)
    arms.append("../StumpfZeiger")
    node("Uhrwerk", "Node", "Stumpf", f"rotators = {paths(*arms)}\nspeeds = {floats(20.0, 20.0, 20.0, -45.0)}\nshowcase_target = NodePath(\"../Arm2\")\n",
         script="res://src/puzzles/mechanism.gd")
    # Kammer mit Halterung hinter dem Gitter. Der Riegel innen hängt an einer Zugschnur zur Zielscheibe
    # über dem Gitter: mit dem Muttern-Spucker (Ego-Blick) treffen, dann hebt sich das Gitter.
    inst("Gitter", M + "grille.tscn", "Stumpf", L.GRILLE_X, L.STUMP_FLOOR, SZ)
    inst("Halterung", M + "socket.tscn", "Stumpf", 38.9, L.STUMP_FLOOR + 1.4, SZ, 90, f'reward_targets = {paths("../Uhrwerk")}\n')
    inst("Riegel", M + "latch.tscn", "Stumpf", 39.0, L.STUMP_FLOOR, SZ + 1.1, 90, f'reward_targets = {paths("../Gitter")}\n')
    inst("Zielscheibe", G + "puzzles/hit_target.tscn", "Stumpf", L.GRILLE_X - 0.1, L.NICHE[1][1] + 0.4, SZ, -90, 'accepts = PackedStringArray("nut")\n')
    node("Zugschnur", "Node3D", "Stumpf", f'sources = {paths("../Zielscheibe")}\nrequired_count = 1\nreward_target = NodePath("../Riegel")\nreward_method = &"complete"\n',
         script="res://src/puzzles/logic_counter.gd")
    for k in range(3):
        screw("Stumpf", 38.6, L.STUMP_FLOOR + 0.05, SZ - 1.0 + k * 1.0)
    # Messingröhre: zu eng für Rusty – Pip lernt das Schlüpfen erst in Welt 3 bei Mira
    model("Roehre", "duct", "Stumpf", L.DUCT[0][0], L.STUMP_FLOOR, SZ)
    inst("RoehrenSchild", M + "sign.tscn", "Stumpf", L.DUCT[1][0] + 2.6, L.STUMP_FLOOR, SZ + 2.0, -90,
         f'dialogue_ids = {strs("roehre_schild_1", "roehre_schild_2")}\n')
    # Wasser im Stumpf: steigt bei Flut bis zur ersten Etage
    inst("Wasser", G + "water/water_volume.tscn", "Stumpf", SX, L.STUMP_WATER[1], SZ, 0, "size = Vector3(7.8, 13.0, 7.8)\n")
    node("Gezeiten", "Node", "Stumpf", f'targets = {paths("../Wasser")}\nlevels = {floats(*L.STUMP_WATER)}\n', script="res://src/world/tide_follower.gd")
    # Leuchtpilze (nur nachts) von Etage 2 zu Etage 3
    group("Pilze", "Stumpf", script="res://src/world/time_visibility.gd", extra=f"phases = {ints(3)}\n")
    for i, (deg, top) in enumerate(L.FUNGUS):
        x, y, z = polar(4.5, deg, top - 0.25)
        inst(f"Pilz{i}", M + "fungus_fading.tscn", "Stumpf/Pilze", x, y, z)
    # Abkürzungen, die man sich verdient: nach dem ersten Aufstieg bleiben Ranken bzw. Pilze für immer
    group("RankenAbkuerzung", "Stumpf", script="res://src/gameplay/reveal.gd")
    rx, _, rz = polar(5.25, 150.0, 0)
    inst("Ranken", G + "traversal/vine_wall.tscn", "Stumpf/RankenAbkuerzung", rx, L.STUMP_FLOOR, rz, yaw_to(SX - rx, SZ - rz),
         f"height = {L.F2_Y - L.STUMP_FLOOR:.1f}\nwidth = 2.2\n")
    group("PilzbrueckeDauer", "Stumpf", script="res://src/gameplay/reveal.gd")
    for i, (deg, top) in enumerate(L.FUNGUS):
        x, y, z = polar(4.5, deg, top - 0.25)
        inst(f"Pilz{i}", M + "fungus.tscn", "Stumpf/PilzbrueckeDauer", x, y, z)
    fx, _, fz = polar(5.5, 205.0, 0)
    model("Flutmarke", "flood_mark", "Stumpf", fx, L.STUMP_WATER[2], fz, yaw_to(SX - fx, SZ - fz))
    # Zeiger-Kurbeln auf drei Etagen
    for name, (deg, y, r) in (("KurbelUnten", (200.0, L.STUMP_FLOOR, 4.4)), ("KurbelMitte", (90.0, L.F2_Y, 4.4)), ("KurbelOben", (60.0, L.F4_Y, 5.4))):
        x, _, z = polar(r, deg, y)
        inst(name, M + "clock_crank.tscn", "Stumpf", x, y, z, yaw_to(SX - x, SZ - z))
    # Kuckuckstür und Balkon
    group("Kuckuck", "Stumpf")
    inst("Door", M + "cuckoo_door.tscn", "Stumpf/Kuckuck", SX, L.F4_Y, SZ + 6.3, 0, 'mechanism = NodePath("../../Uhrwerk")\n')
    model("Bird", "cuckoo_bird", "Stumpf/Kuckuck", SX, L.F4_Y + 1.0, SZ + 5.2, 180)
    inst("ZahnradKuckuck", C + "gear.tscn", "Stumpf", SX, L.F4_Y + 1.0, SZ + 8.6, 0, f'quip_ids = {strs("quip_kuckuck_1", "quip_kuckuck_2")}\n')
    f3x, f3y, f3z = polar(5.4, 285.0, L.F3_Y)
    node("Fangnetz", "Node3D", "Stumpf", f'size = Vector3(10, 3, 10)\nback_to = Vector3({f3x - SX:.2f}, {f3y + 0.3 - 16.0:.2f}, {f3z - SZ:.2f})\n'
         f'after = NodePath("../ErreichtF3")\nmin_peak_y = {L.F3_Y + 1.0}\n', SX, 16.0, SZ, script="res://src/gameplay/fall_catcher.gd")
    for i, z in enumerate((28.0, 12.0, -3.0)):   # Kisten auf dem langen Tragweg
        inst(f"Kiste{i}", G + "breakable_crate.tscn", "Stumpf", 29.6, D, z, i * 20, f'contents = ExtResource("{res(C + "honey_pot.tscn", "PackedScene")}")\nkind = &"honey"\namount = 1\n')
    zipline("BalkonSeil", "Stumpf", (SX, L.F4_Y, SZ + 9.4), (12.5, D, 38.0))
    model("Flutmarke", "tide_gauge", "Stumpf", 27.0, L.MOOR_FLOOR, -5.0)
    for i, z in enumerate((22.0, 6.0)):   # Käfer auf dem Tragweg: mit der Hemmung über dem Kopf kann Rusty nicht hauen
        inst(f"Kaefer{i}", G + "enemies/rust_beetle.tscn", "Stumpf", 30.1, D + 0.1, z, 0, "wander_radius = 3.0\nleash = 8.0\n")
    for (deg, y) in ((60, L.F2_Y), (90, L.F2_Y), (120, L.F2_Y), (250, L.F3_Y), (290, L.F3_Y), (70, L.F4_Y), (110, L.F4_Y)):
        x, _, z = polar(5.0 if y < L.F3_Y else 5.5, deg, y)
        screw("Stumpf", x, y, z)
    for name, (deg, y, r) in (("ErreichtF2", (90.0, L.F2_Y, 4.7)), ("ErreichtF3", (285.0, L.F3_Y, 5.4)), ("ErreichtBalkon", (90.0, L.F4_Y, 8.4))):
        x, _, z = polar(r, deg, y)
        reward = {"ErreichtF2": paths("../RankenAbkuerzung"), "ErreichtF3": paths("../PilzbrueckeDauer")}.get(name)
        node(name, "Node3D", "Stumpf", "radius = 3.0\nheight = 1.6\n" + (f"reward_targets = {reward}\n" if reward else ""), x, y, z,
             script="res://src/puzzles/reach_marker.gd")
    inst("Innenkamera", "res://scenes/camera/camera_zone.tscn", "Stumpf", SX, (L.STUMP_FLOOR + L.STUMP_TOP) / 2, SZ, 0,
         f"size = Vector3({2 * L.STUMP_R_IN:.1f}, {L.STUMP_TOP - L.STUMP_FLOOR:.1f}, {2 * L.STUMP_R_IN:.1f})\nuse_yaw = false\npitch_deg = 32.0\ndistance = 6.0\n")


def north():
    group("Nordweg")
    fx, fz = L.FISHER_ISLAND
    timed("Morgens", "Nordweg", [0])
    inst("Quak", M + "npc_quak.tscn", "Nordweg/Morgens", fx - 2.5, D, fz + 1.0, 200,
         f'dialogue_ids = {strs("quak_1", "quak_2", "quak_3")}\nrepeat_ids = {strs("quak_wieder")}\n')
    for i, (x, z) in enumerate(L.CRUMBLE_PLANKS):
        inst(f"Broeckel{i}", G + "platforms/crumble_slab.tscn", "Nordweg", x, D, z)
    for (x, z) in ((0.0, 2.0), (0.0, -5.2), (3.0, -13.0), (9.0, -11.0), (15.5, -16.0), (15.5, -28.0), (15.5, -40.4), (6.0, -47.0)):
        screw("Nordweg", x, D, z)
    node("BergZiel", "Node3D", "Nordweg", "", 0.0, D, -51.0)
    inst("Moewe", G + "enemies/gull_drone.tscn", "Nordweg", fx, D + 0.5, fz, 0, "circle_radius = 3.5\ncircle_height = 5.0\nswoop_depth = 4.0\n")
    # Ausstiege: wer ins Moor fällt, springt aus dem Wasser an die Ranken und klettert zurück auf den Steg
    for i, (x, z, ox, oz) in enumerate(((-1.2, 18.0, -1, 0), (1.2, 2.0, 1, 0), (-5.0, -10.0, -1, 0), (13.0, -16.0, -1, 0), (16.7, -28.0, 1, 0), (18.0, -47.0, 1, 0))):
        inst(f"Ausstieg{i}", G + "traversal/vine_wall.tscn", "Nordweg", x + ox * 0.05, L.MOOR_FLOOR, z + oz * 0.05, yaw_to(ox, oz),
             f"height = {D - L.MOOR_FLOOR:.1f}\nwidth = 1.4\nair_grab = true\n")
    group("Tunnel")
    (nx0, ny0, nz0), (nx1, _ny1, nz1) = L.TUNNEL_NICHE
    inst("Fels", G + "puzzles/breakable_rock.tscn", "Tunnel", L.TUNNEL[1][0] + 0.3, ny0, (nz0 + nz1) / 2)
    for k in range(3):
        screw("Tunnel", nx1 - 0.8 - k * 0.0, ny0, nz0 + 0.4 + k * 0.5)
    for i, z in enumerate((-62.0, -88.0)):
        inst(f"Kaefer{i}", G + "enemies/rust_beetle.tscn", "Tunnel", 0.0, D + 0.1, z, 0, "wander_radius = 2.0\nleash = 6.0\n")
    for i, z in enumerate((-58.0, -70.0, -82.0, -94.0)):
        inst(f"Leuchtpilz{i}", M + "fungus.tscn", "Tunnel", -2.0 if i % 2 else 2.0, D + 0.1, z, 0, "", s=0.5)


def chain():
    steps = ["Dorf/ErsteEbbe", "Dorf/ErreichtAusguck", "Becken/PumpeC", "Becken/BeckenB", "Becken/BeckenA", "Becken/Schleuse",
             "Werkstatt/Notiz", "Dorf/Schlammdeckel", "Werkstatt/Tresor", "Stumpf/Riegel", "Stumpf/Halterung",
             "Stumpf/ErreichtF2", "Stumpf/ErreichtF3", "Stumpf/ErreichtBalkon"]
    node("Raetselkette", "Node", ".", f'steps = {paths(*["../" + s for s in steps])}\nhint_prefix = "hint_moor_"\n', script="res://src/puzzles/puzzle_chain.gd")
    # Was Kamera und „!“ je Schritt zeigen; "-" = nichts (Such-Schritte sollen Entdeckungen bleiben)
    looks = ["Dorf/Kurbel", "Dorf/ErreichtAusguck", "Becken/Schleusenschild", "Becken/PumpeB", "Becken/PumpeA", "Becken/Schleuse",
             "Werkstatt/Notiz", "-", "Werkstatt/Tresor", "Stumpf/Zielscheibe", "Stumpf/Halterung", "", "", "Stumpf/Kuckuck/Door"]
    node("Wegweiser", "Node", "Raetselkette", f'look_targets = {paths(*[("../" + t) if t else "" for t in looks])}\n'
         'final_target = NodePath("../Nordweg/BergZiel")\nfinal_id = "weiter_moor_ende"\n', script="res://src/puzzles/chain_guide.gd")
    node("TippTaste", "Node", ".", "", script="res://src/ui/hint_button.gd")
    node("Einstiegsflug", "Node3D", ".", "points = PackedVector3Array(6, 30, 72, 14, 26, 8, 22, 15, 58, 2, 7.5, 50)\n"
         "looks = PackedVector3Array(32, 18, -18, 32, 22, -18, 23, 8, 42, 6, 4, 38)\n"
         f'dialogue_ids = {strs("intro_1", "intro_2", "intro_3")}\n', script="res://src/camera/camera_flight.gd")


def mountain_link():
    group("Fernsicht")
    model("Berg", "berg_far", "Fernsicht", 0, 0, 0, no_fade=True)
    node("BergZelle", "Node3D", ".", f'cell_scene = "res://scenes/moorprobe/berg_cell.tscn"\ncenter = Vector3({L.MOUNTAIN[0]}, 0, {L.MOUNTAIN[1]})\n'
         'load_radius = 85.0\nunload_radius = 110.0\nfar_view = NodePath("../Fernsicht")\n', script="res://src/world/region_streamer.gd")


def borders(parent, x0, x1, z0, z1, y0=-12.0, h=80.0, gap=None):
    """Unsichtbare Wände um die Zelle (gap: (z von, z bis) offen lassen an der Nordseite für den Tunnel)."""
    sid = "wall" + "".join(ch for ch in parent if ch.isalnum())
    subs.append(f'[sub_resource type="BoxShape3D" id="{sid}x"]\nsize = Vector3(2, {h}, {z1 - z0})\n')
    subs.append(f'[sub_resource type="BoxShape3D" id="{sid}z"]\nsize = Vector3({x1 - x0}, {h}, 2)\n')
    nodes.append(f'[node name="Grenze" type="StaticBody3D" parent="{parent}"]\n')
    for i, (x, z, s) in enumerate(((x0, (z0 + z1) / 2, "x"), (x1, (z0 + z1) / 2, "x"), ((x0 + x1) / 2, z1, "z"))):
        nodes.append(f'[node name="W{i}" type="CollisionShape3D" parent="{parent}/Grenze"]\ntransform = {B.xf(x, y0 + h / 2, z)}\nshape = SubResource("{sid}{s}")\n')


def player_and_ui():
    nodes.append(f'[node name="Player" parent="." instance=ExtResource("{res("res://scenes/player/player.tscn")}")]\ntransform = {B.xf(0, D + 0.2, 43.5, 73.0)}\n')
    nodes.append(f'[node name="CameraRig" parent="." instance=ExtResource("{res("res://scenes/camera/camera_rig.tscn")}")]\ntarget_path = NodePath("../Player")\n')
    for n, p in (("Hud", "hud"), ("DialogueBox", "dialogue_box"), ("DebugOverlay", "debug_overlay")):
        nodes.append(f'[node name="{n}" parent="." instance=ExtResource("{res(f"res://scenes/ui/{p}.tscn")}")]\n' + ("visible = false\n" if n == "DebugOverlay" else ""))


def build_moor():
    B.reset()
    B.SCREWS.clear()
    environment()
    model("Terrain", "moor_terrain", ".", 0, 0, 0, no_fade=True)
    moor_water()
    village()
    basins()
    werkstatt()
    climb()
    stump()
    north()
    chain()
    mountain_link()
    borders(".", -60.0, 58.0, -100.0, 58.0)
    n_moor = len(B.SCREWS)
    berg_screws = 10
    node("LevelInfo", "Node", ".", f'world_id = &"moorprobe"\ntotals = {{"gear": 4, "screw": {n_moor + berg_screws}, "clock_key": 1}}\n'
         f'extra = {{"screw": {berg_screws}, "clock_key": 1}}\ntest_abilities = {strs("ram_fist")}\nmusic = "music_hub"\n', script="res://src/core/level_info.gd")
    player_and_ui()
    B.write(os.path.join(ROOT, "scenes", "levels", "moorprobe.tscn"), '[node name="Moorprobe" type="Node3D"]\n')
    print("Moorprobe: Knoten", len(nodes), "Schrauben", n_moor, "+ Berg", berg_screws)
    return berg_screws


def build_berg(n_screws):
    B.reset()
    model("Terrain", "berg_terrain", ".", 0, 0, 0, no_fade=True)
    cx, cz = L.MOUNTAIN
    inst("Teich", G + "water/water_volume.tscn", ".", cx + 8.0, D - 0.4, cz - 5.0, 0, "size = Vector3(13, 4, 13)\n")
    inst("Aufwind", G + "traversal/updraft.tscn", ".", cx, 44.0, cz, 0, "size = Vector3(6, 12, 6)\nlift = 8.5\n")
    inst("Schild", M + "sign.tscn", ".", 3.2, D, cz + L.CAVE_R - 4.0, 180, f'dialogue_ids = {strs("berg_schild_1")}\n')
    turns = (L.SPIRAL_Y1 - L.SPIRAL_Y0) / L.SPIRAL_PITCH
    for k in range(n_screws):
        prog = (k + 0.5) / n_screws * turns * 360.0
        if prog % 70.0 < 9.0:
            prog += 10.0
        y = L.SPIRAL_Y0 + prog / 360.0 * L.SPIRAL_PITCH
        r = L.cave_radius(y) - 1.6
        a = math.radians(90.0 - prog % 360.0)
        B.screw(".", cx + r * math.cos(a), y, cz + r * math.sin(a))
    inst("Schluessel", C + "clock_key.tscn", ".", cx + 7.0, 52.2, cz)
    zipline("GipfelSeil", ".", (cx, 51.4, cz + 6.5), (0.0, 22.6, -57.0))
    lo, hi = L.MOUNTAIN_BOUNDS
    subs.append('[sub_resource type="BoxShape3D" id="bx"]\nsize = Vector3(2, 90, 94)\n')
    subs.append('[sub_resource type="BoxShape3D" id="bz"]\nsize = Vector3(94, 90, 2)\n')
    nodes.append('[node name="Grenze" type="StaticBody3D" parent="."]\n')
    for i, (x, z, s) in enumerate(((lo[0], -146.0, "x"), (hi[0], -146.0, "x"), (0.0, lo[2], "z"))):
        nodes.append(f'[node name="W{i}" type="CollisionShape3D" parent="Grenze"]\ntransform = {B.xf(x, 40, z)}\nshape = SubResource("b{s}")\n')
    inst("Hoehlenkamera", "res://scenes/camera/camera_zone.tscn", ".", cx, 22.0, cz, 0,
         f"size = Vector3({2 * L.CAVE_R - 4:.1f}, 40, {2 * L.CAVE_R - 4:.1f})\nuse_yaw = false\npitch_deg = 22.0\ndistance = 10.0\n")
    B.write(os.path.join(ROOT, "scenes", "moorprobe", "berg_cell.tscn"), '[node name="BergZelle" type="Node3D"]\n')
    print("Berg: Knoten", len(nodes))


build_berg(build_moor())
