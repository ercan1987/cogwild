extends Node
## Automatischer Messlauf für Phase 1 (nur lokal, nicht im Export).
## Start: godot --headless --path . res://tools/tests/phase1_check.tscn

var level: Node3D
var p: Player
var rig: CameraRig
var results: Array[String] = []
var fails: int = 0


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	level = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate() as Node3D
	add_child(level)
	p = level.get_node("Player") as Player
	rig = level.get_node("CameraRig") as CameraRig
	rig.config = rig.config.duplicate() as CameraConfig
	rig.config.auto_follow_max_deg = 0.0
	await _frames(30)
	print("Physik-Engine: ", ProjectSettings.get_setting("physics/3d/physics_engine"))
	await _test_run_speed()
	await _test_jump("Voller Sprung", 0.6, 2.2, 0.05)
	await _test_jump("Kurzsprung (antippen)", 0.0, 1.1, 0.12)
	await _test_salto()
	await _test_flutter()
	await _test_ledge(6.0, 2.55, true)
	await _test_ledge(13.0, 2.75, false)
	await _test_ramp(14.0, 40.0, true)
	await _test_ramp(26.0, 50.0, false)
	await _test_gap(16.0, 20.0, false, "4-m-Lücke mit Sprung")
	await _test_gap(24.0, 32.0, true, "8-m-Lücke mit Flattern")
	await _test_gap(36.0, 47.0, true, "11-m-Lücke mit Flattern")
	await _test_pound_and_claw()
	print("\n==== ERGEBNIS ====")
	for r in results:
		print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit(1 if fails > 0 else 0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _check(name: String, ok: bool, detail: String) -> void:
	print(("OK    " if ok else "FEHLER") + "  " + name + "  –  " + detail)
	results.append(("OK    " if ok else "FEHLER") + "  " + name + "  –  " + detail)
	if not ok:
		fails += 1


func _place(pos: Vector3, yaw: float = 0.0) -> void:
	for a in ["move_forward", "move_back", "move_left", "move_right", "jump", "crouch", "attack"]:
		Input.action_release(a)
	p.global_position = pos
	p.velocity = Vector3.ZERO
	p.facing = yaw
	rig.yaw = yaw
	rig.yaw_goal = yaw
	p.state_machine.transition_to(&"Idle")
	await _frames(20)


func _test_run_speed() -> void:
	await _place(Vector3(0, 0.2, 30))
	Input.action_press("move_forward")
	var t: float = 0.0
	while p.motor.horizontal_velocity().length() < 7.49 and t < 2.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
	await _frames(20)
	var v: float = p.motor.horizontal_velocity().length()
	Input.action_release("move_forward")
	_check("Rennen", absf(v - 7.5) < 0.05 and t < 0.25, "%.2f m/s, Beschleunigung in %.2f s (Soll 7,5 m/s / 0,18 s)" % [v, t])


func _measure_jump(hold: float) -> float:
	var y0: float = p.global_position.y
	var top: float = y0
	Input.action_press("jump")
	var t: float = 0.0
	await get_tree().physics_frame
	while t < 4.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		if t >= hold:
			Input.action_release("jump")
		top = maxf(top, p.global_position.y)
		if p.is_on_floor() and t > 0.1:
			break
	return top - y0


func _test_jump(name: String, hold: float, want: float, tol: float) -> void:
	await _place(Vector3(0, 0.2, 30))
	var h: float = await _measure_jump(hold)
	_check(name, absf(h - want) <= tol, "%.2f m (Soll %.1f m)" % [h, want])


func _test_salto() -> void:
	await _place(Vector3(0, 0.2, 30))
	var start: Vector3 = p.global_position
	Input.action_press("crouch")
	await _frames(3)
	var h: float = await _measure_jump(0.1)
	Input.action_release("crouch")
	var fwd: float = start.z - p.global_position.z
	_check("Salto", absf(h - 5.0) <= 0.1 and absf(fwd - 1.5) <= 0.25, "Höhe %.2f m (Soll 5,0), vorwärts %.2f m (Soll 1,5)" % [h, fwd])


func _test_flutter() -> void:
	await _place(Vector3(0, 0.2, 30))
	Input.action_press("jump")
	await _frames(2)
	Input.action_release("jump")
	var guard: int = 0
	while p.velocity.y > 2.0 and guard < 120:
		await get_tree().physics_frame
		guard += 1
	Input.action_press("jump")
	await _frames(2)
	var y_start: float = p.global_position.y
	var top: float = y_start
	var t: float = 0.0
	while p.state_machine.state_name() == &"Flutter" and t < 3.0:
		await get_tree().physics_frame
		t += 1.0 / 60.0
		top = maxf(top, p.global_position.y)
	var sink: float = -p.velocity.y
	Input.action_release("jump")
	await _frames(60)
	_check("Flattern", absf(t - 1.0) < 0.1 and absf(top - y_start - 0.6) < 0.12, "Dauer %.2f s (Soll 1,0), Steigen %.2f m (Soll 0,6), Sinken %.2f m/s" % [t, top - y_start, sink])


func _test_ledge(x: float, height: float, expect_up: bool) -> void:
	await _place(Vector3(x, 0.2, -6.5), 0.0)
	Input.action_press("move_forward")
	await _frames(10)
	Input.action_press("jump")
	var best: float = 0.0
	for i in 70:
		await get_tree().physics_frame
		if p.is_on_floor():
			best = maxf(best, p.global_position.y)
	Input.action_release("jump")
	Input.action_release("move_forward")
	var on_top: bool = best > height - 0.1
	_check("Kantenhilfe %.2f m" % height, on_top == expect_up, "höchster Stand auf Boden %.2f m, erwartet %s" % [best, "oben" if expect_up else "unten"])


func _test_ramp(z: float, deg: float, expect_up: bool) -> void:
	await _place(Vector3(-43, 0.2, z), 0.0)
	Input.action_press("move_right")
	var best: float = 0.0
	for i in 120:
		await get_tree().physics_frame
		best = maxf(best, p.global_position.y)
	Input.action_release("move_right")
	_check("Rampe %d°" % int(deg), (best > 3.5) == expect_up, "höchster Punkt %.2f m, erwartet %s" % [best, "hoch" if expect_up else "rutscht ab"])


func _test_gap(edge: float, far_edge: float, flutter: bool, name: String) -> void:
	await _place(Vector3(edge - 3.5, 1.2, 10), 0.0)
	Input.action_press("move_right")
	var g1: int = 0
	while p.global_position.x < edge - 0.35 and g1 < 300:
		await get_tree().physics_frame
		g1 += 1
	Input.action_press("jump")
	var g3: int = 0
	while g3 < 400 and not (p.is_on_floor() and g3 > 5):
		await get_tree().physics_frame
		g3 += 1
		if flutter and g3 == 25:
			Input.action_release("jump")
		if flutter and g3 == 26:
			Input.action_press("jump")
		if flutter and p.global_position.x > far_edge + 1.0:
			Input.action_release("jump")
	Input.action_release("jump")
	Input.action_release("move_right")
	var made: bool = p.global_position.y > 0.9
	_check(name, made, "gelandet bei x = %.1f (andere Seite ab %.1f), Höhe %.2f" % [p.global_position.x, far_edge, p.global_position.y])


func _test_pound_and_claw() -> void:
	var plate: TrainingDummy = level.get_node("Trainingsobjekte/Stampfplatte") as TrainingDummy
	var dummy: TrainingDummy = level.get_node("Trainingsobjekte/Dummy1") as TrainingDummy
	await _place(Vector3(-8, 4.0, 24))
	var anchor_before: float = rig.anchor_y
	Input.action_press("crouch")
	await _frames(70)
	Input.action_release("crouch")
	_check("Bohrer-Stampfer", plate.hits >= 1, "Stampfplatte getroffen: %d" % plate.hits)
	await _place(Vector3(-2, 0.2, 25.6), 0.0)
	Input.action_press("attack")
	await _frames(2)
	Input.action_release("attack")
	await _frames(40)
	_check("Krallenhieb", dummy.hits >= 1, "Dummy getroffen: %d" % dummy.hits)
	# Kamera hält die Höhe während eines Sprungs
	await _place(Vector3(0, 0.2, 30))
	var a0: float = rig.anchor_y
	Input.action_press("jump")
	var drift: float = 0.0
	for i in 30:
		await get_tree().physics_frame
		drift = maxf(drift, absf(rig.anchor_y - a0))
	Input.action_release("jump")
	_check("Kamera hält Höhe im Sprung", drift < 0.05, "max. Abweichung %.3f m (anchor vorher %.2f)" % [drift, anchor_before])
