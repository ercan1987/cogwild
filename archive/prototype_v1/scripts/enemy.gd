extends Node3D
## Gegner: Rostkäfer (krabbeln & verfolgen) und Sprungfeder-Bots (hüpfen).

var kind := "kaefer"
var home := Vector3.ZERO
var tag := ""
var world: Node3D
var t := 0.0
var target := Vector3.ZERO
var retarget := 0.0
var vy := 0.0
var hop_t := 0.0
var dead := false
var parts := {}
var model: Node3D
var hit_radius := 1.2
var speed := 3.2


func setup(k: String, pos: Vector3, w: Node3D, tg := "") -> Node3D:
	kind = k
	home = pos
	position = pos
	world = w
	tag = tg
	return self


func _ready() -> void:
	add_to_group("hittable")
	add_to_group("poundable")
	add_to_group("enemy")
	model = Node3D.new()
	add_child(model)
	t = randf() * 10.0
	target = home
	if kind == "kaefer":
		_build_beetle()
	else:
		_build_spring()


func _build_beetle() -> void:
	var shell := B.sphere(model, 0.6, B.RUST, Vector3(0, 0.45, 0.1), Vector3(1.0, 0.7, 1.2))
	for k in 5:
		B.sphere(shell, 0.12, Color(0.45, 0.2, 0.1), Vector3(randf_range(-0.35, 0.35), 0.45, randf_range(-0.4, 0.4)), Vector3(1, 0.4, 1))
	B.box(model, Vector3(0.04, 0.05, 1.2), B.mat(Color(0.35, 0.15, 0.08)), Vector3(0, 0.88, 0.1))
	var head := Node3D.new()
	head.position = Vector3(0, 0.45, -0.65)
	model.add_child(head)
	parts.head = head
	B.sphere(head, 0.3, Color(0.3, 0.22, 0.2))
	B.eyes(head, Vector3(0, 0.12, -0.2), 0.11, 0.1, 30)
	for s in [-1, 1]:
		B.cone(head, 0.05, 0.3, Color(0.9, 0.85, 0.7), Vector3(0.12 * s, -0.12, -0.3), Vector3(-80, 0, 20 * s), 6)
	var legs := []
	for s in [-1, 1]:
		for k in 3:
			var l := Node3D.new()
			l.position = Vector3(0.45 * s, 0.35, -0.3 + k * 0.35)
			model.add_child(l)
			B.cyl(l, 0.04, 0.04, 0.45, Color(0.2, 0.12, 0.1), Vector3(0.18 * s, -0.15, 0), Vector3(0, 0, 55 * s))
			legs.append(l)
	parts.legs = legs
	speed = 3.4


func _build_spring() -> void:
	for k in 5:
		B.mi(B.torus_mesh(0.18, 0.3), B.shiny(Color(0.75, 0.75, 0.8)), model, Vector3(0, 0.15 + k * 0.14, 0))
	var head := Node3D.new()
	head.position = Vector3(0, 1.05, 0)
	model.add_child(head)
	parts.head = head
	B.sphere(head, 0.42, B.shiny(Color(0.85, 0.3, 0.25)))
	B.eye(head, Vector3(0, 0.08, -0.33), 0.2, 15)
	B.cone(head, 0.1, 0.3, B.shiny(B.RUST), Vector3(0, 0.45, 0))
	hit_radius = 1.4
	speed = 5.0


func _physics_process(delta: float) -> void:
	if dead:
		return
	t += delta
	var p := get_tree().get_first_node_in_group("player") as Node3D
	var to_p := Vector3.ZERO
	var dist := 1e9
	if p:
		to_p = p.global_position - global_position
		to_p.y = 0
		dist = to_p.length()
	var chasing: bool = false
	if p:
		chasing = dist < 10.0 and absf(p.global_position.y - global_position.y) < 4.0
	if (global_position - home).length() > 14.0:
		chasing = false
		target = home
	retarget -= delta
	if not chasing and retarget <= 0.0:
		retarget = 2.0 + randf() * 2.0
		target = home + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5))
	var goal: Vector3 = p.global_position if chasing else target
	var dir := goal - global_position
	dir.y = 0
	var gy: float = world.ground_y(global_position)
	if kind == "kaefer":
		if dir.length() > 0.3:
			var mv := dir.normalized() * (speed * (1.35 if chasing else 0.6)) * delta
			var np := global_position + mv
			if not world.is_blocked(np):
				global_position = np
			model.rotation.y = lerp_angle(model.rotation.y, atan2(-dir.x, -dir.z), delta * 6.0)
		global_position.y = gy
		var legs: Array = parts.get("legs", [])
		for i in legs.size():
			(legs[i] as Node3D).rotation.x = sin(t * 14.0 + i) * 0.5
		model.position.y = absf(sin(t * 14.0)) * 0.05
	else:
		hop_t -= delta
		var on_ground := global_position.y <= gy + 0.01
		if on_ground:
			global_position.y = gy
			vy = 0.0
			model.scale = model.scale.lerp(Vector3(1.2, 0.7, 1.2), delta * 8.0)
			if hop_t <= 0.0:
				hop_t = 1.1 + randf() * 0.5
				vy = 9.0
				model.scale = Vector3(0.8, 1.3, 0.8)
				Audio.sfx_at("spring", global_position, 1.3, -6.0)
		else:
			model.scale = model.scale.lerp(Vector3.ONE, delta * 6.0)
			if dir.length() > 0.3:
				var np2 := global_position + dir.normalized() * speed * (1.0 if chasing else 0.5) * delta
				if not world.is_blocked(np2):
					global_position.x = np2.x
					global_position.z = np2.z
		vy -= 25.0 * delta
		global_position.y = maxf(global_position.y + vy * delta, gy)
		model.rotation.y = lerp_angle(model.rotation.y, atan2(-dir.x, -dir.z), delta * 5.0)
	# Berührungsschaden
	if p and dist < 1.15 and absf(p.global_position.y - global_position.y) < 1.4:
		if p.is_attacking():
			hit(p, "touch")
		else:
			p.hurt(global_position, 1)


func hit(_by: Node, _kind: String) -> void:
	if dead:
		return
	if _kind == "touch" and not _by.is_attacking():
		return
	die()


func pound(_by: Node) -> void:
	die()


func die() -> void:
	if dead:
		return
	dead = true
	remove_from_group("hittable")
	remove_from_group("poundable")
	Audio.sfx_at("bonk", global_position)
	Audio.sfx_at("enemy_die", global_position)
	var tw := create_tween()
	tw.tween_property(model, "position:y", 1.5, 0.25).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(model, "rotation:z", PI, 0.25)
	tw.tween_callback(func():
		B.poof(get_parent(), global_position + Vector3(0, 1.2, 0), Color(0.75, 0.4, 0.2, 0.9), 20, 0.45)
		var r := randf()
		if r < 0.3:
			world.spawn_pickup("oil", "", global_position + Vector3(0, 0.3, 0))
		elif r < 0.6 and Game.knows("shoot"):
			world.spawn_pickup("nut", "", global_position + Vector3(0, 0.3, 0))
		if world.has_method("on_enemy_killed"):
			world.on_enemy_killed(tag)
		queue_free())
