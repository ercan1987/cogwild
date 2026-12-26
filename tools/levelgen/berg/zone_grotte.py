"""Zone 1, Teil B: Gezeitengrotte hinter dem untersten Wasserfall und Kapitän Rostzange auf seinem Riff (Klapperklippen 3.0, K2).
Die Grotte hat zwei Zustände: Ebbe (trockener Felsboden, zu Fuß) und Flut (Schwimmen zu den Simsen, Tauchen ins Schmugglerlager).
Eine Kurbel am Eingangssims lässt die Flut steigen, solange sie abläuft. Orte: tools/blender/berg/berg_grotte.py."""
import math

from kk2_base import group, inst, nodes, res, script_node, subs, xf, paths
import berg_grotte as GR
import berg_orte as O
import berg_weg as W

G = "res://scenes/gameplay/"
C, T, PZ, EN = G + "collectibles/", G + "traversal/", G + "puzzles/", G + "enemies/"
GEAR, SCREW, KEY, OIL, HONEY = C + "gear.tscn", C + "screw.tscn", C + "clock_key.tscn", C + "oil_can.tscn", C + "honey_pot.tscn"
SIGN, HIDDEN, Z, R = G + "npcs/sign.tscn", "start_hidden = true\n", "Grotte", "Riff"      # Z: alles in der Grotte, R: Riff und Strand davor
L = "GrottenLicht"                                         # Laternenlicht (PC): schon vom Tor aus zu sehen
B, S = GR.BODEN, GR.SIMS
PRUEF = {}                                                 # Orte für den Stationstest (tools/tests/berg_grotte_check.gd)


def schild(name, x, y, z, yaw, text, wo=Z):
    inst(name, SIGN, wo, x, y, z, yaw, f'dialogue_ids = PackedStringArray("{text}")\nrepeat_ids = PackedStringArray("{text}")\n')


def zu(von, nach):
    """Blickrichtung in Grad für ein Ding am Ort von, das zum Ort nach schauen soll (vorwärts = -z)."""
    return math.degrees(math.atan2(-(nach[0] - von[0]), -(nach[1] - von[1])))


def eingang():
    """Schild am Strand, Schrauben den Gang hinauf, oben die Gezeiten-Kurbel und das Wasser der Grotte."""
    o = GR.orte()
    (ux, uz), (vx, vz) = GR.achse()
    mx, _my, mz = GR.gangpunkt(0.0)
    sx, sz = mx - ux * 6.0 + vx * 6.5, mz - uz * 6.0 + vz * 6.5
    schild("GrottenSchild", sx, float(W.hoehe(sx, sz)), sz, zu((sx, sz), (sx - ux, sz - uz)), "kb_schild_grotte", R)
    for k, t in enumerate((-0.36, -0.16, 0.04, 0.22)):      # Schraubenspur über den Plankenweg zum Tor (draußen: immer sichtbar)
        x, y, z = GR.gangpunkt(t)
        inst(f"SchraubeTor{k}", SCREW, R, x, max(float(W.hoehe(x, z)), y) + 1.15, z)
    gang = [GR.gangpunkt(t) for t in (0.40, 0.52, 0.64, 0.76)]
    for k, (x, y, z) in enumerate(gang):                    # im Gang, aber vom Tor aus zu sehen: deshalb nicht in der Gruppe der Grotte
        inst(f"SchraubeGang{k}", SCREW, R, x, y + 0.9, z)
    # Von weitem sind die Wände der Grotte ausgeblendet (berg_grotte.innen): Der Gang endete dann im Himmel. Dort steht eine dunkle
    # Fläche quer im Gang; sie löst sich auf, wenn man näher kommt – dann sind die Wände dahinter längst da.
    dx_, dy_, dz_ = GR.gangpunkt(0.70)
    inst("GangDunkel", G + "world/cave_curtain.tscn", R, dx_, dy_ + 2.3, dz_, zu((dx_, dz_), (dx_ + ux, dz_ + uz)), scale=6.6)
    ex, ez = o["eingang"]
    (bx, bz), (lang, quer), yaw = GR.becken()
    inst("GrottenWasser", G + "water/water_volume.tscn", Z, bx, GR.EBBE, bz, yaw, f"size = Vector3({lang:.1f}, 8.0, {quer:.1f})\n")
    script_node("Gezeiten", "res://src/puzzles/tide_controller.gd", Z, f'water = NodePath("../GrottenWasser")\nlevels = PackedFloat32Array({GR.EBBE}, {GR.FLUT})\nduration = 5.0\n')
    kx, kz = ex - vx * 3.0, ez - vz * 3.0
    inst("GezeitenKurbel", PZ + "crank.tscn", Z, kx, S, kz, zu((kx, kz), (ex, ez)), 'reward_target = NodePath("../Gezeiten")\nunwind_time = 75.0\nshow_timer = true\n')
    # Kamera am Tor hinter dem Wasserfall: etwas näher und mit festem Blick leicht nach unten. Am Fuß der Wand steil nach oben zu
    # schauen kostet sonst mehr Dreiecke, als Browser und Handy dürfen; in der Grotte selbst ist die Kamera wieder frei.
    tx, ty, tz = GR.gangpunkt(0.08)
    inst("MundKamera", "res://scenes/camera/camera_zone.tscn", R, tx, ty + 3.5, tz, zu((0.0, 0.0), (ux, uz)), "size = Vector3(11, 9, 17)\nuse_yaw = false\npitch_deg = 14.0\ndistance = 7.0\n")
    PRUEF["eingang"] = {"mund": (mx - ux * 5.0, float(W.hoehe(mx - ux * 5.0, mz - uz * 5.0)), mz - uz * 5.0), "gang": gang, "sims": (ex, S, ez), "kurbel": (kx, S, kz)}


def hauptgrotte():
    """Ebbe: Schrauben, Honig unter einer Stampfstelle und Seeigel am Boden, die Sprungmuschel zurück zum Eingang.
    Flut: drei Simse mit Uhrwerk-Schlüssel, Aufzieh-Roboter und Ölkanne."""
    o = GR.orte()
    kx, kz = o["kammer"]
    ex, ez = o["eingang"]
    weit = math.hypot(kx - ex, kz - ez)
    cx, cz = (kx - ex) / weit, (kz - ez) / weit
    brett = (ex + cx * 5.6, S + 0.12, ez + cz * 5.6)
    mux, muz = GR.muschel()
    muschel = (mux, B, muz)
    inst("GrottenMuschel", T + "bounce_clam.tscn", Z, *muschel)
    for k in range(8):
        q = k * math.tau / 8
        inst(f"SchraubeGrotte{k}", SCREW, Z, kx - 2.0 + 6.5 * math.cos(q), B + 0.9, kz + 5.0 * math.sin(q))
    hx, hz = kx - 7.5, kz + 4.5
    inst("GrottenHonig", HONEY, Z, hx, B + 0.7, hz, 0, HIDDEN)
    inst("GrottenStampfstelle", PZ + "pound_spot.tscn", Z, hx, B, hz, 0, 'reward = NodePath("../GrottenHonig")\n')
    for k, (dx, dz) in enumerate(((6.5, -6.0), (-10.5, -4.5), (1.5, 7.0))):
        inst(f"GrottenSeeigel{k}", G + "hazards/sea_urchin.tscn", Z, kx + dx, B, kz + dz)
    a, b, c = o["simse"]
    inst("GrottenSchluessel", KEY, Z, a[0], S + 1.0, a[1] - 1.5)
    inst("Roboter2", G + "windup_robot.tscn", Z, b[0] + 1.6, S, b[1], zu(b, (kx, kz)))
    inst("GrottenOel", OIL, Z, c[0] - 1.2, S + 0.9, c[1] + 1.4)
    for k, (sx, sz) in enumerate(o["simse"]):
        m = math.hypot(kx - sx, kz - sz)
        inst(f"SchraubeSims{k}", SCREW, Z, sx + (kx - sx) / m * 2.6, S + 0.9, sz + (kz - sz) / m * 2.6)
    PRUEF["grotte"] = {"mitte": (kx, B, kz), "brett": brett, "muschel": muschel, "stampf": (hx, B, hz), "simse": [(sx, S, sz) for sx, sz in o["simse"]],
                       "ebbe": GR.EBBE, "flut": GR.FLUT}


def lager():
    """Schmugglerlager hinter dem niedrigen Gang: bei Ebbe zu Fuß (Ölkanne zwischen den Kisten), bei Flut tauchend – nur dann
    erreicht man den Sims mit der Truhe (Ramm-Faust), darin ein Zahnrad."""
    o = GR.orte()
    (ax, az), (bx, bz) = o["gang"]
    lx, lz = o["lager"]
    for k, t in enumerate((0.2, 0.5, 0.8)):
        inst(f"SchraubeTauchgang{k}", SCREW, Z, ax + (bx - ax) * t, B + 1.4, az + (bz - az) * t)
    inst("GrottenLuft", G + "water/air_bubbles.tscn", Z, (ax + bx) / 2, B, (az + bz) / 2)
    schild("LagerSchild", bx - 2.0, B, bz + 2.6, zu((bx - 2.0, bz + 2.6), (bx + 3.0, bz + 1.0)), "kb_schild_lager")
    inst("LagerOel", OIL, Z, lx - 1.0, B + 0.9, lz - 3.0)
    inst("LagerHonig", HONEY, Z, lx + 0.5, B + 0.7, lz + 2.5)
    sx, sz = o["lager_sims"]
    m = math.hypot(lx - sx, lz - sz)
    tx, tz = sx - (lx - sx) / m * 1.6, sz - (lz - sz) / m * 1.6
    inst("GrottenZahnrad", GEAR, Z, tx, S + 2.0, tz, 0, HIDDEN + "showcase = 2.5\n")
    inst("GrottenTruhe", PZ + "treasure_chest.tscn", Z, tx, S, tz, zu((tx, tz), (lx, lz)), 'reward = NodePath("../GrottenZahnrad")\n')
    PRUEF["lager"] = {"gang": [(ax, B, az), (bx, B, bz)], "mitte": (lx, B, lz), "sims": (sx, S, sz), "truhe": (tx, S, tz)}


def licht():
    """Nur am PC: warmes Licht an jeder Laterne (Browser und Handy rechnen allein die Sonne; dort ist die Grotte dunkler gemalt)."""
    skript = res("res://src/world/pc_light.gd", "Script")
    for k, (x, y, z, _dx, _dz) in enumerate(GR.laternen()):
        nodes.append(f'[node name="Laternenlicht{k}" type="OmniLight3D" parent="{L}"]\ntransform = {xf(x, y + 2.2, z)}\nscript = ExtResource("{skript}")\n'
                     "light_color = Color(1, 0.78, 0.48, 1)\nlight_energy = 2.4\nomni_range = 15.0\nomni_attenuation = 1.4\n")


def sichtbarkeit():
    """Von draußen wird der Inhalt der Grotte nicht gezeichnet, von drinnen nicht der Berg darüber (das Spiel rechnet keine Verdeckung)."""
    o = GR.orte()
    kx, kz = o["kammer"]
    lx, lz = o["lager"]
    x0, x1, z0, z1 = lx - 12.0, kx + 27.0, kz - 22.0, kz + 19.0
    a, b = GR.gangpunkt(0.36), GR.gangpunkt(1.0)
    mx, my, mz = GR.gangpunkt(GR.TOR)
    wege = ", ".join(f'NodePath("../../{n}")' for n in [f"Gelaende/Guertel{i}" for i in range(1, 7)] + ["Fernform", "Bewuchs", "Bauten/Modell/Laub", "Bauten/Modell/Wolken"])
    script_node("Sichtbarkeit", "res://src/world/interior_cull.gd", Z,
                f"boxes = Array[AABB]([AABB({x0:.1f}, 1.5, {z0:.1f}, {x1 - x0:.1f}, 16.5, {z1 - z0:.1f})])\n"
                f"tubes = PackedVector3Array({a[0]:.1f}, {a[1] + 2.4:.1f}, {a[2]:.1f}, {b[0]:.1f}, {b[1] + 2.4:.1f}, {b[2]:.1f})\ntube_radius = 3.6\n"
                f"approach = Vector3({mx:.1f}, {my + 2.0:.1f}, {mz:.1f})\napproach_radius = 13.0\n"
                f'outside = Array[NodePath]([{wege}])\n'
                'inside = Array[NodePath]([NodePath("../../GrottenLicht"), NodePath("../../Bauten/Modell/BautenGrotte"), NodePath("../../Gelaende/Guertel0/Modell/FelsGrotte_innen_0_1")])\n'
                'deep = Array[NodePath]([NodePath("..")])\n', kind="Node")


def riff():
    """Kapitän Rostzange haust auf seiner Felsplatte im Westen der Bucht: Steg vom Strand, Schild, Honig davor, Zahnrad als Lohn."""
    k = next(q for q in W.KLOETZE if q.zweck == "riff")
    inst("BossZahnrad", GEAR, R, k.x, k.top + 1.5, k.z, 0, HIDDEN + "showcase = 3.0\n")
    inst("Rostzange", EN + "boss_rostzange.tscn", R, k.x, k.top, k.z, 0,
         'reward_target = NodePath("../BossZahnrad")\nintro_ids = PackedStringArray("kb_boss_intro_1", "kb_boss_intro_2", "kb_boss_intro_3")\n'
         'outro_ids = PackedStringArray("kb_boss_outro_1", "kb_boss_outro_2")\n')
    inst("RiffKamera", "res://scenes/camera/camera_zone.tscn", R, k.x, k.top + 5.0, k.z, 0, "size = Vector3(30, 12, 30)\nuse_yaw = false\npitch_deg = 38.0\ndistance = 13.0\n")
    sx, sy, sz = O.strand(160.0, 3.0)
    px, py, pz = O.strand(157.0, 8.0)
    schild("RiffSchild", px, py, pz, zu((px, pz), (px + 1.0, pz + 0.3)), "kb_schild_riff", R)
    hx, hy, hz = O.strand(163.0, 8.0)
    inst("RiffHonig", HONEY, R, hx, hy + 0.8, hz)
    weit = math.hypot(k.x, k.z)
    rand = (k.x - k.x / weit * k.rx * 0.82, k.top + 0.2, k.z - k.z / weit * k.rx * 0.82)
    for n, t in enumerate((0.25, 0.5, 0.75)):
        inst(f"SchraubeRiff{n}", SCREW, R, sx + (rand[0] - sx) * t, sy + 0.5 + (rand[1] - sy - 0.5) * t + 1.0, sz + (rand[2] - sz) * t)
    PRUEF["riff"] = {"strand": (sx, sy, sz), "rand": rand, "mitte": (k.x, k.top, k.z)}


def build():
    group(Z)
    group(R)
    group(L)
    eingang()
    hauptgrotte()
    lager()
    licht()
    sichtbarkeit()
    riff()
    return PRUEF
