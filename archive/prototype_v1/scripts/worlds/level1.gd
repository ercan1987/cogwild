extends "res://scripts/world_base.gd"
## KLAPPERKLIPPEN – sonnige Inselwelt mit Windmühle, Steilklippe, See, schwebender Insel und Strand.
## 10 goldene Zahnräder, 50 gelbe (Rusty) + 50 blaue (Bruno) Schrauben, 5 Aufzieh-Roboter.

var plague_killed := 0
var cage: Node3D
var windmill_sails: Node3D
var C_TOP := 0.0


func h(x: float, z: float) -> float:
	var d := Vector2(x, z).length()
	var y := -7.0 + 11.0 * (1.0 - smooth(76.0, 98.0, d))
	y += 1.2 * sin(x * 0.07) * cos(z * 0.09) * (1.0 - smooth(70.0, 85.0, d))
	y += plateau(x, z, 40, -30, 14.0, 10.0, 6.0)
	y += plateau(x, z, 0, -62, 20.0, 18.0, 3.0)
	y -= plateau(x, z, -40, -10, 17.0, 11.0, 8.0)
	y += bump(x, z, 55, -5, 12, 3) + bump(x, z, -60, 30, 14, 2)
	y += bump(x, z, -66, 66, 7, 9)
	return y


func _col(x: float, z: float, y: float, n: Vector3) -> Color:
	var slope := 1.0 - n.y
	var patch := 0.5 + 0.5 * sin(x * 0.19 + cos(z * 0.15) * 2.0)
	var c := Color(0.42, 0.78, 0.28).lerp(Color(0.28, 0.62, 0.24), patch * 0.5)
	var sand := Color(0.98, 0.88, 0.62)
	c = c.lerp(sand, 1.0 - smooth(1.6, 2.6, y))
	if y < -0.5:
		c = sand.darkened(0.15).lerp(Color(0.65, 0.7, 0.6), smooth(-0.5, -6.0, y) * 0.5)
	if slope > 0.28:
		var rock := Color(0.95, 0.72, 0.5) * (0.84 + 0.16 * sin(y * 1.6))
		if y > 15.0:
			rock = Color(0.98, 0.84, 0.62) * (0.86 + 0.14 * sin(y * 1.2))
		rock.a = 1.0
		c = c.lerp(rock, smooth(0.3, 0.4, slope))
	return c


func build() -> void:
	world_id = "level1"
	music = "music_level1"
	music_var = "music_level1_water"
	kill_y = -20.0
	bounds_r = 122.0
	setup_env(Color(0.2, 0.5, 1.0), Color(0.72, 0.9, 1.0), Color(0.72, 0.88, 1.0), 0.0032, Vector3(-0.4, -1.0, 0.3))
	clouds(12, 300.0, 80.0)
	make_terrain(260.0, 130, _col, "grass", "rock")
	var lake := Rect2(-58, -28, 36, 36)
	add_water(lake, 1.5)
	add_water(Rect2(-260, -260, 520, 520), 0.0, lake)
	C_TOP = h(0, -62)
	spawns = {"start": [at(0, 80, 0.5), 0.0]}
	robot_gear_pos = at(0, 40, 1.2)
	_beach_start()
	_windmill()
	_cliff()
	_lake()
	_float_island()
	_bruno_cage()
	_muschel()
	_beach_switches()
	_misc()
	_decor()
	_restore_pending()


# ------------------------------------------------------------------ Strand / Start

func _beach_start() -> void:
	npc("kurbel", at(10, 68), _kurbel1, PI)
	screw_line("rusty", Vector3(0, 0, 74), Vector3(0, 0, 56), 6)
	prop("tag_barrel", at(8, 77), "tag1")
	# Rückweg zum Kurbelhain
	var p := at(-10, 84)
	var frame := B.tmat("brick", Color(0.85, 0.75, 0.6), 0.4)
	B.static_box(self, p + Vector3(-2.2, 2.5, 0), Vector3(1.0, 5.0, 1.0), frame)
	B.static_box(self, p + Vector3(2.2, 2.5, 0), Vector3(1.0, 5.0, 1.0), frame)
	B.static_box(self, p + Vector3(0, 5.4, 0), Vector3(5.6, 0.9, 1.2), frame)
	B.box(self, Vector3(3.4, 4.6, 0.2), B.mat(Color(0.5, 0.8, 1.0, 0.55), 0.2, 1.2), p + Vector3(0, 2.3, 0))
	B.label3d(self, "KURBELHAIN", p + Vector3(0, 6.6, 0), 60, Color(0.7, 1.0, 0.6))
	prop("warp", p + Vector3(0, 0, 0), "", {"world": "hub", "spawn": "from_level1", "r": 1.4})
	# Steg ins Meer
	for i in 10:
		B.static_box(self, Vector3(14, 1.2, 84 + i * 1.6), Vector3(3.0, 0.3, 1.4), B.tmat("wood", Color(0.75, 0.55, 0.32), 0.7))
	for i in 5:
		B.cyl(self, 0.2, 0.2, 5.0, B.mat(B.WOOD), Vector3(12.6, -1.2, 84 + i * 3.6))
		B.cyl(self, 0.2, 0.2, 5.0, B.mat(B.WOOD), Vector3(15.4, -1.2, 84 + i * 3.6))


func _kurbel1() -> Dictionary:
	if not Game.knows("pound"):
		return {"lines": [
			["kurbel", "Hallo ihr zwei! Ich hab doch gesagt, ich bin schneller hier, als man denkt."],
			["pip", "Wie bist du überhaupt … ach, egal."],
			["kurbel", "Neuer Kniff: der BOHRER-STAMPFER. Springt hoch und drückt in der Luft DUCKEN. Damit drückt ihr Schalter und plättet Rostkäfer."],
			["kurbel", "Und weil hier so viel Wasser ist: TAUCHEN. Im Wasser DUCKEN, um abzutauchen, SPRINGEN, um nach oben zu schwimmen."],
			["kurbel", "Ach ja – im Westen hat die Baronin jemanden in einen Käfig gesperrt. Ein großer Dachs. Kommt euch das bekannt vor?"],
			["rusty", "BRUNO! Mein großer Bruder!"],
		], "done": func():
			Game.learn("pound")
			Game.learn("dive")
			Audio.jingle("jingle_learn")
			Game.main.hud_toast("Neue Moves: Bohrer-Stampfer & Tauchen!", 2.6)
			Game.save_game()}
	var ls := []
	if not Game.flag("bruno_free"):
		ls.append(["kurbel", "Der Käfig steht im Westen auf der Wiese. Daneben ist ein roter Schalter – Bohrer-Stampfer drauf!"])
	else:
		ls.append(["kurbel", "Gelbe Schrauben schnappt sich Rusty, blaue nur Bruno. Wechselt am TAUSCH-Fass – Pip reist immer mit."])
		ls.append(["kurbel", "Oben auf der Steilklippe im Norden zeige ich euch noch etwas. Wenn ihr hochkommt."])
	return {"lines": ls}


# ------------------------------------------------------------------ Windmühle

func _windmill() -> void:
	var top := h(40, -30)
	var c := Vector3(40, top, -30)
	var wm := Node3D.new()
	wm.position = c
	add_child(wm)
	B.static_cyl(wm, Vector3(0, 7.5, 0), 3.2, 15.0, B.tmat("brick", Color(0.98, 0.92, 0.82), 0.45), 18, 2.4)
	B.cone(wm, 2.9, 4.0, B.tmat("roof", Color(0.3, 0.45, 0.9), 0.6), Vector3(0, 17.4, 0), Vector3.ZERO, 18)
	B.static_cyl(wm, Vector3(0, 15.2, 0), 4.6, 0.4, B.tmat("wood", Color(0.75, 0.52, 0.3), 0.6), 20)
	B.cyl(wm, 1.0, 1.0, 0.3, B.tmat("wood", Color(0.6, 0.38, 0.2), 0.8), Vector3(0, 1.4, 3.15), Vector3(90, 0, 0), 12)
	for k in 3:
		B.cyl(wm, 0.5, 0.5, 0.2, B.mat(Color(1, 0.9, 0.5), 0.5, 0.8), Vector3(0, 5.0 + k * 3.5, 2.75 - k * 0.2), Vector3(90 - 4, 0, 0), 10)
	windmill_sails = Node3D.new()
	windmill_sails.position = Vector3(0, 12.5, 3.3)
	wm.add_child(windmill_sails)
	B.sphere(windmill_sails, 0.7, Color(0.7, 0.45, 0.25))
	for k in 4:
		var arm := Node3D.new()
		arm.rotation.z = k * PI * 0.5
		windmill_sails.add_child(arm)
		B.box(arm, Vector3(0.3, 8.0, 0.2), B.mat(B.WOOD), Vector3(0, 4.2, 0.2))
		B.box(arm, Vector3(1.6, 6.0, 0.08), B.mat(Color(0.98, 0.95, 0.88)), Vector3(0.95, 4.8, 0.25))
	B.eyes(wm, Vector3(0, 9.0, 2.95), 0.9, 0.5)
	# Spiralplattformen
	var prev := Vector3.ZERO
	for i in 5:
		var a := deg_to_rad(90.0 + i * 65.0)
		var p := c + Vector3(cos(a) * 5.8, 2.8 * (i + 1), sin(a) * 5.8)
		cplat(p - Vector3(0, 0.3, 0), 1.8, 0.6, Color(0.82, 0.58, 0.32), "wood")
		screw("rusty", p + Vector3(0, 1.0, 0))
		if i > 0:
			screw("rusty", (prev + p) * 0.5 + Vector3(0, 2.0, 0))
		if i == 2:
			robot(p + Vector3(0.6, 0.05, 0), Color(0.95, 0.3, 0.3))
		prev = p
	screw("rusty", c + Vector3(-2.5, 16.4, -3.0))
	gear("windmill", c + Vector3(0, 15.4, 3.6))
	sign_post(32, -14, "Windmühle", 200)


# ------------------------------------------------------------------ Steilklippe

func _cliff() -> void:
	var cc := Vector2(0, -62)
	var g0 := h(0, -39)
	var steps := 7
	for i in steps:
		var a := deg_to_rad(90.0 + 12.0 * (i + 0.5))
		var pp := cc + Vector2(cos(a), sin(a)) * 23.5
		var top := g0 + (C_TOP - g0) * float(i + 1) / steps
		var gh := h(pp.x, pp.y)
		cplat(Vector3(pp.x, (top + gh) * 0.5, pp.y), 1.8, top - gh, Color(0.85, 0.62, 0.36), "wood", Color(0.4, 0.8, 0.3))
		screw("rusty", Vector3(pp.x, top + 1.0, pp.y))
	screw_line("rusty", Vector3(-8, C_TOP + 1.0, -52), Vector3(8, C_TOP + 1.0, -52), 3, false)
	npc("kurbel", Vector3(-5, C_TOP, -60), _kurbel2, 0.6)
	spawn_pickup("nut", "", Vector3(4, C_TOP + 0.4, -56))
	spawn_pickup("nut", "", Vector3(-9, C_TOP + 0.4, -66))
	robot(Vector3(8, C_TOP + 0.05, -70), Color(0.95, 0.85, 0.2))
	# Zielscheiben auf Felssäulen
	var angs := [205.0, 270.0, 335.0]
	for i in 3:
		var a2 := deg_to_rad(angs[i])
		var pp2 := cc + Vector2(cos(a2), sin(a2)) * 29.0
		var gh2 := h(pp2.x, pp2.y)
		var ptop := C_TOP - 1.5
		B.static_cyl(self, Vector3(pp2.x, (ptop + gh2) * 0.5, pp2.y), 2.0, ptop - gh2, B.tmat("rock", Color(0.8, 0.62, 0.45), 0.4), 10, 1.6)
		var tgt := prop("target", Vector3(pp2.x, ptop + 2.4, pp2.y), "t%d" % (i + 1))
		tgt.look_at(Vector3(cc.x, ptop + 2.4, cc.y), Vector3.UP)
	sign_post(-6, -36, "Steilklippe – nur für Schwindelfreie", 180)
	# Felsbrocken vor der Höhle (nur Bruno)
	prop("boulder", at(19, -48), "cave", {"r": 2.3})
	B.mi(B.sphere_mesh(3.0, 10), B.mat(Color(0.08, 0.05, 0.06)), self, at(20.5, -50.5, 1.2), Vector3.ZERO, Vector3(1.0, 1.0, 0.4))
	screw_line("bruno", Vector3(6, 0, -38), Vector3(28, 0, -42), 8)


func _kurbel2() -> Dictionary:
	if not Game.knows("shoot"):
		return {"lines": [
			["kurbel", "Ganz schön hoch, was? Ich hab den Aufzug genommen."],
			["pip", "Hier gibt's einen AUFZUG?!"],
			["kurbel", "Hier oben lernt ihr den MUTTERN-SPUCKER. Drückt K oder Rechtsklick – dann spuckt Pip eine Mutter geradeaus."],
			["kurbel", "Muttern findet ihr überall auf der Insel. Hier, zehn Stück für den Anfang."],
			["kurbel", "Seht ihr die drei Zielscheiben auf den Felssäulen? Trefft alle drei!"],
		], "done": func():
			Game.learn("shoot")
			Game.add_nuts(10)
			Audio.jingle("jingle_learn")
			Game.main.hud_toast("Neuer Move: Muttern-Spucker!", 2.6)
			Game.save_game()}
	if not Game.has("level1:g_targets"):
		return {"lines": [["kurbel", "Dreht euch zu einer Zielscheibe und spuckt! Zielen ist alles, sagte mein Großvater. Der hat nie getroffen."]]}
	return {"lines": [["kurbel", "Prima Schütze, der Kleine! Habt ihr schon die schwebende Insel im Südwesten gesehen?"]]}


func on_target(_tag: String) -> void:
	var n := 0
	for i in 3:
		if Game.flag("tg_t%d" % (i + 1)):
			n += 1
	if n >= 3:
		gear_reveal("targets", Vector3(0, C_TOP + 1.2, -66), "Alle Zielscheiben getroffen!")
	else:
		Game.main.hud_toast("Treffer! %d/3" % n, 1.4)


func on_boulder(_tag: String) -> void:
	gear_reveal("boulder", at(19, -48, 1.4), "Hinter dem Felsen lag etwas!")


# ------------------------------------------------------------------ See

func _lake() -> void:
	var bottom := h(-40, -10)
	gear("lake", Vector3(-40, bottom + 1.3, -10))
	screw_ring("rusty", Vector3(-40, 0, -10), 6.0, 8, true, 1.2)
	for i in 8:
		var a := deg_to_rad(-20.0 + i * 22.0)
		var p := Vector2(-40, -10) + Vector2(cos(a), sin(a)) * 16.5
		screw("bruno", at(p.x, p.y, 1.0))
	B.cyl(self, 0.3, 0.3, 2.0, B.mat(B.WOOD), Vector3(-40, bottom + 1.0, -10) + Vector3(2.2, 0, 0))
	sign_post(-24, 4, "Tiefer See", 45)


# ------------------------------------------------------------------ Schwebende Insel

func _float_island() -> void:
	var pad_pos := at(-25, 45)
	prop("spring_pad", pad_pos, "float", {"power": 30.0})
	var top := pad_pos.y + 12.0
	var c := Vector3(-25, top, 37)
	cplat(c - Vector3(0, 0.5, 0), 6.0, 1.0, Color(0.7, 0.5, 0.35), "dirt", Color(0.45, 0.82, 0.3))
	B.cone(self, 6.0, 7.0, B.tmat("rock", Color(0.75, 0.6, 0.45), 0.4), c - Vector3(0, 4.5, 0), Vector3(180, 0, 0), 14)
	gear("float", c + Vector3(0, 0.6, 0))
	screw_ring("rusty", c, 4.0, 8, false, 0)
	mushroom_on(c + Vector3(3.5, 0, -3), 0.8)


func mushroom_on(p: Vector3, s: float) -> void:
	var t := Node3D.new()
	t.position = p
	add_child(t)
	B.cyl(t, 0.35 * s, 0.45 * s, 1.4 * s, B.mat(Color(1, 0.95, 0.85)), Vector3(0, 0.7 * s, 0))
	B.sphere(t, 1.1 * s, Color(0.95, 0.25, 0.2), Vector3(0, 1.5 * s, 0), Vector3(1, 0.55, 1))


# ------------------------------------------------------------------ Brunos Käfig

func _bruno_cage() -> void:
	prop("tag_barrel", at(-60, 36), "tag2")
	screw_ring("bruno", at(-55, 45), 8.5, 10)
	screw_line("bruno", Vector3(-45, 0, 35), Vector3(-15, 0, 25), 8)
	if Game.flag("bruno_free"):
		return
	cage = prop("cage", at(-55, 45), "cage")
	var bruno := CharModels.bruno()
	bruno.name = "CagedBruno"
	cage.add_child(bruno)
	bruno.position = Vector3(0, 0.4, 0)
	bruno.rotation.y = PI * 0.75
	prop("switch", at(-48, 50), "cage", {"persist": false})


func on_switch(tag: String) -> void:
	if tag == "cage":
		if not cage or Game.flag("bruno_free") or cage.get_meta("opening", false):
			return
		cage.set_meta("opening", true)
		cage.open_cage()
		Audio.jingle("jingle_door")
		get_tree().create_timer(1.3).timeout.connect(func():
			Game.main.dialogue([
				["bruno", "RUSTY! Endlich! Diese Blechelster hat mich eingesperrt, als ich Pilze gesammelt hab!"],
				["rusty", "Bruno! Halt durch, wir holen dich – äh. Du bist ja schon draußen."],
				["pip", "Na toll, noch ein Dachs. Und wer schleppt mich jetzt rum? … Ihr beide? Abwechselnd?"],
				["bruno", "Mit mir flatterst du dir die Federn aus dem Hintern, Kleiner. Ich bin ein Kraftpaket!"],
				["bruno", "Dafür zertrümmere ich Felsen und buddle, wo es was zu buddeln gibt. Und die BLAUEN Schrauben sind meine!"],
			], func():
				Game.state.unlocked_chars["bruno"] = true
				Game.set_flag("bruno_free")
				Game.save_game()
				var cb := cage.get_node_or_null("CagedBruno")
				if cb:
					B.poof(self, cb.global_position + Vector3(0, 1, 0), Color(0.5, 0.75, 1.0), 26, 0.6)
					cb.queue_free()
				Game.main.hud_toast("Bruno gehört jetzt zur Familie! Wechsle am TAUSCH-Fass.", 3.2)))
		return
	if tag in ["s1", "s2", "s3"]:
		var n := 0
		for k in ["s1", "s2", "s3"]:
			if Game.flag("sw_" + k):
				n += 1
		if n >= 3:
			gear_reveal("switches", at(62, 40, 1.4), "Die Sandburg spuckt ein Zahnrad aus!")
		else:
			Game.main.hud_toast("Schalter %d/3" % n, 1.4)


# ------------------------------------------------------------------ Bürgermeister Muschel

func _muschel() -> void:
	var hp := at(52, 34)
	var hs := Node3D.new()
	hs.position = hp
	add_child(hs)
	var body := StaticBody3D.new()
	hs.add_child(body)
	for k in 4:
		B.mi(B.sphere_mesh(4.0 - k * 0.85, 16), B.mat(Color(1.0, 0.8 - k * 0.07, 0.78)), body, Vector3(k * 0.4, 2.6 + k * 2.0, k * 0.3))
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = 4.0
	cs.shape = sh
	cs.position.y = 2.6
	body.add_child(cs)
	B.cyl(hs, 1.3, 1.3, 0.3, B.tmat("wood", Color(0.6, 0.4, 0.25), 0.8), Vector3(-1.8, 1.3, -3.2), Vector3(90, -30, 0), 14)
	B.label3d(hs, "RATHAUS", Vector3(0, 11.5, 0), 70, Color(1, 0.7, 0.6))
	npc("muschel", at(45, 27), _muschel_talk, PI * 0.8)
	fence(Vector3(36, 0, 16), Vector3(58, 0, 16), 8)
	robot(at(58.5, 35.5, 0.05), Color(0.6, 0.4, 1.0))
	screw_line("rusty", Vector3(20, 0, 50), Vector3(40, 0, 40), 8)
	screw_line("bruno", Vector3(38, 0, 50), Vector3(56, 0, 58), 8)
	if not Game.flag("plague_done") and not Game.has("level1:g_muschel"):
		for p in [Vector2(40, 20), Vector2(48, 20), Vector2(56, 24), Vector2(42, 38), Vector2(50, 42)]:
			enemy("kaefer", at(p.x, p.y), "plage")


func _muschel_talk() -> Dictionary:
	if Game.has("level1:g_muschel") or Game.flag("muschel_gave"):
		return {"lines": [["muschel", "Danke nochmal, ihr Helden! Und lasst euch von dieser Blechelster nichts gefallen."]]}
	if Game.flag("plague_done"):
		return {"lines": [
			["muschel", "Mein Vorgarten ist wieder rostfrei! Herrlich! Ich kann endlich wieder Sand harken."],
			["muschel", "Hier, das hat mir die Flut angespült. Glänzt schön, aber ich hab ja schon ein Haus."],
		], "done": func():
			Game.set_flag("muschel_gave")
			gear_reveal("muschel", at(46, 23, 1.4), "")}
	return {"lines": [
		["muschel", "Guten Tag, junger Dachs! Bürgermeister Muschel, sehr erfreut. Ganz schrecklich, ganz schrecklich!"],
		["muschel", "Rostkäfer haben meinen Vorgarten besetzt! Fünf Stück! Sie fressen meine Muschelbeete."],
		["pip", "Muschelbeete? Was wächst denn da?"],
		["muschel", "Na, Muscheln! – Werft die Käfer raus, dann gibt's eine Belohnung."],
	]}


func on_enemy_killed(tag: String) -> void:
	if tag == "plage":
		plague_killed += 1
		if plague_killed >= 5:
			Game.set_flag("plague_done")
			Game.main.hud_toast("Muschels Garten ist käferfrei! Sprich mit ihm.", 2.6)
		else:
			Game.main.hud_toast("Rostkäfer %d/5" % plague_killed, 1.2)


# ------------------------------------------------------------------ Strand-Schalter & Sandburg

func _beach_switches() -> void:
	prop("switch", at(62, 12), "s1")
	prop("switch", at(70, 30), "s2")
	prop("switch", at(56, 54), "s3")
	var sp := at(66, 44)
	var sandc := B.tmat("sand", Color(0.98, 0.85, 0.55), 0.5)
	B.static_box(self, sp + Vector3(0, 1.5, 0), Vector3(7, 3, 7), sandc)
	for s in [[-3, -3], [3, -3], [-3, 3], [3, 3]]:
		B.static_cyl(self, sp + Vector3(s[0], 2.5, s[1]), 1.3, 5.0, sandc, 12)
		B.cone(self, 1.5, 1.6, sandc, sp + Vector3(s[0], 5.8, s[1]), Vector3.ZERO, 12)
	B.static_cyl(self, sp + Vector3(0, 4.5, 0), 1.8, 3.0, sandc, 12)
	B.cone(self, 2.0, 2.2, sandc, sp + Vector3(0, 7.1, 0), Vector3.ZERO, 12)
	B.box(self, Vector3(0.05, 1.0, 0.7), B.RED, sp + Vector3(0, 8.6, 0.35))
	B.cyl(self, 0.04, 0.04, 1.4, B.mat(B.WOOD), sp + Vector3(0, 8.6, 0))
	B.eyes(self, sp + Vector3(0, 2.0, -3.55), 1.0, 0.55, 0)
	B.label3d(self, "3 SCHALTER?", sp + Vector3(0, 10.0, 0), 60, Color(1, 0.9, 0.5))


# ------------------------------------------------------------------ Sonstiges

func _misc() -> void:
	prop("dig_pad", at(25, 20), "x")
	B.box(self, Vector3(3.0, 0.08, 0.5), B.RED, at(25, 20, 0.08), Vector3(0, 45, 0))
	B.box(self, Vector3(3.0, 0.08, 0.5), B.RED, at(25, 20, 0.08), Vector3(0, -45, 0))
	screw_ring("bruno", at(25, 20), 5.0, 8)
	prop("bonus_barrel", at(24, 60), "bonus", {"yaw": 200})
	mushroom(-20, 22, 2.2)
	robot(Vector3(-20, h(-20, 22) - 0.1 + 1.95 * 2.2 + 0.05, 22), Color(0.3, 0.9, 0.4))
	robot(at(-66, 66, 0.05), Color(0.3, 0.6, 1.0))
	for p in [Vector2(5, 60), Vector2(-30, 10), Vector2(35, -15), Vector2(-45, 30), Vector2(50, 10), Vector2(0, -44)]:
		spawn_pickup("oil", "", at(p.x, p.y, 0.3))
	spawn_pickup("nut", "", at(20, -18, 0.3))
	spawn_pickup("nut", "", at(-12, 50, 0.3))
	for e in [["kaefer", 10, 50], ["kaefer", -10, 36], ["kaefer", 30, 2], ["kaefer", -15, -24], ["kaefer", 52, -8],
			["springer", 20, -24], ["springer", -32, 26], ["springer", 12, -36], ["springer", -50, 5]]:
		enemy(e[0], at(e[1], e[2]))


func on_dig(_tag: String) -> void:
	Game.set_flag("dug_x")
	gear_reveal("dig", at(25, 20, 1.5), "Bruno hat etwas ausgebuddelt!")


func _restore_pending() -> void:
	# Bereits verdiente, aber noch nicht eingesammelte Zahnräder wieder hinlegen
	if Game.count("robot", world_id) >= 5 and not Game.has("level1:g_robots"):
		gear("robots", robot_gear_pos)
	if Game.flag("sw_s1") and Game.flag("sw_s2") and Game.flag("sw_s3") and not Game.has("level1:g_switches"):
		gear("switches", at(62, 40, 1.4))
	if Game.flag("tg_t1") and Game.flag("tg_t2") and Game.flag("tg_t3") and not Game.has("level1:g_targets"):
		gear("targets", Vector3(0, C_TOP + 1.2, -66))
	if Game.flag("bd_cave") and not Game.has("level1:g_boulder"):
		gear("boulder", at(19, -48, 1.4))
	if Game.flag("dug_x") and not Game.has("level1:g_dig"):
		gear("dig", at(25, 20, 1.5))
	if Game.flag("muschel_gave") and not Game.has("level1:g_muschel"):
		gear("muschel", at(46, 23, 1.4))


func _decor() -> void:
	for i in 22:
		var a := TAU * i / 22.0 + 0.1
		var r := 72.0 + sin(i * 2.3) * 3.0
		var p := Vector2(cos(a), sin(a)) * r
		if Vector2(p.x, p.y - (-62)).length() < 24.0 or Vector2(p.x - 66, p.y - 44).length() < 8.0:
			continue
		if h(p.x, p.y) > 1.0:
			palm(p.x, p.y, 1.0 + sin(i * 1.7) * 0.2)
	for tr in [[-10, 20, 1.2, 0], [12, 30, 1.1, 1], [-35, 50, 1.3, 2], [30, 30, 1.0, 0], [-60, 15, 1.2, 3], [-15, -35, 1.3, 3],
			[25, -10, 1.2, 0], [-58, -30, 1.3, 3], [60, -20, 1.1, 1], [-20, 62, 1.0, 0], [35, 48, 1.1, 2]]:
		tree(tr[0], tr[1], tr[2], tr[3])
	mushroom(15, 40, 1.2, Color(0.95, 0.7, 0.2))
	mushroom(-48, 55, 1.4, Color(0.6, 0.4, 0.95))
	mushroom(8, -28, 1.0)
	for r in [[30, 70, 1.4], [-40, 70, 1.6], [45, -45, 1.5], [-70, -10, 1.8], [65, 0, 1.2], [-30, -40, 1.4]]:
		rock(r[0], r[1], r[2])
	scatter_grass(1600, Rect2(-75, -75, 150, 150), func(x, z, y): return y > 2.4 and y < 9.0 and Vector2(x + 40, z + 10).length() > 18.0)


func on_enter() -> void:
	if not Game.flag("l1_intro"):
		Game.set_flag("l1_intro")
		get_tree().create_timer(0.7).timeout.connect(func():
			Game.main.dialogue([
				["pip", "Klapperklippen! Riecht nach Salzwasser, Sonnencreme und … Rost."],
				["rusty", "Hier sollen zehn goldene Zahnräder versteckt sein. Und Bruno ist seit gestern verschwunden …"],
				["pip", "Der taucht schon wieder auf. Der taucht IMMER wieder auf. Meistens zum Essen."],
			]))


func _process(delta: float) -> void:
	super._process(delta)
	if windmill_sails:
		windmill_sails.rotation.z += delta * 0.6
