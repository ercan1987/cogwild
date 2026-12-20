extends "res://scripts/world_base.gd"
## KURBELHAIN – Rustys Heimattal. Tutorial, Spielautomat, Uhrwerk-Tor zu den Klapperklippen.

const PATHS := [
	[Vector2(-18, 16), Vector2(-6, 4)], [Vector2(-6, 4), Vector2(10, 6)], [Vector2(10, 6), Vector2(22, 4)],
	[Vector2(-6, 4), Vector2(0, -44)], [Vector2(-18, 16), Vector2(-30, 6)], [Vector2(-6, 4), Vector2(-22, -18)],
	[Vector2(22, 4), Vector2(42, 0)],
]


func h(x: float, z: float) -> float:
	var d := Vector2(x, z).length()
	var y := 0.0
	y += smooth(46.0, 92.0, d) * 30.0
	y += sin(x * 0.11) * cos(z * 0.09) * 0.8 * (1.0 - smooth(30.0, 50.0, d)) + sin(x * 0.05 + z * 0.07) * 3.0 * smooth(50.0, 80.0, d)
	y += plateau(x, z, -30, -30, 9.0, 14.0, 2.0)
	y += bump(x, z, 40, -40, 18, 6)
	y += bump(x, z, -45, 30, 16, 5)
	# Bach
	var sx := 10.0 + sin(z * 0.05) * 3.0
	var ch := 1.0 - smooth(1.8, 5.0, absf(x - sx))
	y -= ch * 2.8 * (1.0 - smooth(60.0, 75.0, absf(z)))
	# Weg-Plateau am Uhrwerk-Tor
	y = lerpf(y, 0.6, (1.0 - smooth(6.0, 12.0, Vector2(x, z + 47.0).length())))
	return y


func _col(x: float, z: float, y: float, n: Vector3) -> Color:
	var slope := 1.0 - n.y
	var patch := 0.5 + 0.5 * sin(x * 0.21 + cos(z * 0.17) * 2.0)
	var c := B.GRASS.lerp(B.GRASS_DARK, patch * 0.45)
	c = c.lerp(Color(0.55, 0.82, 0.3), smooth(14.0, 30.0, y) * 0.5)
	var pd := 99.0
	for p in PATHS:
		pd = minf(pd, seg_dist(Vector2(x, z), p[0], p[1]))
	c = c.lerp(Color(0.8, 0.62, 0.38), 1.0 - smooth(1.6, 2.8, pd))
	if y < -0.4:
		c = c.lerp(Color(0.78, 0.7, 0.52), smooth(-0.4, -1.2, y))
	if slope > 0.3:
		var rock := Color(0.92, 0.7, 0.48) * (0.86 + 0.14 * sin(y * 1.4))
		rock.a = 1.0
		c = c.lerp(rock, smooth(0.32, 0.42, slope))
	return c


func build() -> void:
	world_id = "hub"
	music = "music_hub"
	music_var = "music_hub_in"
	kill_y = -20.0
	setup_env(Color(0.25, 0.5, 0.95), Color(0.75, 0.88, 1.0), Color(0.75, 0.86, 1.0), 0.004)
	clouds(10, 260.0, 90.0)
	make_terrain(240.0, 120, _col)
	add_water(Rect2(-6, -75, 34, 150), -1.0)
	spawns = {
		"start": [at(-10, 12, 0.5), 0.0],
		"from_level1": [at(0, -40, 0.5), PI],
	}
	_house()
	_tutorial()
	_shed()
	_gate_area()
	_villain_tower()
	_decor()
	# Schrauben (20 gelbe)
	screw_line("rusty", Vector3(-15, 0, 12), Vector3(-7, 0, 5), 5)
	screw_line("rusty", Vector3(2, 0, 5.5), Vector3(18, 0, 5.5), 5, false, 0)
	screw_ring("rusty", Vector3(-22, 0, -18), 4.0, 6)
	screw_line("rusty", Vector3(0, 0, -20), Vector3(0, 0, -36), 4)
	# Gegner zum Üben
	if not title_mode:
		enemy("kaefer", at(22, -14))
		enemy("kaefer", at(26, 18))
		spawn_pickup("oil", "", at(-10, -10, 0.3))
		spawn_pickup("oil", "", at(30, 0, 0.3))


func _house() -> void:
	# Rustys Haus: eine riesige alte Gießkanne
	var base := at(-22, 24, -0.3)
	var hnode := Node3D.new()
	hnode.position = base
	hnode.rotation_degrees.y = 25
	add_child(hnode)
	var tin := B.tmat("metal", Color(0.35, 0.65, 0.45), 0.3)
	var body := B.static_cyl(hnode, Vector3(0, 4.0, 0), 5.0, 8.0, tin, 24, 4.6)
	B.cyl(hnode, 5.15, 5.15, 0.4, B.shiny(Color(0.85, 0.75, 0.4)), Vector3(0, 0.3, 0), Vector3.ZERO, 24)
	B.cyl(hnode, 4.75, 4.75, 0.4, B.shiny(Color(0.85, 0.75, 0.4)), Vector3(0, 7.9, 0), Vector3.ZERO, 24)
	B.cone(hnode, 5.4, 3.4, B.tmat("roof", Color(0.85, 0.3, 0.2), 0.6), Vector3(0, 9.7, 0), Vector3.ZERO, 24)
	B.sphere(hnode, 0.6, B.shiny(B.GOLD), Vector3(0, 11.6, 0))
	# Tülle als Schornstein
	var sp := B.cyl(hnode, 0.7, 1.3, 9.0, tin, Vector3(-6.5, 6.5, 0), Vector3(0, 0, 50), 12)
	sp.name = "Spout"
	B.cyl(hnode, 1.3, 1.1, 0.8, B.shiny(Color(0.85, 0.75, 0.4)), Vector3(-10.1, 9.5, 0), Vector3(0, 0, 50), 12)
	smoke(hnode.to_global(Vector3(-10.3, 9.9, 0)))
	# Henkel
	B.mi(B.torus_mesh(3.0, 3.8), tin, hnode, Vector3(5.2, 5.0, 0), Vector3(90, 0, 0), Vector3(1, 1, 1))
	# Tür und Fenster (zeigen zum Tal)
	B.cyl(hnode, 1.4, 1.4, 0.3, B.tmat("wood", Color(0.7, 0.42, 0.22), 0.8), Vector3(0, 1.6, -4.9), Vector3(90, 0, 0), 16)
	B.sphere(hnode, 0.18, B.shiny(B.GOLD), Vector3(0.8, 1.5, -5.1))
	for s in [-1, 1]:
		B.cyl(hnode, 0.8, 0.8, 0.2, B.mat(Color(1.0, 0.9, 0.5), 0.5, 0.8), Vector3(2.9 * s, 4.6, -4.0), Vector3(90, 35 * -s, 0), 12)
		B.mi(B.torus_mesh(0.75, 0.95), B.shiny(Color(0.85, 0.75, 0.4)), hnode, Vector3(2.9 * s, 4.6, -4.05), Vector3(90, 35 * -s, 0))
	# Kulleraugen-Fenster oben (Rare-Charme)
	B.eyes(hnode, Vector3(0, 6.6, -4.2), 1.1, 0.55)
	# Briefkasten & Zaun
	B.cyl(self, 0.1, 0.1, 1.3, B.mat(B.WOOD), at(-14, 26, 0.65))
	B.box(self, Vector3(0.5, 0.5, 0.8), B.RED, at(-14, 26, 1.4))
	fence(Vector3(-32, 0, 34), Vector3(-12, 0, 34), 8)
	B.label3d(self, "RUSTY", base + Vector3(0, 13.5, 0), 120, Color(1, 0.85, 0.3))


func _tutorial() -> void:
	# Opa Kurbel + Pfähle hinauf zum Felsen
	npc("kurbel", at(-6, 2), _kurbel_talk, PI * 0.8)
	var pillars := [Vector2(-14, -12), Vector2(-19, -17), Vector2(-21, -23), Vector2(-24, -28)]
	var base_h := h(-14, -12)
	for i in pillars.size():
		var p: Vector2 = pillars[i]
		var top := base_h + 3.5 * (i + 1)
		var gh := h(p.x, p.y)
		cplat(Vector3(p.x, (top + gh) * 0.5 - 0.5, p.y), 1.6, top - gh + 1.0, Color(0.8, 0.58, 0.32), "wood", Color(0.4, 0.8, 0.3))
		screw("rusty", Vector3(p.x, top + 1.1, p.y))
	# Ziel: goldenes Zahnrad oben auf dem Felsen
	gear("tutorial", at(-31, -31, 1.0))
	sign_post(-10, -6, "Salto-Pfad", 220)
	sign_post(-26, 8, "Schuppen", 120)


func _kurbel_talk() -> Dictionary:
	if not Game.knows("flutter"):
		return {"lines": [
			["kurbel", "Na sieh mal an – Rusty und Pip! Ich bin Opa Kurbel. Ich war schon alt, als man diese Insel noch jeden Morgen aufziehen musste."],
			["kurbel", "Wenn ihr dieser rostigen Baronin hinterherjagen wollt, braucht ihr ein paar Kniffe. Passt auf!"],
			["kurbel", "Erstens: FLATTERN. Haltet SPRINGEN in der Luft gedrückt, dann flattert Pip mit seinen Blechflügeln."],
			["pip", "Blechflügel, ja. Aber mit STIL, Opa!"],
			["kurbel", "Zweitens: der SALTO-SPRUNG. Ducken (SHIFT) halten und dann SPRINGEN – damit kommt ihr richtig hoch hinaus."],
			["kurbel", "Probiert's an den Holzpfählen dort hinten aus. Oben auf dem Felsen funkelt ein goldenes Zahnrad!"],
		], "done": func():
			Game.learn("flutter")
			Game.learn("salto")
			Audio.jingle("jingle_learn")
			hud_msg("Neue Moves: Flattern & Salto-Sprung!")
			Game.save_game()}
	var ls := []
	if not Game.has("hub:g_tutorial"):
		ls.append(["kurbel", "Ducken halten, dann Springen – Salto! Und in der Luft SPRINGEN halten zum Flattern. Hoch mit euch, auf den Felsen!"])
	elif not Game.flag("door_lvl1"):
		ls.append(["kurbel", "Ein goldenes Zahnrad! Damit öffnet ihr das Uhrwerk-Tor im Norden. Dahinter liegen die Klapperklippen."])
	else:
		ls.append(["kurbel", "In den Klapperklippen warte ich auf euch – ich bin schneller da, als man denkt. Für eine Schildkröte."])
	if not Game.has("hub:g_arcade"):
		ls.append(["kurbel", "Und im Schuppen steht mein alter Spielautomat, BOLT BLASTER. Wer da gewinnt, bekommt etwas Glänzendes …"])
	if Game.state.unlocked_chars.has("bruno"):
		ls.append(["kurbel", "Bruno ist wieder da? Gut so! Am TAUSCH-Fass könnt ihr wechseln. Pip nehmt ihr natürlich immer mit."])
	return {"lines": ls}


func hud_msg(t: String) -> void:
	if Game.main:
		Game.main.hud_toast(t, 2.6)


func _shed() -> void:
	var p := at(-32, 4)
	var shed := Node3D.new()
	shed.position = p
	shed.rotation_degrees.y = 70
	add_child(shed)
	var wood := B.tmat("wood", Color(0.75, 0.5, 0.3), 0.5)
	B.static_box(shed, Vector3(0, 2.2, 3.0), Vector3(7.0, 4.4, 0.4), wood)
	B.static_box(shed, Vector3(-3.3, 2.2, 0), Vector3(0.4, 4.4, 6.0), wood)
	B.static_box(shed, Vector3(3.3, 2.2, 0), Vector3(0.4, 4.4, 6.0), wood)
	B.static_box(shed, Vector3(0, 4.6, 0.3), Vector3(7.8, 0.4, 7.0), B.tmat("roof", Color(0.4, 0.55, 0.85), 0.6), Vector3(-8, 0, 0))
	prop("cabinet", shed.to_global(Vector3(0, 0, 1.6)), "arcade", {"yaw": shed.rotation_degrees.y})
	B.label3d(shed, "SCHUPPEN", Vector3(0, 5.6, -2.5), 70, Color(1, 0.9, 0.5))


func on_arcade_won() -> void:
	if not Game.has("hub:g_arcade"):
		var p := at(-28, 8, 1.0)
		gear_reveal("arcade", p, "Der Automat spuckt ein goldenes Zahnrad aus!")


func _gate_area() -> void:
	prop("gear_door", at(0, -50), "lvl1", {"need": 1, "yaw": 180})
	prop("warp", at(0, -53), "", {"world": "level1", "spawn": "start", "r": 2.5, "need_flag": "door_lvl1"})
	B.label3d(self, "KLAPPERKLIPPEN", at(0, -50, 12.5), 80, Color(0.6, 0.9, 1.0))
	prop("tag_barrel", at(-8, -38), "hubtag")
	# Schrauben-Tor zur nächsten Welt
	prop("screw_gate", at(44, 0), "lvl2", {"need": 50, "yaw": 90})
	sign_post(40, 7, "Nächste Welt: in Arbeit!", 90)


func _villain_tower() -> void:
	var p := Vector3(70, h(70, -78) - 2.0, -78)
	var t := Node3D.new()
	t.position = p
	add_child(t)
	var metal := B.shiny(Color(0.25, 0.22, 0.3))
	B.cyl(t, 5.0, 8.0, 26.0, metal, Vector3(0, 13, 0), Vector3.ZERO, 16)
	B.cyl(t, 6.5, 5.0, 6.0, B.mat(B.RUST), Vector3(0, 28, 0), Vector3.ZERO, 16)
	for k in 6:
		var a := TAU * k / 6.0
		B.cone(t, 1.2, 5.0, B.mat(B.RUST), Vector3(cos(a) * 5.5, 33, sin(a) * 5.5))
	var e := B.eye(t, Vector3(0, 22, 6.5), 3.0, 25, Vector3(0, -0.2, 1))
	e.rotation_degrees.y = 180
	B.make_gear(t, 4.0, Color(0.45, 0.25, 0.15), false).position = Vector3(0, 12, 7.5)
	B.label3d(t, "ROSTTURM", Vector3(0, 40, 0), 140, Color(0.9, 0.5, 1.0))


func _decor() -> void:
	var trees := [[-40, 10, 1.2, 0], [-38, 22, 1.0, 1], [-8, 32, 1.1, 0], [16, 30, 1.3, 2], [30, 22, 1.0, 1], [34, -20, 1.2, 0],
		[-12, -32, 1.1, 2], [20, -34, 1.0, 3], [-40, -8, 1.3, 3], [-26, 40, 1.2, 0], [4, 40, 1.0, 1], [38, 34, 1.4, 3],
		[-48, -20, 1.4, 3], [26, -44, 1.3, 3], [-16, -44, 1.2, 0], [48, 18, 1.2, 0]]
	for tr in trees:
		tree(tr[0], tr[1], tr[2], tr[3])
	mushroom(-2, 20, 1.6)
	mushroom(2, 23, 1.0, Color(0.95, 0.75, 0.2))
	mushroom(24, -6, 1.3, Color(0.6, 0.4, 0.95))
	for r in [[-4, -14, 1.2], [28, 8, 1.0], [-34, -2, 1.5], [14, -20, 0.9], [36, -6, 1.3]]:
		rock(r[0], r[1], r[2])
	# Brücke über den Bach
	for i in 9:
		B.static_box(self, Vector3(5.5 + i * 1.1, 0.35 + sin(i / 8.0 * PI) * 0.6, 5.5), Vector3(1.0, 0.25, 3.2), B.tmat("wood", Color(0.8, 0.58, 0.32), 0.8), Vector3(0, 0, 0))
	scatter_grass(1400, Rect2(-60, -60, 120, 120), func(x, z, y): return y > -0.2 and y < 12.0 and Vector2(x + 22, z - 24).length() > 6.0)


func on_enter() -> void:
	if title_mode:
		return
	if not Game.flag("intro"):
		Game.set_flag("intro")
		get_tree().create_timer(0.8).timeout.connect(func():
			Game.main.dialogue([
				["baronin", "Achtung, Achtung, Kurbelhain! Hier spricht BARONIN VON ROST aus ihrem wunderschönen Rostturm!"],
				["baronin", "Ich habe die goldenen Zahnräder der Großen Inseluhr eingesammelt. Bald steht hier alles still – und dann rostet ALLES ein! Auch dein Fell, Dachs!"],
				["pip", "Kennst du die Stimme? Klingt wie eine Blechdose mit Schnupfen."],
				["rusty", "Pip, ohne die Zahnräder bleibt die Inseluhr stehen! Wir müssen sie zurückholen."],
				["pip", "Und wenn die Zeit stehen bleibt, dauert mein Mittagsschlaf ewig? … Nee, Spaß. Los, Fellnase!"],
				["rusty", "Zuerst fragen wir Opa Kurbel. Der wohnt gleich vorne am Weg."],
			], func(): Game.main.hud_toast("Sprich mit Opa Kurbel (F)", 3.0)))
	elif Game.has("hub:g_tutorial") and Game.flag("door_lvl1") and not Game.flag("hub_back"):
		pass


func on_gear(id: String) -> void:
	super.on_gear(id)
	if id == "hub:g_tutorial" and not Game.flag("door_lvl1"):
		Game.main.dialogue([["pip", "Unser erstes goldenes Zahnrad! Ab damit zum Uhrwerk-Tor im Norden!"]])
