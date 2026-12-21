extends Area3D
## Sammelobjekte: Goldenes Zahnrad, Schraube (figurenfarbig), Aufzieh-Roboter, Ölkännchen, Muttern.

var kind := "screw"
var uid := ""
var owner_char := "rusty"
var color := Color.WHITE
var visual: Node3D
var base_y := 0.0
var t := 0.0
var taken := false
var help_t := 0.0
var parts := {}


func setup(k: String, id: String, pos: Vector3, extra := {}) -> Area3D:
	kind = k
	uid = id
	position = pos
	owner_char = extra.get("char", "rusty")
	color = extra.get("color", Color.WHITE)
	return self


func _ready() -> void:
	if uid != "" and Game.has(uid):
		queue_free()
		return
	collision_layer = 0
	collision_mask = 2
	monitoring = true
	monitorable = false
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = 1.0 if kind != "gear" else 1.3
	cs.shape = sh
	add_child(cs)
	visual = Node3D.new()
	add_child(visual)
	base_y = position.y
	t = randf() * 10.0
	match kind:
		"gear":
			var g := B.make_gear(visual, 0.75, B.GOLD)
			g.position.y = 0.6
			B.sparkles(visual, Color(1, 0.95, 0.5), 1.0).position.y = 0.6
			B.eye(g, Vector3(-0.18, 0.05, -0.22), 0.13)
			B.eye(g, Vector3(0.18, 0.05, -0.22), 0.13)
		"screw":
			var c: Color = Game.char_color(owner_char)
			var s := B.make_screw(visual, c)
			s.position.y = 0.5
			s.scale = Vector3.ONE * 1.1
		"robot":
			var r := CharModels.robot(color)
			visual.add_child(r)
			parts = r.get_meta("parts")
			help_t = randf() * 3.0
		"oil":
			var o := Node3D.new()
			visual.add_child(o)
			o.position.y = 0.4
			B.cyl(o, 0.28, 0.33, 0.45, B.shiny(Color(0.2, 0.75, 0.35)))
			B.cone(o, 0.22, 0.25, B.shiny(Color(0.2, 0.75, 0.35)), Vector3(0, 0.35, 0))
			B.cyl(o, 0.04, 0.06, 0.5, B.shiny(Color(0.7, 0.7, 0.75)), Vector3(0, 0.38, -0.25), Vector3(60, 0, 0))
			B.mi(B.torus_mesh(0.03, 0.12), B.shiny(Color(0.7, 0.7, 0.75)), o, Vector3(0, 0.1, 0.32), Vector3(0, 0, 90))
			B.label3d(o, "+", Vector3(0, 0.05, -0.34), 70, Color(1, 1, 0.6)).billboard = BaseMaterial3D.BILLBOARD_DISABLED
		"bonuscog":
			var bc := B.make_gear(visual, 0.45, Color(0.95, 0.55, 0.2))
			bc.position.y = 0.5
		"nut":
			for k in 3:
				var n := B.make_nut(visual)
				n.position = Vector3((k - 1) * 0.35, 0.45 + (k % 2) * 0.2, 0)
	body_entered.connect(_on_body)


func _process(delta: float) -> void:
	if taken:
		return
	t += delta
	match kind:
		"gear":
			visual.rotation.y += delta * 2.0
			visual.position.y = sin(t * 2.0) * 0.18
		"screw":
			visual.rotation.y += delta * 3.0
			visual.position.y = sin(t * 3.0) * 0.12
			# Schrauben anderer Figuren blasser darstellen
			visual.scale = Vector3.ONE * (1.0 if Game.cur_char() == owner_char else 0.7)
		"robot":
			var hop := absf(sin(t * 5.0))
			visual.position.y = hop * 0.25
			if parts.has("key"):
				parts.key.rotation.z += delta * 6.0
			if parts.has("arm_l"):
				parts.arm_l.rotation.z = -0.5 - sin(t * 10.0) * 0.6
				parts.arm_r.rotation.z = 0.5 + sin(t * 10.0) * 0.6
			var p := get_tree().get_first_node_in_group("player") as Node3D
			if p:
				var d := p.global_position - global_position
				visual.rotation.y = lerp_angle(visual.rotation.y, atan2(-d.x, -d.z), delta * 3.0)
				help_t -= delta
				if help_t <= 0.0 and d.length() < 28.0:
					help_t = 3.5 + randf() * 2.0
					Audio.sfx_at("robot_help", global_position, 0.9 + randf() * 0.3)
		"bonuscog":
			visual.rotation.y += delta * 4.0
			visual.position.y = sin(t * 4.0) * 0.15
		"oil", "nut":
			visual.rotation.y += delta * 1.5
			visual.position.y = sin(t * 2.5) * 0.1


func _on_body(body: Node) -> void:
	if taken or not body.is_in_group("player"):
		return
	match kind:
		"screw":
			if Game.cur_char() != owner_char:
				return
			taken = true
			Game.collect(uid, "screw")
			Game.screw_streak += 1
			Game.screw_streak_t = 1.2
			Audio.sfx("screw", 1.0 + minf(Game.screw_streak, 12) * 0.059, -2.0)
			B.poof(get_parent(), global_position + Vector3(0, 0.5, 0), Game.char_color(owner_char), 6, 0.2)
			if Game.main:
				Game.main.hud_show("screw")
			if Game.screws_total() % 10 == 0:
				Game.save_game()
			queue_free()
		"gear":
			taken = true
			Game.collect(uid, "gear")
			Audio.jingle("jingle_gear")
			B.poof(get_parent(), global_position + Vector3(0, 0.6, 0), Color(1, 0.9, 0.4, 0.9), 30, 0.5)
			if Game.main:
				Game.main.hud_show("gear")
			var w := get_tree().get_first_node_in_group("world")
			body.celebrate(w.gear_collected.bind(uid) if w else Callable())
			body.call_deferred("hold_gear")
			queue_free()
		"robot":
			taken = true
			Game.collect(uid, "robot")
			Audio.jingle("jingle_robot")
			if Game.main:
				Game.main.hud_show("robot")
			var tw2 := create_tween()
			tw2.tween_property(visual, "position:y", 3.0, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			tw2.parallel().tween_property(visual, "rotation:y", TAU * 3.0, 0.7)
			tw2.tween_callback(func():
				B.poof(get_parent(), global_position + Vector3(0, 3.0, 0), color, 24, 0.45)
				var w2 := get_tree().get_first_node_in_group("world")
				if w2 and w2.has_method("on_robot"):
					w2.on_robot()
				queue_free())
		"bonuscog":
			taken = true
			B.poof(get_parent(), global_position + Vector3(0, 0.5, 0), Color(1, 0.7, 0.3), 8, 0.3)
			var wb := get_tree().get_first_node_in_group("world")
			if wb:
				wb.bonus_cog()
			queue_free()
		"oil":
			if Game.hp >= Game.state.max_hp:
				return
			taken = true
			Game.heal(1)
			Audio.sfx("oil")
			if Game.main:
				Game.main.hud_show("hp")
			queue_free()
		"nut":
			taken = true
			Game.add_nuts(5)
			Audio.sfx("nut")
			if Game.main:
				Game.main.hud_show("nut")
			queue_free()
