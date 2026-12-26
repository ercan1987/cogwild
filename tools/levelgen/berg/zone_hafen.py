"""Zone 1 des Bergs: Ankunftsbucht und Muschelhafen (Klapperklippen 3.0, Schritt K2). Stationen mit Aufgaben, Bewohnern, Gegnern
und Sammelsachen. Orte kommen aus tools/blender/berg/berg_orte.py (dieselben nutzen die Modelle), Höhen aus berg_weg.hoehe."""
import math

from kk2_base import group, inst, nodes, res, script_node, subs, xf, paths
import berg_form as F
import berg_orte as O
import berg_weg as W

G = "res://scenes/gameplay/"
C, T, PZ, EN, LF, PL = G + "collectibles/", G + "traversal/", G + "puzzles/", G + "enemies/", G + "life/", G + "platforms/"
GEAR, SCREW, KEY, OIL, HONEY, WICHTEL = C + "gear.tscn", C + "screw.tscn", C + "clock_key.tscn", C + "oil_can.tscn", C + "honey_pot.tscn", C + "wichtel.tscn"
HIDDEN, Z = "start_hidden = true\n", "Hafen"
PRUEF = {}                                                 # Orte für den Stationstest (tools/tests/berg_hafen_check.gd)


def boden(x, z, unter=1e9):
    return float(W.hoehe(x, z, unter))


def auf(name, path, ort, yaw=0.0, extra="", dy=0.0):
    """Setzt eine Szene auf den Boden an einem Strand-Ort (x, y, z)."""
    inst(name, path, Z, ort[0], ort[1] + dy, ort[2], yaw, extra)


def schrauben(name, punkte, hoch=0.8):
    for k, (x, y, z) in enumerate(punkte):
        inst(f"{name}{k}", SCREW, Z, x, y + hoch, z)


def zaehler(name, quellen, ziel):
    script_node(name, "res://src/puzzles/logic_counter.gd", Z, f'sources = {paths(*["../" + q for q in quellen])}\nreward_target = NodePath("../{ziel}")\n')


def stange(name, x, y, z, hoch, radius):
    """Kletterbereich an einem vorhandenen Mast oder Pfosten (ohne eigenes Modell); oben steigt die Figur auf die Plattform."""
    subs.append(f'[sub_resource type="CylinderShape3D" id="st_{name}"]\nheight = {hoch:.2f}\nradius = {radius + 0.55:.2f}\n')
    nodes.append(f'[node name="{name}" type="Area3D" parent="{Z}"]\ntransform = {xf(x, y, z)}\nscript = ExtResource("{res("res://src/gameplay/traversal/climbable.gd", "Script")}")\n'
                 f'mode = 0\nheight = {hoch:.2f}\nradius = {radius:.2f}\ntop_exit = true\n')
    nodes.append(f'[node name="CollisionShape3D" type="CollisionShape3D" parent="{Z}/{name}"]\ntransform = {xf(0, hoch / 2, 0)}\nshape = SubResource("st_{name}")\n')


def ankunft():
    """Steg, Strand, Bürgermeister Muschel, Wegweiser – hier wird der Spieler abgeholt."""
    th, lang, deck = W.STEG
    ufer = float(F.ufer(th))
    schrauben("SchraubeSteg", [O.polar(th, ufer + m, deck) for m in (72, 58, 44, 30, 16, 2)])
    auf("Muschel", G + "npcs/muschel.tscn", O.strand(93.5, 16.0), 170.0,
        'dialogue_ids = PackedStringArray("kb_muschel_1", "kb_muschel_2", "kb_muschel_3", "kb_muschel_4", "kb_muschel_5")\nrepeat_ids = PackedStringArray("kb_muschel_wieder")\n')
    auf("Wegweiser", G + "npcs/sign.tscn", O.strand(100.5, 19.0), 180.0, 'dialogue_ids = PackedStringArray("kb_schild_strand")\nrepeat_ids = PackedStringArray("kb_schild_strand")\n')
    for k, (w, innen) in enumerate(((95.5, 7.0), (99.0, 8.5), (88.0, 22.0))):
        auf(f"Kiste{k}", G + "breakable_crate.tscn", O.strand(w, innen), k * 35.0, "amount = 1\n")
    for k, w in enumerate((88.0, 104.0, 122.0, 66.0, 142.0)):
        auf(f"Seeigel{k}", G + "hazards/sea_urchin.tscn", O.strand(w, 2.5 + k % 2 * 2.0))
    for k, (w, innen) in enumerate(((84.0, 10.0), (102.0, 6.0), (118.0, 9.0), (70.0, 8.0), (134.0, 7.0), (58.0, 6.0))):
        auf(f"Krabbe{k}", LF + "beach_crab.tscn", O.strand(w, innen), k * 70.0)
    for k, (w, innen, hoch) in enumerate(((92.0, 5.0, 13.0), (72.0, -14.0, 16.0), (118.0, -8.0, 14.0), (45.0, -20.0, 18.0))):
        x, _y, z = O.strand(w, innen)
        inst(f"Moewe{k}", LF + "gull.tscn", Z, x, hoch, z)
    for k, (w, weit) in enumerate(((90.0, 16.0), (106.0, 20.0), (64.0, 26.0), (40.0, 30.0))):
        x, _y, z = O.strand(w, -weit)
        inst(f"Fisch{k}", LF + "fish_jumper.tscn", Z, x, 0.0, z, k * 90.0)
    # Wichtel 1 sitzt in der Krone der Strandpalme (hochklettern)
    px, py, pz = O.strand(111.0, 15.0)
    inst("WichtelPalme", T + "palm.tscn", Z, px, py, pz, 40.0)
    inst("Wichtel1", WICHTEL, Z, px + 0.9, py + 6.1, pz)
    for k, (w, innen) in enumerate(((78.0, 13.0), (126.0, 20.0))):
        qx, qy, qz = O.strand(w, innen)
        inst(f"Palme{k}", T + "palm.tscn", Z, qx, qy, qz, 110.0 * k)
        inst(f"SchraubePalme{k}", SCREW, Z, qx + 0.9, qy + 5.9, qz)
    # Wichtel 4 hat sich eingebuddelt: Stampfstelle im Sand; zwei weitere Stellen geben Honig
    for k, (w, innen, lohn) in enumerate(((128.5, 17.0, WICHTEL), (61.0, 14.0, HONEY), (150.0, 15.0, HONEY))):
        x, y, z = O.strand(w, innen)
        ziel = "Wichtel4" if lohn == WICHTEL else f"SandHonig{k}"
        inst(ziel, lohn, Z, x, y + 0.7, z, 0, HIDDEN)
        inst(f"Stampfstelle{k}", PZ + "pound_spot.tscn", Z, x, y, z, 0, f'reward = NodePath("../{ziel}")\n')
    PRUEF["stampf"] = O.strand(128.5, 17.0)
    # Bonus-Fass am Weststrand: Rädchen im Kreis gegen die Uhr, Lohn ein Uhrwerk-Schlüssel
    x, y, z = O.strand(138.0, 17.0)
    inst("FassSchluessel", KEY, Z, x, y + 1.3, z, 0, HIDDEN)
    inst("BonusFass", G + "bonus_barrel.tscn", Z, x, y, z, 0, 'reward_target = NodePath("../FassSchluessel")\nring_radius = 7.0\n')
    # Belohnung für alle fünf Wichtel: Zahnrad neben dem Bürgermeister
    x, y, z = O.strand(96.5, 13.0)
    inst("WichtelZahnrad", GEAR, Z, x, y + 1.3, z, 0, HIDDEN + "showcase = 2.5\nquip_ids = PackedStringArray(\"kb_muschel_dank\")\n")
    script_node("AlleWichtel", "res://src/puzzles/collect_goal.gd", Z, f'members = {paths(*[f"../Wichtel{k}" for k in range(1, 6)])}\n')      # die fünf der Bucht (weiter oben gibt es eigene)
    zaehler("WichtelZaehler", ["AlleWichtel"], "WichtelZahnrad")


def bruno():
    """Brunos Käfig auf der ersten Wiese am Hauptweg: Schloss stampfen -> Ramm-Faust (dreht die Kurbel am Leuchtturm)."""
    a = next(b for b in W.ANBAUTEN if b.name == "Balkon0_0")
    x, z = a.stufe.punkt(a.mitte, 1.0, a.y0)
    x, z = a.stufe.punkt(a.mitte, min(W.SPUR + 4.6, float(a.vor(x, z)) - 2.2), a.y0)
    y = boden(x, z, a.y0 + 2.5)
    inst("BrunosKaefig", G + "bruno_cage.tscn", Z, x, y, z, math.degrees(math.atan2(-(a.stufe.cx - x), -(a.stufe.cz - z))),
         'dialogue_ids = PackedStringArray("kb_bruno_1", "kb_bruno_2", "kb_bruno_3", "kb_bruno_4")\n')
    PRUEF["bruno"] = (x, y, z)


def klippen():
    """Klippensprung: fünf Trittfelsen hinaus aufs Meer. Oben Wichtel 5, ein Stampfschalter (Ölkanne) und die Seilrutsche zurück."""
    auf("KlippenSchild", G + "npcs/sign.tscn", O.strand(113.0, 6.0), 200.0, 'dialogue_ids = PackedStringArray("kb_schild_klippen")\nrepeat_ids = PackedStringArray("kb_schild_klippen")\n')
    orte = [(k.x, boden(k.x, k.z), k.z) for k in W.BUCHT]
    PRUEF["klippen"] = orte
    schrauben("SchraubeKlippe", orte[:4], 1.0)
    x, y, z = orte[4]
    inst("Wichtel5", WICHTEL, Z, x + 0.4, boden(x + 0.4, z + 2.2) + 0.6, z + 2.2)      # alles nahe der Mitte: der Felskopf ist oben schmaler als unten
    inst("KlippenOel", OIL, Z, x + 1.7, boden(x + 1.7, z + 0.9) + 0.9, z + 0.9, 0, HIDDEN)
    inst("KlippenSchalter", PZ + "pound_switch.tscn", Z, x - 1.3, boden(x - 1.3, z + 0.3) + 0.05, z + 0.3)
    zaehler("KlippenZaehler", ["KlippenSchalter"], "KlippenOel")
    ex, ey, ez = O.strand(120.0, 12.0)                     # westlich an den Trittfelsen vorbei – das Seil darf keinen davon streifen
    inst("KlippenSeil", T + "zipline.tscn", Z, x + 1.2, y + 2.5, z - 1.1, 0, f"end_point = Vector3({ex - x - 1.2:.1f}, {ey + 2.1 - y - 2.5:.1f}, {ez - z + 1.1:.1f})\n")


def hafen():
    """Muschelhafen: Hafenmeisterprüfung (drei Zielscheiben), Kran mit Ausguck, Dächer, Krabben-Kanonen, Fähre zum Leuchtturm."""
    plan = O.hafen()
    d = plan["decks"]
    mx, my, mz = d[0]["ort"]
    kx, ky, kz = plan["kran"]
    oben = ky + plan["kran_hoch"]
    stange("KranPfosten", kx, ky, kz, plan["kran_hoch"], 0.37)
    inst("KranHonig", HONEY, Z, kx + 0.7, oben + 0.7, kz + 0.5)
    PRUEF["kran"] = (kx, oben, kz)
    # Ziel 1 hängt am Ausleger des Krans, Ziel 2 steht auf dem Dach der äußersten Hütte, Ziel 3 fährt auf einem Floß
    arm = 3.4 * plan["kran_s"]
    ziele = [("Ziel1", kx + arm * math.cos(plan["kran_yaw"]), oben + 0.4, kz - arm * math.sin(plan["kran_yaw"])),
             ("Ziel2", d[3]["haus"][0], d[3]["dach"] + 0.5, d[3]["haus"][2])]
    for name, x, y, z in ziele:
        inst(name, PZ + "hit_target.tscn", Z, x, y, z, math.degrees(math.atan2(-(mx - x), -(mz - z))))
    fx, fz = (d[2]["ort"][0] + d[4]["ort"][0]) / 2 + 9.0, (d[2]["ort"][2] + d[4]["ort"][2]) / 2 + 12.0
    inst("Zielfloss", PL + "moving_raft.tscn", Z, fx, 0.05, fz, 0, "points = PackedVector3Array(-22, 0, 6)\nspeed = 2.4\nwait = 1.0\n")
    inst("Ziel3", PZ + "hit_target.tscn", Z + "/Zielfloss", 0, 1.5, 0, 0)
    inst("ZielZahnrad", GEAR, Z, mx - 1.5, my + 1.4, mz + 3.0, 0, HIDDEN + "showcase = 2.5\n")
    zaehler("ZielZaehler", ["Ziel1", "Ziel2", "Zielfloss/Ziel3"], "ZielZahnrad")
    inst("ZielSchild", G + "npcs/sign.tscn", Z, mx - 5.0, my, mz + 4.5, 200.0, 'dialogue_ids = PackedStringArray("kb_schild_ziele")\nrepeat_ids = PackedStringArray("kb_schild_ziele")\n')
    PRUEF["ziele"] = [(x, y, z) for _n, x, y, z in ziele] + [(fx, 1.55, fz)]
    PRUEF["deck"] = (mx, my, mz)
    rb = float(F.ufer(50.0))                               # Wege zu Fuß: Strand -> Hafensteg -> Hauptdeck, Strand -> Steg -> Leuchtfels
    lf = O.leuchtturm()
    PRUEF["wege"] = [[O.strand(60.0, 12.0), O.polar(57.0, rb - 6.0, 2.2), (mx - 3.0, my, mz + 1.0)],
                     [O.strand(30.0, 10.0), O.strand(27.0, 4.0), (lf["x"] - 7.5, lf["fuss"] + 0.5, lf["z"] - 3.8)]]
    # Dächer: Sprungmuschel auf dem Hauptdeck -> Honig über der Hütte; auf Deck 4 trägt die Muschel zu Wichtel 2 auf dem Dach
    inst("DachMuschel", T + "bounce_clam.tscn", Z, d[0]["haus"][0] - 4.2, my, d[0]["haus"][2] + 2.0)
    inst("DachHonig", HONEY, Z, d[0]["haus"][0], d[0]["dach"] + 1.0, d[0]["haus"][2])
    wx, wy, wz = d[4]["ort"]
    inst("WichtelMuschel", T + "bounce_clam.tscn", Z, wx - 2.4, wy, wz + 1.6)
    inst("Wichtel2", WICHTEL, Z, d[4]["haus"][0], d[4]["dach"] + 0.7, d[4]["haus"][2])
    PRUEF["dach"] = ((wx - 2.4, wy, wz + 1.6), (d[4]["haus"][0], d[4]["dach"] + 0.7, d[4]["haus"][2]))
    # Krabben-Kanonen bewachen den Schlüssel auf dem äußersten Deck; ein Aufzieh-Roboter wartet auf Deck 1
    for k, n in enumerate((2, 3)):
        x, y, z = d[n]["ort"]
        inst(f"Kanone{k}", EN + "crab_cannon.tscn", Z, x - 1.8, y + 0.1, z + 1.8, 200.0 + 90 * k)
    x, y, z = d[3]["ort"]
    inst("HafenSchluessel", KEY, Z, x - 2.2, y + 1.0, z - 1.6)
    x, y, z = d[1]["ort"]
    inst("Roboter1", G + "windup_robot.tscn", Z, x - 2.0, y, z + 1.5, 120.0)
    for k, (dx, dz) in enumerate(((3.5, 4.6), (4.6, 3.2), (-5.5, -1.5))):
        inst(f"HafenKiste{k}", G + "breakable_crate.tscn", Z, mx + dx, my, mz + dz, k * 40.0, "amount = 1\n")
    schrauben("SchraubeHafen", [(dd["ort"][0] + 1.6, dd["ort"][1], dd["ort"][2] - 1.2) for dd in d[1:]] + [(mx + 2.0, my, mz - 3.5)])
    # Rostkäfer am Hafensteg (Strand): alle besiegt = Honig
    hx, hy, hz = O.strand(57.0, 12.0)
    script_node("Kaeferplage", "res://src/puzzles/enemy_group.gd", Z, "", hx, hy, hz)
    for k in range(3):
        a = k * math.tau / 3
        x, z = hx + 2.8 * math.cos(a), hz + 2.8 * math.sin(a)
        inst(f"Kaefer{k}", EN + "rust_beetle.tscn", Z + "/Kaeferplage", x - hx, boden(x, z) - hy + 0.1, z - hz)
    inst("KaeferHonig", HONEY, Z, hx, hy + 0.9, hz, 0, HIDDEN)
    zaehler("KaeferZaehler", ["Kaeferplage"], "KaeferHonig")
    # Fähre vom äußersten Deck zum Leuchtfels
    lt = O.leuchtturm()
    x, y, z = d[3]["ort"]
    ax, az = x + 6.5, z - 3.0
    bx, bz = lt["x"] - 15.5, lt["z"] + 9.0
    inst("Faehre", PL + "moving_raft.tscn", Z, ax, 0.05, az, 0, f"points = PackedVector3Array({bx - ax:.1f}, 0, {bz - az:.1f})\nspeed = 3.6\nwait = 1.6\n")
    schrauben("SchraubeFaehre", [(ax + (bx - ax) * t, 0.9, az + (bz - az) * t) for t in (0.25, 0.5, 0.75)])


def leuchtturm():
    """Leuchtturm: Die Kurbel klappt zwölf Stufen aus, solange sie abläuft. Oben das Zahnrad und die Seilrutsche auf die Schulter."""
    lt = O.leuchtturm()
    lx, lz, fuss = lt["x"], lt["z"], lt["fuss"] + 0.5
    r0 = lt["radius"](0.0)
    inst("LeuchtturmSchild", G + "npcs/sign.tscn", Z, lx - r0 - 4.2, boden(lx - r0 - 4.2, lz + 3.0), lz + 3.0, 90.0,
         'dialogue_ids = PackedStringArray("kb_schild_leuchtturm")\nrepeat_ids = PackedStringArray("kb_schild_leuchtturm")\n')
    inst("LeuchtturmKurbel", PZ + "crank.tscn", Z, lx - r0 - 2.6, boden(lx - r0 - 2.6, lz + 0.5), lz + 0.5, 90.0, 'reward_target = NodePath("../Stufen")\nunwind_time = 36.0\nshow_timer = true\n')
    script_node("Stufen", "res://src/puzzles/timed_platforms.gd", Z)
    n, tops = 12, []
    for i in range(n):
        a = math.radians(190.0 + i * 37.0)
        h = 1.9 + (lt["umgang"] - 1.25 - fuss - 1.9) * i / (n - 1)
        r = max(lt["radius"](h) + 1.4, lt["umgang_r"] + 1.0 if i >= n - 2 else 0.0)
        x, z = lx + r * math.cos(a), lz + r * math.sin(a)
        inst(f"Stufe{i}", G + "lighthouse_step.tscn", Z + "/Stufen", x, fuss + h, z, -math.degrees(a) - 90.0)
        tops.append((x, fuss + h + 0.15, z))
        if i in (2, 5, 8):
            inst(f"SchraubeStufe{i}", SCREW, Z, x, fuss + h + 1.2, z)
    a = math.radians(190.0 + (n - 1) * 37.0 + 30.0)
    gx, gz = lx + 3.3 * math.cos(a), lz + 3.3 * math.sin(a)
    inst("LeuchtturmZahnrad", GEAR, Z, gx, lt["umgang"] + 1.2, gz)
    inst("LeuchtturmKamera", "res://scenes/camera/camera_zone.tscn", Z, lx, fuss + 12.0, lz, 0, "size = Vector3(22, 36, 22)\nuse_yaw = false\npitch_deg = 22.0\ndistance = 12.5\n")
    PRUEF["leuchtturm"] = {"kurbel": (lx - r0 - 2.6, boden(lx - r0 - 2.6, lz + 0.5), lz + 0.5), "stufen": tops, "umgang": (gx, lt["umgang"], gz)}
    # Seilrutsche vom Umgang auf die erste Schulter des Bergs (Abkürzung, die man sich selbst verdient)
    st, oben = F.STUFEN[0], F.STUFEN[1]
    for w in (33.0, 30.0, 36.0, 27.0, 39.0, 42.0):
        ex, ez = st.punkt(w, -6.0, st.top)
        if abs(float(st.oben(ex, ez)) - st.top) < 0.9 and float(oben.fuss(ex, ez, st.top + 1.0)) > 4.0:
            break
    richt = math.atan2(ez - lz, ex - lx)
    sx, sz = lx + 3.4 * math.cos(richt), lz + 3.4 * math.sin(richt)
    inst("LeuchtSeil", T + "zipline.tscn", Z, sx, lt["umgang"] + 2.5, sz, 0, f"end_point = Vector3({ex - sx:.1f}, {st.top + 2.1 - lt['umgang'] - 2.5:.1f}, {ez - sz:.1f})\n")
    PRUEF["seil"] = ((sx, lt["umgang"], sz), (ex, st.top, ez))
    inst("LeuchtHonig", HONEY, Z, lx + r0 + 3.0, boden(lx + r0 + 3.0, lz - 2.0) + 0.8, lz - 2.0)


def wrack():
    """Wrack in der Bucht: am Mast hinauf zu Wichtel 3 im Mastkorb; unter Wasser durch das Loch im Rumpf zur Truhe (Torpedo)."""
    w = O.wrack()
    mx, mz = w["mast"]
    stange("WrackMast", mx, -1.2, mz, w["korb"] + 1.2, 0.3)
    inst("Wichtel3", WICHTEL, Z, mx + 0.75, w["korb"] + 0.65, mz + 0.5)
    inst("MastSchraube", SCREW, Z, mx, w["korb"] + 2.6, mz)
    tx, tz = w["truhe"]
    ty = w["kiel"] + 0.75
    inst("WrackZahnrad", GEAR, Z, tx, ty + 1.3, tz, 0, HIDDEN)
    lx, lz = w["loch"]
    inst("WrackTruhe", PZ + "treasure_chest.tscn", Z, tx, ty, tz, math.degrees(math.atan2(-(lx - tx), -(lz - tz))), 'reward = NodePath("../WrackZahnrad")\n')
    for k, (x, z) in enumerate(((lx, lz), w["lokal"](6.5, -4.5))):
        inst(f"Luft{k}", G + "water/air_bubbles.tscn", Z, x, float(F.grund(x, z)), z)
    ex, ez = w["lokal"](-1.9, 2.2)
    schrauben("SchraubeWrack", [(lx, -0.6, lz), (lx, -2.4, lz), (ex, w["kiel"] + 1.6, ez)], 0.0)
    PRUEF["wrack"] = {"mast": (mx, w["korb"], mz), "loch": (lx, w["kiel"] + 1.5, lz), "truhe": (tx, ty, tz)}


def build():
    group(Z)
    ankunft()
    bruno()
    klippen()
    hafen()
    leuchtturm()
    wrack()
    return PRUEF
