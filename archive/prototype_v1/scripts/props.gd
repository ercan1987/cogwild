extends Node3D
## Interaktive Objekte: Figuren-Pads, Fässer, Tore, Schalter, Zielscheiben, Felsen, Käfig, Spielautomat, Warp.
## kind bestimmt das Verhalten.

var kind := ""
var tag := ""
var need := 0
var target_world := ""
var target_spawn := ""
var interact_radius := 2.8
var hit_radius := 1.3
var world: Node3D
var done := false
var t := 0.0
var area: Area3D
var vis: Node3D
var label: Label3D
var extra := {}
var _player_inside := false


func setup(k: String, pos: Vector3, w: Node3D, tg := "", opts := {}) -> Node3D:
	kind = k
	position = pos
	world = w
	tag = tg
	extra = opts
	need = opts.get("need", 0)
	target_world = opts.get("world", "")
	target_spawn = opts.get("spawn", "")
	rotation.y = deg_to_rad(opts.get("yaw", 0.0))
	return self


func _ready() -> void:
	vis = Node3D.new()
	add_child(vis)
	match kind:
		"spring_pad", "dig_pad":
			_build_pad()
		"tag_barrel", "bonus_barrel":
			_build_barrel()
		"screw_gate":
			_build_screw_gate()
		"gear_door":
			_build_gear_door()
		"switch":
			_build_switch()
		"target":
			_build_target()
		"boulder":
			_build_boulder()
		"cage":
			_build_cage()
		"cabinet":
			_build_cabinet()
		"warp":
			_build_warp()


func _make_area(r: float, h := 2.0) -> void:
	area = Area3D.new()
	area.collision_layer = 0
	area.collision_mask = 2
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = r
	sh.height = h
	cs.shape = sh
	cs.position.y = h * 0.5
	area.add_child(cs)
	add_child(area)
	area.body_entered.connect(_on_enter)
	area.body_exited.connect(_on_exit)


# ------------------------------------------------------------------ Figuren-Pads (DK64-Stil)

func _build_pad() -> void:
	var ch := "rusty" if kind == "spring_pad" else "bruno"
	var c: Color = Game.char_color(ch)
	B.static_cyl(self, Vector3(0, 0.12, 0), 1.3, 0.24, B.mat(Color(0.5, 0.5, 0.55)), 20)
	B.cyl(vis, 1.05, 1.05, 0.06, B.mat(c, 0.6, 0.6), Vector3(0, 0.27, 0), Vector3.ZERO, 20)
	if kind == "spring_pad":
		for k in 3:
			B.mi(B.torus_mesh(0.12, 0.3), B.shiny(Color(0.85, 0.85, 0.9)), vis, Vector3(0, 0.38 + k * 0.1, 0))
		B.label3d(vis, "R", Vector3(0, 1.4, 0), 90, c)
	else:
		B.cyl(vis, 0.06, 0.06, 0.8, B.mat(B.WOOD), Vector3(0, 0.7, 0), Vector3(0, 0, 20))
		B.box(vis, Vector3(0.35, 0.4, 0.06), B.shiny(Color(0.7, 0.7, 0.75)), Vector3(-0.15, 0.35, 0), Vector3(0, 0, 20))
		B.label3d(vis, "G", Vector3(0, 1.4, 0), 90, c)
		add_to_group("interactable")
		interact_radius = 2.2
	_make_area(1.2, 1.5)


func try_launch(p: Node) -> bool:
	if kind != "spring_pad":
		return false
	if p.char_id != "rusty":
		Game.main.hud_toast("Nur Rusty & Pip können dieses Pad nutzen!", 1.6)
		return false
	p.super_jump(extra.get("power", 30.0))
	B.poof(get_parent(), global_position + Vector3(0, 0.4, 0), Color(1, 1, 0.7, 0.9), 14, 0.4)
	return true


# ------------------------------------------------------------------ Fässer

func _build_barrel() -> void:
	var wood := B.tmat("wood", Color(0.75, 0.5, 0.28), 0.6)
	B.static_cyl(self, Vector3(0, 0.9, 0), 0.85, 1.8, wood, 16, 0.75)
	for y in [0.25, 1.55]:
		B.cyl(vis, 0.86, 0.86, 0.12, B.shiny(Color(0.5, 0.5, 0.55)), Vector3(0, y, 0), Vector3.ZERO, 16)
	if kind == "tag_barrel":
		var i := 0
		for ch in Game.CHARS:
			var c: Color = Game.CHARS[ch].color
			var a := TAU * i / 4.0
			var m := B.sphere(vis, 0.24, c, Vector3(sin(a) * 0.8, 0.95, cos(a) * 0.8), Vector3(1, 1, 0.3))
			m.rotation.y = a
			i += 1
		label = B.label3d(vis, "TAUSCH", Vector3(0, 2.4, 0), 60, Color(1, 0.95, 0.6))
	else:
		label = B.label3d(vis, "BONUS", Vector3(0, 2.4, 0), 70, Color(1, 0.85, 0.2))
		B.sparkles(vis, Color(1, 0.9, 0.3), 1.2).position.y = 1.2
	add_to_group("interactable")
	interact_radius = 2.4


# ------------------------------------------------------------------ Schrauben-Tor

func _build_screw_gate() -> void:
	var flag := "gate_" + tag
	var stone := B.tmat("brick", Color(0.75, 0.68, 0.6), 0.5)
	B.static_box(self, Vector3(-3.4, 3.0, 0), Vector3(1.6, 6.0, 1.6), stone)
	B.static_box(self, Vector3(3.4, 3.0, 0), Vector3(1.6, 6.0, 1.6), stone)
	B.static_box(self, Vector3(0, 6.6, 0), Vector3(8.4, 1.4, 1.8), stone)
	var door := B.static_box(self, Vector3(0, 2.5, 0), Vector3(5.2, 5.0, 0.6), B.tmat("wood", Color(0.7, 0.45, 0.25), 0.5))
	door.name = "Door"
	var sc := B.make_screw(door, Game.char_color("rusty"))
	sc.position = Vector3(-0.9, 0.9, -0.4)
	sc.rotation_degrees.x = 90
	sc.scale = Vector3.ONE * 2.0
	label = B.label3d(door, str(need), Vector3(0.7, 0.9, -0.45), 150, Color(1, 0.9, 0.3))
	label.billboard = BaseMaterial3D.BILLBOARD_DISABLED
	label.rotation_degrees.y = 180
	B.eyes(door, Vector3(0, 1.9, -0.35), 0.7, 0.32, 0)
	if Game.flag(flag):
		door.position.y = -2.4
		done = true


func _check_gate() -> void:
	if done:
		return
	var p := get_tree().get_first_node_in_group("player") as Node3D
	if not p or p.global_position.distance_to(global_position) > 6.0:
		return
	if Game.screws_total() >= need:
		done = true
		Game.set_flag("gate_" + tag)
		Game.save_game()
		var door: Node3D = get_node("Door")
		Audio.jingle("jingle_door")
		var tw := create_tween()
		tw.tween_property(door, "position:y", -2.4, 2.0).set_trans(Tween.TRANS_SINE)
		if Game.main:
			Game.main.hud_toast("Schrauben-Tor geöffnet!", 2.0)
	elif not _player_inside:
		_player_inside = true
		if Game.main:
			Game.main.hud_toast("%d Schrauben nötig – du hast %d." % [need, Game.screws_total()], 2.2)


# ------------------------------------------------------------------ Zahnrad-Tor (Puzzle wie die Bilder-Puzzles)

func _build_gear_door() -> void:
	var flag := "door_" + tag
	var frame := B.tmat("brick", Color(0.85, 0.75, 0.6), 0.4)
	B.static_box(self, Vector3(-4.0, 4.0, 0), Vector3(2.0, 8.0, 2.0), frame)
	B.static_box(self, Vector3(4.0, 4.0, 0), Vector3(2.0, 8.0, 2.0), frame)
	B.static_box(self, Vector3(0, 8.6, 0), Vector3(10.0, 1.6, 2.2), frame)
	# Uhrwerk-Gesicht
	var face := Node3D.new()
	face.name = "Face"
	face.position = Vector3(0, 4.0, 0)
	add_child(face)
	var body := StaticBody3D.new()
	face.add_child(body)
	B.mi(B.cyl_mesh(3.0, 3.0, 0.8, 28), B.shiny(Color(0.85, 0.7, 0.35)), body, Vector3.ZERO, Vector3(90, 0, 0))
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(6.0, 7.6, 0.9)
	cs.shape = bs
	body.add_child(cs)
	B.cyl(face, 2.6, 2.6, 0.84, B.mat(Color(0.98, 0.95, 0.85)), Vector3.ZERO, Vector3(90, 0, 0), 28)
	B.eyes(face, Vector3(0, 0.8, -0.45), 0.9, 0.55, 0)
	B.box(face, Vector3(2.2, 0.35, 0.1), B.mat(Color(0.3, 0.1, 0.1)), Vector3(0, -1.0, -0.45))
	for k in need:
		var slot := B.make_gear(face, 0.45, Color(0.4, 0.35, 0.3), false)
		slot.position = Vector3((k - (need - 1) * 0.5) * 1.1, -1.9, -0.5)
		slot.name = "Slot%d" % k
	label = B.label3d(self, "%d ZAHNRAD" % need if need == 1 else "%d ZAHNRÄDER" % need, Vector3(0, 10.2, 0), 90, Color(1, 0.9, 0.3))
	add_to_group("interactable")
	interact_radius = 5.5
	if Game.flag(flag):
		face.position.y = 11.5
		face.scale = Vector3.ONE * 0.6
		done = true
		label.text = "OFFEN"


func _open_gear_door() -> void:
	done = true
	Game.set_flag("door_" + tag)
	Game.state.flags["spent_gears"] = int(Game.state.flags.get("spent_gears", 0)) + need
	Game.save_game()
	var face: Node3D = get_node("Face")
	var tw := create_tween()
	for k in need:
		var slot: Node3D = face.get_node("Slot%d" % k)
		var gold := B.make_gear(slot, 0.47, B.GOLD)
		gold.scale = Vector3.ZERO
		tw.tween_callback(func(): Audio.sfx("switch"))
		tw.tween_property(gold, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK)
	tw.tween_callback(func(): Audio.jingle("jingle_door"))
	tw.tween_property(face, "rotation:z", TAU, 1.2)
	tw.tween_property(face, "position:y", 11.5, 1.4).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_property(face, "scale", Vector3.ONE * 0.6, 1.4)
	label.text = "OFFEN"


# ------------------------------------------------------------------ Stampf-Schalter

func _build_switch() -> void:
	B.static_cyl(self, Vector3(0, 0.2, 0), 1.2, 0.4, B.mat(Color(0.5, 0.5, 0.55)), 16)
	var btn := Node3D.new()
	btn.name = "Btn"
	btn.position.y = 0.45
	add_child(btn)
	B.cyl(btn, 0.9, 1.0, 0.4, B.shiny(Color(0.95, 0.25, 0.2)), Vector3.ZERO, Vector3.ZERO, 16)
	B.eyes(btn, Vector3(0, 0.25, -0.75), 0.3, 0.17)
	add_to_group("poundable")
	if extra.get("persist", true) and Game.flag("sw_" + tag):
		_press(false)


func pound(_p: Node) -> void:
	if done or kind != "switch":
		if kind == "cage" and not done:
			return
		return
	_press(true)


func _press(fx: bool) -> void:
	done = true
	var btn: Node3D = get_node("Btn")
	btn.position.y = 0.1
	btn.scale = Vector3(1.1, 0.4, 1.1)
	(btn.get_child(0) as MeshInstance3D).material_override = B.shiny(Color(0.3, 0.85, 0.3))
	if fx:
		Audio.sfx("switch")
		if extra.get("persist", true):
			Game.set_flag("sw_" + tag)
		if world and world.has_method("on_switch"):
			world.on_switch(tag)


# ------------------------------------------------------------------ Zielscheibe

func _build_target() -> void:
	var post := B.cyl(vis, 0.12, 0.12, 2.0, B.mat(B.WOOD), Vector3(0, -1.2, 0))
	post.name = "Post"
	var board := Node3D.new()
	board.name = "Board"
	board.position = Vector3(0, 0, 0)
	vis.add_child(board)
	for k in 3:
		B.cyl(board, 1.0 - k * 0.3, 1.0 - k * 0.3, 0.2 + k * 0.02, B.mat([B.RED, B.WHITE, B.RED][k]), Vector3.ZERO, Vector3(90, 0, 0), 20)
	B.eye(board, Vector3(0, 0, -0.18), 0.28, 20)
	add_to_group("hittable")
	hit_radius = 1.2
	if Game.flag("tg_" + tag):
		done = true
		board.rotation_degrees.x = -90
		remove_from_group("hittable")


# ------------------------------------------------------------------ Felsbrocken (nur Bruno)

func _build_boulder() -> void:
	var rock := B.tmat("rock", Color(0.6, 0.55, 0.52), 0.5)
	var body := StaticBody3D.new()
	body.name = "Body"
	add_child(body)
	var r: float = extra.get("r", 2.2)
	B.mi(B.sphere_mesh(r, 10), rock, body, Vector3(0, r * 0.8, 0), Vector3(0, 20, 0), Vector3(1.1, 0.95, 1.0))
	B.mi(B.sphere_mesh(r * 0.5, 8), rock, body, Vector3(r * 0.6, r * 0.4, -r * 0.3))
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = r
	cs.shape = sh
	cs.position.y = r * 0.8
	body.add_child(cs)
	for k in 3:
		B.box(body, Vector3(0.08, r * 0.8, 0.06), B.mat(Color(0.3, 0.25, 0.25)), Vector3(randf_range(-0.6, 0.6), r * 0.9, -r * 0.95), Vector3(0, 0, randf_range(-40, 40)))
	add_to_group("hittable")
	hit_radius = r + 0.9
	if Game.flag("bd_" + tag):
		queue_free()


# ------------------------------------------------------------------ Käfig (Bruno befreien)

func _build_cage() -> void:
	var bars := Node3D.new()
	bars.name = "Bars"
	add_child(bars)
	var metal := B.shiny(Color(0.55, 0.35, 0.25))
	B.static_cyl(self, Vector3(0, 0.2, 0), 2.0, 0.4, metal, 16)
	var top := B.cyl(bars, 2.0, 2.0, 0.3, metal, Vector3(0, 3.6, 0), Vector3.ZERO, 16)
	top.name = "Top"
	for k in 14:
		var a := TAU * k / 14.0
		B.cyl(bars, 0.07, 0.07, 3.4, metal, Vector3(cos(a) * 1.85, 2.0, sin(a) * 1.85))
	var body := StaticBody3D.new()
	bars.add_child(body)
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = 2.0
	sh.height = 3.6
	cs.shape = sh
	cs.position.y = 2.0
	body.add_child(cs)
	B.label3d(bars, "?", Vector3(0, 4.6, 0), 120, Color(1, 0.9, 0.3))


func open_cage() -> void:
	var bars: Node3D = get_node("Bars")
	var tw := create_tween()
	tw.tween_property(bars, "position:y", 9.0, 1.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	tw.tween_callback(bars.queue_free)


# ------------------------------------------------------------------ Spielautomat

func _build_cabinet() -> void:
	var c := Color(0.3, 0.25, 0.75)
	B.static_box(self, Vector3(0, 1.3, 0), Vector3(1.4, 2.6, 1.2), B.shiny(c))
	B.box(vis, Vector3(1.1, 0.8, 0.05), B.mat(Color(0.2, 1.0, 0.6), 0.5, 1.6), Vector3(0, 1.85, -0.62), Vector3(-10, 0, 0))
	B.box(vis, Vector3(1.5, 0.4, 1.0), B.shiny(Color(0.9, 0.85, 0.2)), Vector3(0, 2.75, 0))
	B.box(vis, Vector3(1.3, 0.12, 0.6), B.mat(Color(0.15, 0.12, 0.2)), Vector3(0, 1.2, -0.8))
	B.sphere(vis, 0.09, B.RED, Vector3(-0.3, 1.33, -0.85))
	B.sphere(vis, 0.07, B.BLUE, Vector3(0.2, 1.3, -0.85))
	B.sphere(vis, 0.07, B.GOLD, Vector3(0.4, 1.3, -0.85))
	label = B.label3d(vis, "BOLT BLASTER", Vector3(0, 3.4, 0), 60, Color(0.4, 1.0, 0.8))
	add_to_group("interactable")
	interact_radius = 2.4


# ------------------------------------------------------------------ Warp / Welteingang

func _build_warp() -> void:
	_make_area(extra.get("r", 1.6), 3.0)


func _on_enter(b: Node) -> void:
	if not b.is_in_group("player"):
		return
	match kind:
		"spring_pad":
			b.on_pad = self
		"warp":
			if extra.has("need_flag") and not Game.flag(extra.need_flag):
				return
			if Game.main and extra.get("enabled", true):
				Game.main.go_world(target_world, target_spawn)


func _on_exit(b: Node) -> void:
	if b.is_in_group("player") and b.on_pad == self:
		b.on_pad = null


# ------------------------------------------------------------------ Interaktion & Treffer

func interact(p: Node) -> void:
	match kind:
		"tag_barrel":
			var chars := []
			for c in Game.CHARS:
				if Game.state.unlocked_chars.get(c, false):
					chars.append(c)
			if chars.size() < 2:
				Game.main.hud_toast("Noch niemand zum Tauschen da …", 1.6)
				return
			var i := (chars.find(p.char_id) + 1) % chars.size()
			Game.state.char = chars[i]
			p.set_char(chars[i])
			Game.changed.emit("char")
			Game.main.hud_toast(Game.CHARS[chars[i]].name, 1.5)
		"bonus_barrel":
			if world and world.has_method("start_bonus"):
				world.start_bonus(self)
		"dig_pad":
			if p.char_id != "bruno":
				Game.main.hud_toast("Hier kann nur Bruno buddeln!", 1.6)
				return
			Audio.sfx("dig")
			p.dig_animation(1.4)
			B.poof(get_parent(), global_position, Color(0.6, 0.45, 0.3, 0.9), 26, 0.5)
			get_tree().create_timer(1.4).timeout.connect(func():
				if world and world.has_method("on_dig"):
					world.on_dig(tag))
		"gear_door":
			if done:
				return
			var free_gears := Game.gears() - int(Game.state.flags.get("spent_gears", 0))
			if free_gears >= need:
				Game.main.dialogue([["kurbel", "Das Uhrwerk-Tor! Setz %s ein, dann öffnet es sich." % ("das Zahnrad" if need == 1 else "die Zahnräder")]], _open_gear_door)
			else:
				Game.main.dialogue([["pip", "Das Tor braucht %d goldene Zahnräder. Wir haben nur %d übrig, Fellnase!" % [need, maxi(free_gears, 0)]]])
		"cabinet":
			Game.main.start_arcade()


func hit(by: Node, k: String) -> void:
	match kind:
		"target":
			if done or k != "nut":
				return
			done = true
			remove_from_group("hittable")
			Game.set_flag("tg_" + tag)
			Audio.sfx("switch")
			Audio.sfx_at("bonk", global_position)
			var board: Node3D = vis.get_node("Board")
			var tw := create_tween()
			tw.tween_property(board, "rotation_degrees:x", -90.0, 0.4).set_trans(Tween.TRANS_BOUNCE)
			B.poof(get_parent(), board.global_position, Color(1, 1, 0.8, 0.9), 14, 0.4)
			if world and world.has_method("on_target"):
				world.on_target(tag)
		"boulder":
			if done:
				return
			if by.get("char_id") == "bruno" and k in ["claw", "roll", "pound"]:
				done = true
				Game.set_flag("bd_" + tag)
				Audio.sfx("break")
				var c: Node3D = get_node("Body")
				B.poof(get_parent(), global_position + Vector3(0, 1.5, 0), Color(0.6, 0.55, 0.5, 1), 40, 0.8)
				c.queue_free()
				if world and world.has_method("on_boulder"):
					world.on_boulder(tag)
				queue_free()
			else:
				Audio.sfx("bonk", 0.7)
				if k != "nut" and Game.main:
					Game.main.hud_toast("Viel zu hart! Mit Brunos Fäusten ginge das …", 2.0)


func _process(delta: float) -> void:
	t += delta
	match kind:
		"screw_gate":
			_check_gate()
			if _player_inside:
				var p := get_tree().get_first_node_in_group("player") as Node3D
				if p and p.global_position.distance_to(global_position) > 8.0:
					_player_inside = false
		"bonus_barrel", "tag_barrel":
			vis.rotation.y = sin(t * 1.5) * 0.08
			vis.position.y = absf(sin(t * 2.0)) * 0.08
		"spring_pad":
			vis.scale.y = 1.0 + sin(t * 4.0) * 0.08
		"gear_door":
			if not done:
				var f: Node3D = get_node("Face")
				f.rotation.z = sin(t * 0.8) * 0.04
		"target":
			if not done:
				vis.get_node("Board").rotation.y = sin(t * 1.5) * 0.25
