extends CharacterBody3D
## Das Heldenduo. Banjo-artiges Bewegungsset: Laufen, Springen, Flattern, Salto, Krallenhieb,
## Rolle, Picken, Bohrer-Stampfer, Muttern-Spucken, Schwimmen/Tauchen.

enum S { NORMAL, ATTACK, ROLL, PECK, POUND_SPIN, POUND, POUND_LAND, SHOOT, HURT, CELEBRATE, LOCKED, SWIM, SUPERJUMP, DIG }

const GRAV := 34.0
const MAX_FALL := -40.0

var char_id := "rusty"
var model: Node3D
var visual: Node3D
var parts := {}
var cam: Node3D
var world: Node3D
var state := S.NORMAL
var st_t := 0.0
var facing := 0.0  # Blickrichtung (Yaw des Modells)
var move_dir := Vector3.ZERO
var run_phase := 0.0
var squash := Vector3.ONE
var flutter_t := 0.0
var fluttering := false
var jump_held_t := 0.0
var invuln := 0.0
var peak_y := 0.0
var was_floor := true
var last_safe := Vector3.ZERO
var safe_t := 0.0
var on_pad: Node = null
var shadow: MeshInstance3D
var hit_done := {}
var in_water := false
var under_water := false
var bob_t := 0.0
var coyote := 0.0
var jump_buffer := 0.0
var celebrate_cb: Callable
var hint_node: Node = null
var _spin := 0.0


func _ready() -> void:
	collision_layer = 2
	collision_mask = 1
	floor_snap_length = 0.4
	floor_max_angle = deg_to_rad(50)
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.5
	cap.height = 1.7
	cs.shape = cap
	cs.position = Vector3(0, 0.85, 0)
	add_child(cs)
	visual = Node3D.new()
	add_child(visual)
	shadow = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(1.4, 1.4)
	q.orientation = PlaneMesh.FACE_Y
	shadow.mesh = q
	var sm := StandardMaterial3D.new()
	sm.albedo_texture = B.blob_tex()
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = Color(1, 1, 1, 1)
	shadow.material_override = sm
	shadow.top_level = true
	shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shadow)
	add_to_group("player")
	set_char(Game.cur_char(), false)


func set_char(id: String, fx := true) -> void:
	char_id = id
	if model:
		model.queue_free()
	model = CharModels.build(id)
	visual.add_child(model)
	parts = model.get_meta("parts")
	if fx and is_inside_tree():
		B.poof(get_parent(), global_position + Vector3(0, 1, 0), Color(1, 0.95, 0.6, 0.9), 26, 0.6)
		Audio.sfx("tag")
		squash = Vector3(1.3, 0.7, 1.3)


func is_attacking() -> bool:
	return state in [S.ROLL, S.ATTACK, S.PECK, S.POUND, S.POUND_LAND]


func get_move_dir() -> Vector3:
	return Vector3(velocity.x, 0, velocity.z)


func stats() -> Dictionary:
	if char_id == "bruno":
		return {"run": 7.6, "jump": 11.8, "acc": 42.0}
	return {"run": 8.8, "jump": 12.6, "acc": 50.0}


func locked() -> bool:
	return state == S.LOCKED or state == S.CELEBRATE or (Game.main and Game.main.input_blocked())


func set_locked(on: bool) -> void:
	if on:
		_enter(S.LOCKED)
		velocity.x = 0
		velocity.z = 0
	elif state == S.LOCKED:
		_enter(S.NORMAL)


func _enter(s: int) -> void:
	state = s
	st_t = 0.0
	hit_done.clear()


# ================================================================== Physik

func _physics_process(delta: float) -> void:
	if not world:
		return
	st_t += delta
	invuln = maxf(0.0, invuln - delta)
	jump_buffer = maxf(0.0, jump_buffer - delta)
	var st := stats()
	var input := Vector2.ZERO
	if not locked():
		input = Input.get_vector("left", "right", "up", "down")
		if Input.is_action_just_pressed("jump"):
			jump_buffer = 0.15
	var cb: Basis = cam.basis_flat() if cam else Basis()
	var wish := (cb * Vector3(input.x, 0, input.y))
	wish.y = 0
	if wish.length() > 1.0:
		wish = wish.normalized()
	move_dir = wish
	var on_floor := is_on_floor()
	if on_floor:
		coyote = 0.12
	else:
		coyote = maxf(0.0, coyote - delta)

	# Wasser
	var wy: float = world.water_y(global_position)
	in_water = global_position.y < wy - 0.85
	var head_under := global_position.y + 1.4 < wy
	if head_under != under_water:
		under_water = head_under
		Audio.set_variant(under_water)
	if in_water and state in [S.NORMAL, S.POUND, S.ROLL, S.PECK, S.ATTACK, S.POUND_SPIN, S.SUPERJUMP]:
		if state != S.SWIM:
			Audio.sfx("splash")
			B.poof(get_parent(), Vector3(global_position.x, wy, global_position.z), Color(0.8, 0.95, 1, 0.8), 16, 0.5)
			velocity.y *= 0.3
		_enter(S.SWIM)
		peak_y = global_position.y

	match state:
		S.NORMAL:
			_normal(delta, st, wish, on_floor)
		S.SWIM:
			_swim(delta, wish, wy)
		S.ATTACK:
			_ground_move(delta, wish * 0.3, st.acc, 3.0)
			_gravity(delta)
			if st_t > 0.06 and st_t < 0.3:
				_do_hits(1.7, 1.2, "claw")
			if st_t > 0.36:
				_enter(S.NORMAL)
		S.ROLL:
			var fwd := _fwd()
			velocity.x = fwd.x * 13.0
			velocity.z = fwd.z * 13.0
			_steer(wish, delta, 2.5)
			_gravity(delta)
			_do_hits(1.5, 0.6, "roll")
			if st_t > 0.55:
				_enter(S.NORMAL)
			if _jump_pressed() and on_floor:
				_jump(st.jump)
				_enter(S.NORMAL)
		S.PECK:
			velocity.x *= 0.9
			velocity.z *= 0.9
			velocity.y = maxf(velocity.y - GRAV * 0.3 * delta, -2.0)
			if st_t < 0.1:
				velocity.y = 2.0
			_do_hits(1.6, 1.0, "peck")
			if st_t > 0.42:
				_enter(S.NORMAL)
		S.POUND_SPIN:
			velocity = Vector3(0, 0.5, 0)
			if st_t > 0.32:
				_enter(S.POUND)
				velocity.y = -36.0
		S.POUND:
			velocity.x = 0
			velocity.z = 0
			velocity.y = -36.0
			if on_floor:
				_pound_land()
		S.POUND_LAND:
			velocity = Vector3(0, velocity.y - GRAV * delta, 0) if not on_floor else Vector3.ZERO
			if st_t > 0.32:
				_enter(S.NORMAL)
		S.SHOOT:
			velocity.x = 0
			velocity.z = 0
			_gravity(delta)
			if st_t > 0.28:
				_enter(S.NORMAL)
		S.HURT:
			_gravity(delta)
			velocity.x *= 0.97
			velocity.z *= 0.97
			if st_t > 0.5 and on_floor:
				_enter(S.NORMAL)
			elif st_t > 1.2:
				_enter(S.NORMAL)
		S.CELEBRATE:
			velocity.x = 0
			velocity.z = 0
			_gravity(delta)
			if st_t > 3.3:
				_enter(S.NORMAL)
				if cam:
					cam.focus_mode = false
				if celebrate_cb.is_valid():
					celebrate_cb.call()
					celebrate_cb = Callable()
		S.SUPERJUMP:
			_steer(wish, delta, 4.0)
			velocity.x = move_toward(velocity.x, wish.x * st.run, 20.0 * delta)
			velocity.z = move_toward(velocity.z, wish.z * st.run, 20.0 * delta)
			_gravity(delta * 0.8)
			if velocity.y < 0.0:
				_enter(S.NORMAL)
		S.DIG:
			velocity = Vector3.ZERO
		S.LOCKED:
			velocity.x = 0
			velocity.z = 0
			_gravity(delta)

	var vy_before := velocity.y
	move_and_slide()
	_after_move(delta, on_floor, vy_before)
	_animate(delta)
	_update_shadow()


func _jump_pressed() -> bool:
	return jump_buffer > 0.0


func _fwd() -> Vector3:
	return Vector3(-sin(facing), 0, -cos(facing))


func _gravity(delta: float) -> void:
	velocity.y = maxf(velocity.y - GRAV * delta, MAX_FALL)


func _steer(wish: Vector3, delta: float, speed := 12.0) -> void:
	if wish.length() > 0.1:
		var target := atan2(-wish.x, -wish.z)
		facing = lerp_angle(facing, target, 1.0 - exp(-delta * speed))


func _ground_move(delta: float, wish: Vector3, acc: float, maxv: float) -> void:
	var hv := Vector3(velocity.x, 0, velocity.z)
	hv = hv.move_toward(wish * maxv, acc * delta)
	velocity.x = hv.x
	velocity.z = hv.z


func _normal(delta: float, st: Dictionary, wish: Vector3, on_floor: bool) -> void:
	var crouch := Input.is_action_pressed("crouch") and not locked()
	var run: float = st.run
	if crouch and on_floor:
		run = 2.0
	var acc: float = st.acc if on_floor else st.acc * 0.55
	var hv := Vector3(velocity.x, 0, velocity.z)
	hv = hv.move_toward(wish * run, acc * delta)
	if on_floor and wish.length() < 0.05:
		hv = hv.move_toward(Vector3.ZERO, 40.0 * delta)
	velocity.x = hv.x
	velocity.z = hv.z
	_steer(wish, delta, 14.0 if on_floor else 6.0)

	# Springen
	if _jump_pressed() and (on_floor or coyote > 0.0):
		jump_buffer = 0.0
		coyote = 0.0
		if on_pad and is_instance_valid(on_pad) and on_pad.has_method("try_launch") and on_pad.try_launch(self):
			return
		if crouch and Game.knows("salto") and char_id == "rusty":
			velocity.y = 19.5
			Audio.sfx("highjump")
			squash = Vector3(0.7, 1.4, 0.7)
			_spin = TAU
		elif crouch and char_id == "bruno":
			velocity.y = 16.0
			Audio.sfx("highjump", 0.8)
			squash = Vector3(0.7, 1.4, 0.7)
		else:
			_jump(st.jump)
		return
	if not on_floor:
		# variable Sprunghöhe
		if velocity.y > 0.0 and not Input.is_action_pressed("jump") and not fluttering and _spin <= 0.0:
			velocity.y -= GRAV * 1.2 * delta
		# Flattern (nur Pip)
		var fmax := 1.35 if char_id == "rusty" else 0.55  # Pip schafft Bruno nur kurz
		if Game.knows("flutter") and Input.is_action_pressed("jump") and velocity.y < 0.5 and flutter_t < fmax and not locked():
			if not fluttering:
				fluttering = true
				velocity.y = maxf(velocity.y, 2.5 if char_id == "rusty" else 1.0)
				Audio.sfx("flutter", 1.0 if char_id == "rusty" else 1.15)
			flutter_t += delta
			velocity.y = maxf(velocity.y - GRAV * 0.18 * delta, -2.2)
			if flutter_t < 0.25:
				velocity.y = move_toward(velocity.y, 3.2, 30.0 * delta)
		else:
			if fluttering and not Input.is_action_pressed("jump"):
				fluttering = false
			_gravity(delta)
		# Bohrer-Stampfer
		if Input.is_action_just_pressed("crouch") and Game.knows("pound") and not locked():
			fluttering = false
			_enter(S.POUND_SPIN)
			Audio.sfx("pound_start")
			return
		if Input.is_action_just_pressed("attack") and not locked():
			fluttering = false
			_enter(S.PECK)
			Audio.sfx("peck")
			return
	else:
		velocity.y = -0.5
		fluttering = false
		flutter_t = 0.0
		if Input.is_action_just_pressed("attack") and not locked():
			if hv.length() > 6.0 and not crouch:
				_enter(S.ROLL)
				Audio.sfx("roll")
			else:
				_enter(S.ATTACK)
				Audio.sfx("swipe", 0.8 if char_id == "bruno" else 1.0)
			return
	if Input.is_action_just_pressed("shoot") and not locked():
		_try_shoot()
	if Input.is_action_just_pressed("interact") and not locked():
		_interact()


func _jump(v: float) -> void:
	velocity.y = v
	squash = Vector3(0.8, 1.25, 0.8)
	Audio.sfx("jump", 0.85 if char_id == "bruno" else 1.0 + randf() * 0.08)


func super_jump(v: float) -> void:
	velocity.y = v
	_enter(S.SUPERJUMP)
	squash = Vector3(0.6, 1.5, 0.6)
	Audio.sfx("spring")
	_spin = TAU * 2.0


func _swim(delta: float, wish: Vector3, wy: float) -> void:
	var dive := Input.is_action_pressed("crouch") and Game.knows("dive") and not locked()
	var up := Input.is_action_pressed("jump") and not locked()
	var hv := Vector3(velocity.x, 0, velocity.z).move_toward(wish * 5.2, 18.0 * delta)
	velocity.x = hv.x
	velocity.z = hv.z
	_steer(wish, delta, 6.0)
	var surf := wy - 1.05
	var at_surface := global_position.y > surf - 0.25
	if dive:
		velocity.y = move_toward(velocity.y, -4.5, 14.0 * delta)
	elif up and not at_surface:
		velocity.y = move_toward(velocity.y, 4.5, 14.0 * delta)
	else:
		# Auftrieb zur Oberfläche
		velocity.y = move_toward(velocity.y, clampf((surf - global_position.y) * 3.0, -3.0, 3.0), 10.0 * delta)
	bob_t += delta
	if at_surface and Input.is_action_just_pressed("jump") and not locked():
		velocity.y = 11.0
		_enter(S.NORMAL)
		Audio.sfx("jump")
		return
	if not in_water:
		_enter(S.NORMAL)
	if Input.is_action_just_pressed("interact") and not locked():
		_interact()
	if int(bob_t * 2.0) != int((bob_t - delta) * 2.0) and hv.length() > 1.0:
		Audio.sfx("swim", 0.9 + randf() * 0.2, -6.0)


func _after_move(delta: float, was_on: bool, vy_before: float) -> void:
	var on := is_on_floor()
	if not on:
		peak_y = maxf(peak_y, global_position.y)
	if on and not was_floor:
		var fall := peak_y - global_position.y
		squash = Vector3(1.25, 0.75, 1.25)
		Audio.sfx("land", 1.0, -8.0)
		if fall > 16.0 and state != S.POUND_LAND and state != S.SWIM:
			hurt(global_position + _fwd(), 1)
		_spin = 0.0
	if on:
		peak_y = global_position.y
		safe_t += delta
		if safe_t > 0.4 and state == S.NORMAL:
			safe_t = 0.0
			last_safe = global_position
	was_floor = on
	var hz := Vector2(global_position.x, global_position.z)
	if hz.length() > world.bounds_r:
		hz = hz.normalized() * world.bounds_r
		global_position.x = hz.x
		global_position.z = hz.y
	if global_position.y < world.kill_y:
		hurt(global_position, 1, true)
		global_position = last_safe + Vector3(0, 1.0, 0)
		velocity = Vector3.ZERO
		if cam:
			cam.snap()


func _pound_land() -> void:
	_enter(S.POUND_LAND)
	velocity = Vector3(0, 5.0, 0)
	Audio.sfx("pound_land")
	squash = Vector3(1.5, 0.55, 1.5)
	if cam:
		cam.shake = 0.35
	B.poof(get_parent(), global_position + Vector3(0, 0.2, 0), Color(0.9, 0.85, 0.7, 0.85), 22, 0.55)
	for n in get_tree().get_nodes_in_group("poundable"):
		if n is Node3D and n.global_position.distance_to(global_position) < 2.6:
			n.pound(self)
	_do_hits(2.8, 1.5, "pound", true)


func _do_hits(radius: float, front: float, kind: String, all_around := false) -> void:
	var center := global_position + Vector3(0, 0.8, 0) + (_fwd() * front if not all_around else Vector3.ZERO)
	for n in get_tree().get_nodes_in_group("hittable"):
		if hit_done.has(n) or not is_instance_valid(n):
			continue
		if (n as Node3D).global_position.distance_to(center) < radius:
			hit_done[n] = true
			n.hit(self, kind)


func _try_shoot() -> void:
	if not Game.knows("shoot"):
		return
	if Game.state.nuts <= 0:
		Audio.sfx("menu_move", 0.6)
		if Game.main:
			Game.main.hud_toast("Keine Muttern!", 1.0)
		return
	Game.add_nuts(-1)
	_enter(S.SHOOT)
	Audio.sfx("shoot")
	var p := preload("res://scripts/projectile.gd").new()
	get_parent().add_child(p)
	var aim := _fwd()
	p.launch(global_position + Vector3(0, 1.45, 0) + aim * 0.9, aim * 26.0 + Vector3(0, 3.0, 0))


func _interact() -> void:
	var best := nearest_interactable()
	if best:
		best.interact(self)


func nearest_interactable() -> Node:
	var best: Node = null
	var bd := 1e9
	for n in get_tree().get_nodes_in_group("interactable"):
		var r: float = n.get("interact_radius") if n.get("interact_radius") != null else 2.8
		var d := (n as Node3D).global_position.distance_to(global_position)
		if d < r and d < bd:
			best = n
			bd = d
	return best


# ================================================================== Ereignisse

func hurt(from: Vector3, dmg := 1, force := false) -> void:
	if (invuln > 0.0 or state == S.CELEBRATE) and not force:
		return
	Game.hp -= dmg
	Game.changed.emit("hp")
	invuln = 1.6
	Audio.sfx("hurt", 0.85 if char_id == "bruno" else 1.0)
	var away := (global_position - from)
	away.y = 0
	away = away.normalized() if away.length() > 0.01 else -_fwd()
	velocity = away * 7.0 + Vector3(0, 8.0, 0)
	fluttering = false
	if state != S.SWIM:
		_enter(S.HURT)
	if cam:
		cam.shake = 0.25
	if Game.hp <= 0 and Game.main:
		Game.main.player_died()


func celebrate(cb := Callable()) -> void:
	_enter(S.CELEBRATE)
	celebrate_cb = cb
	if cam:
		cam.focus_mode = true
		cam.focus_yaw = facing + PI
	velocity = Vector3(0, 7.0, 0) if is_on_floor() else Vector3(0, maxf(velocity.y, 0.0), 0)


func hold_gear() -> void:
	# Zahnrad schwebt beim Jubeln über dem Kopf
	var g := Node3D.new()
	add_child(g)
	g.position = Vector3(0, 1.4, 0)
	var gm := B.make_gear(g, 0.75, B.GOLD)
	B.eye(gm, Vector3(-0.18, 0.05, -0.22), 0.13)
	B.eye(gm, Vector3(0.18, 0.05, -0.22), 0.13)
	B.sparkles(g, Color(1, 0.95, 0.5), 1.0)
	var tw := g.create_tween()
	tw.tween_property(g, "position", Vector3(0, 3.0, 0), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(g, "rotation:y", TAU * 2.0, 2.8)
	tw.tween_interval(2.2)
	tw.tween_property(g, "scale", Vector3.ZERO, 0.3)
	tw.tween_callback(g.queue_free)


func dig_animation(duration: float) -> void:
	_enter(S.DIG)
	var tw := create_tween()
	tw.tween_property(visual, "position:y", -1.6, duration * 0.5)
	tw.tween_property(visual, "position:y", 0.0, duration * 0.5)
	tw.tween_callback(func(): _enter(S.NORMAL))


func teleport(pos: Vector3, yaw := NAN) -> void:
	global_position = pos
	last_safe = pos
	velocity = Vector3.ZERO
	peak_y = pos.y
	if not is_nan(yaw):
		facing = yaw
	if cam:
		cam.snap(facing if not is_nan(yaw) else NAN)


# ================================================================== Animation

func _animate(delta: float) -> void:
	if not model:
		return
	visual.rotation.y = facing
	squash = squash.lerp(Vector3.ONE, 1.0 - exp(-delta * 10.0))
	var hspeed := Vector2(velocity.x, velocity.z).length()
	var on := is_on_floor()
	var body: Node3D = parts.get("body")
	var ll: Node3D = parts.get("leg_l")
	var lr: Node3D = parts.get("leg_r")
	var al: Node3D = parts.get("arm_l")
	var ar: Node3D = parts.get("arm_r")
	var partner: Node3D = parts.get("partner")
	var wl: Node3D = parts.get("wing_l")
	var wr: Node3D = parts.get("wing_r")
	var head: Node3D = parts.get("head")
	var t := Time.get_ticks_msec() / 1000.0
	model.rotation = Vector3.ZERO
	model.position = Vector3.ZERO
	var crouch := Input.is_action_pressed("crouch") and on and state == S.NORMAL and not locked()
	var arm_base := 18.0
	var leg_x := 0.0
	var arm_x := 0.0
	var arm_z := arm_base
	var partner_up := 0.0
	var wing := 0.0
	var body_tilt := 0.0
	var bob := 0.0
	if on and state == S.NORMAL:
		run_phase += hspeed * delta * 1.5
		var amt := clampf(hspeed / 6.0, 0.0, 1.0)
		leg_x = sin(run_phase) * 45.0 * amt
		arm_x = -sin(run_phase) * 40.0 * amt
		bob = absf(sin(run_phase)) * 0.12 * amt + sin(t * 2.5) * 0.02 * (1.0 - amt)
		body_tilt = -8.0 * amt
	elif state == S.NORMAL and not on:
		leg_x = 25.0
		arm_x = -60.0
		arm_z = arm_base + 40.0
		if fluttering:
			partner_up = 0.45
			wing = sin(t * 40.0) * 70.0
			arm_x = -20.0
	match state:
		S.ATTACK:
			var k := clampf(st_t / 0.3, 0.0, 1.0)
			arm_x = lerpf(-110.0, 60.0, k)
			body_tilt = lerpf(10.0, -20.0, k)
			visual.rotation.y = facing + sin(k * PI) * 0.6
		S.ROLL:
			model.rotation.x = -st_t * 18.0
			model.position.y = 0.55
			model.scale = Vector3(0.9, 0.9, 0.9)
		S.PECK:
			partner_up = 0.5
			if head:
				head.rotation.x = 0.0
			var ph: Node3D = parts.get("partner_head")
			if ph:
				ph.position.z = -0.02 - absf(sin(st_t * 45.0)) * 0.22
			body_tilt = 30.0
			leg_x = 40.0
		S.POUND_SPIN:
			model.rotation.y = st_t * 30.0
			model.rotation.x = -0.3
			leg_x = 70.0
			arm_z = arm_base + 70.0
		S.POUND:
			leg_x = -10.0
			arm_z = arm_base + 80.0
		S.SHOOT:
			partner_up = 0.35
			body_tilt = 15.0
			var ph2: Node3D = parts.get("partner_head")
			if ph2:
				ph2.rotation.x = -0.6
		S.HURT:
			body_tilt = -25.0
			arm_z = arm_base + 60.0
			leg_x = -30.0
		S.CELEBRATE:
			var k2 := st_t
			arm_z = arm_base + 120.0 + sin(k2 * 12.0) * 15.0
			leg_x = sin(k2 * 10.0) * 25.0
			model.rotation.y = sin(k2 * 4.0) * 0.6
			partner_up = 0.35 + absf(sin(k2 * 6.0)) * 0.2
			wing = sin(k2 * 30.0) * 60.0
			bob = absf(sin(k2 * 6.0)) * 0.2
		S.SWIM:
			body_tilt = 50.0 if Vector2(velocity.x, velocity.z).length() > 1.0 else 15.0
			arm_x = sin(t * 6.0) * 70.0 - 40.0
			leg_x = sin(t * 6.0 + 1.0) * 40.0
			model.position.y = 0.35
		S.SUPERJUMP:
			arm_z = arm_base + 100.0
			leg_x = -10.0
		S.DIG:
			arm_x = sin(t * 25.0) * 60.0 - 60.0
	if crouch:
		squash = squash.lerp(Vector3(1.15, 0.72, 1.15), 0.3)
	if _spin > 0.0 and state == S.NORMAL and not on:
		var sp := minf(_spin, delta * 14.0)
		_spin -= sp
		visual.rotation.x = -(TAU - _spin) if _spin > 0.0 else 0.0
	else:
		visual.rotation.x = 0.0
	if state == S.SUPERJUMP:
		_spin = maxf(0.0, _spin - delta * 10.0)
		model.rotation.y += _spin
	if state != S.ROLL:
		model.scale = squash
	if body:
		body.rotation_degrees.x = body_tilt
		body.position.y = 0.78 + bob
	if ll and lr:
		ll.rotation_degrees.x = leg_x
		lr.rotation_degrees.x = -leg_x
	if al and ar:
		al.rotation_degrees.x = arm_x
		ar.rotation_degrees.x = -arm_x if state == S.NORMAL else arm_x
		al.rotation_degrees.z = -arm_z
		ar.rotation_degrees.z = arm_z
	if partner:
		var base_y := 0.3
		partner.position.y = lerpf(partner.position.y, base_y + partner_up, 1.0 - exp(-delta * 14.0))
	if wl and wr:
		wl.rotation_degrees.z = -wing
		wr.rotation_degrees.z = wing
	if head and state != S.PECK:
		head.rotation.y = sin(t * 0.7) * 0.15 if hspeed < 0.5 else 0.0
	var ph3: Node3D = parts.get("partner_head")
	if ph3 and state != S.PECK:
		ph3.position.z = lerpf(ph3.position.z, -0.02, 0.2)
		if state != S.SHOOT:
			ph3.rotation.x = 0.0
			ph3.rotation.y = sin(t * 1.3) * 0.5
	# Unverwundbarkeit blinken
	visual.visible = not (invuln > 0.0 and int(invuln * 14.0) % 2 == 0)


func _update_shadow() -> void:
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0, 0.5, 0), global_position + Vector3(0, -40, 0), 1)
	var hit := space.intersect_ray(q)
	if hit:
		shadow.visible = true
		shadow.global_position = hit.position + hit.normal * 0.04
		var h: float = global_position.y - hit.position.y
		var s := clampf(1.0 - h * 0.04, 0.35, 1.0)
		shadow.scale = Vector3(s, 1, s)
		var n: Vector3 = hit.normal
		if n.dot(Vector3.UP) < 0.999:
			var x := n.cross(Vector3.FORWARD).normalized()
			if x.length() < 0.1:
				x = Vector3.RIGHT
			var z := x.cross(n).normalized()
			shadow.global_basis = Basis(x, n, z).scaled(Vector3(s, 1, s))
		else:
			shadow.global_basis = Basis().scaled(Vector3(s, 1, s))
	else:
		shadow.visible = false
