extends Node
## Klapperklippen 2.0 – M1-Prüfung (nur lokal): alle neuen Mechaniken mit der echten Steuerung.
var results: Array[String] = []
var fails: int = 0
var p: Player
var rig: CameraRig
var me: Node3D

func _ok(name: String, cond: bool, info: String) -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _act(action: StringName, on: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = on
	Input.parse_input_event(ev)

func _tap(action: StringName) -> void:
	_act(action, true); await _wait(0.08); _act(action, false); await _wait(0.1)

func _st() -> StringName:
	return p.state_machine.state_name()

func _at(local: Vector3, facing_deg: float = 0.0, settle: float = 0.4) -> void:
	for a: StringName in [&"move_forward", &"move_back", &"move_left", &"move_right", &"jump", &"crouch", &"attack"]: _act(a, false)
	p.state_machine.transition_to(&"Air")
	p.global_position = me.to_global(local); p.velocity = Vector3.ZERO
	rig.yaw = deg_to_rad(facing_deg); rig.yaw_goal = rig.yaw; p.facing = rig.yaw
	await _wait(settle)

func N(path: String) -> Node3D:
	return me.get_node(path) as Node3D

func _peak(seconds: float) -> float:
	var top: float = -999.0
	for i in int(seconds / 0.05):
		await _wait(0.05); top = maxf(top, p.global_position.y)
	return top

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	var lv: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig"); me = lv.get_node("MechanikEcke")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await _wait(0.6)
	# Klettern an der Palme
	await _at(Vector3(-8, 0.2, 1.4), 0.0, 0.3)
	_act(&"move_forward", true); await _wait(0.4)
	_ok("Palme: festhalten", _st() == &"Climb", "Zustand %s" % _st())
	var y0: float = p.global_position.y
	await _wait(1.2); _act(&"move_forward", false)
	_ok("Palme: hochklettern", p.global_position.y > y0 + 2.5, "%.1f m geklettert" % (p.global_position.y - y0))
	await _tap(&"jump"); await _wait(0.2)
	_ok("Palme: abspringen", _st() == &"Air" and p.global_position.distance_to(N("Palme").global_position * Vector3(1, 0, 1) + Vector3.UP * p.global_position.y) > 1.2, "Zustand %s" % _st())
	await _wait(1.5)
	# Ranken-Wand über die Kante
	await _at(Vector3(3, 0.2, -3.6), 0.0, 0.3)
	_act(&"move_forward", true)
	for i in 80:
		await _wait(0.05)
		if i > 10 and _st() != &"Climb": break
	await _wait(0.3); _act(&"move_forward", false); await _wait(0.8)
	_ok("Ranken: hoch und über die Kante", p.is_on_floor() and p.global_position.y > N("RankenFels").global_position.y + 3.8, "y %.2f, Zustand %s" % [p.global_position.y - me.global_position.y, _st()])
	# Sprungpilz mit gehaltener Taste
	await _at(Vector3(16, 4.0, 10), 0.0, 0.05)
	_act(&"jump", true)
	var top: float = await _peak(1.6); _act(&"jump", false)
	_ok("Sprungpilz (Taste gehalten)", top - me.global_position.y > 10.0, "Gipfel %.1f m" % (top - me.global_position.y))
	await _wait(1.0)
	# Rutsche
	await _at(Vector3(12, 6.6, 7.2), 0.0, 0.4)
	_act(&"move_forward", true); await _wait(0.5); _act(&"move_forward", false)
	var fast: float = 0.0
	var slid: bool = false
	for i in 40:
		await _wait(0.05); slid = slid or _st() == &"Slide"; fast = maxf(fast, p.motor.horizontal_velocity().length())
	_ok("Rutsche: rutscht schnell", slid and fast > 10.0, "max %.1f m/s" % fast)
	await _wait(1.0)
	_ok("Rutsche: unten wieder laufen", _st() in [&"Idle", &"Move"], "Zustand %s, y %.1f" % [_st(), p.global_position.y - me.global_position.y])
	# Seilrutsche
	await _at(Vector3(12, 6.4, 9.8), 0.0, 0.6)
	await _tap(&"jump"); await _wait(0.1)
	var zipped: bool = _st() == &"Zipline"
	await _wait(2.5)
	_ok("Seilrutsche", zipped and p.global_position.x - me.global_position.x > 22.0, "Ziel x %.1f, Zustand %s" % [p.global_position.x - me.global_position.x, _st()])
	await _wait(1.0)
	# Fass-Kanonen-Kette
	await _at(Vector3(-14, 0.3, 12.5), 0.0, 0.1)
	_act(&"move_forward", true); await _wait(0.6); _act(&"move_forward", false)
	_ok("Kanone 1 fängt Rusty", _st() == &"Cannon", "Zustand %s" % _st())
	await _tap(&"jump")
	var in2: bool = false
	for i in 40:
		await _wait(0.05)
		if _st() == &"Cannon" and p.global_position.y > me.global_position.y + 6.0: in2 = true; break
	_ok("Kanone 2 fängt im Flug", in2, "")
	await _wait(2.2)
	var land: Vector3 = p.global_position - N("KanonenZiel").global_position
	_ok("Auto-Schuss landet auf der Plattform", p.is_on_floor() and absf(land.y) < 1.0 and Vector2(land.x, land.z).length() < 2.5, "Abstand %s" % land.snapped(Vector3.ONE * 0.1))
	# Sprungmuschel
	await _at(Vector3(-6, 3.0, 10), 0.0, 0.05)
	_ok("Sprungmuschel", await _peak(1.4) - me.global_position.y > 5.5, "")
	await _wait(0.8)
	# Floß
	var raft: Node3D = N("Floss")
	await _at(raft.position + Vector3(0, 0.6, 0), 0.0, 0.2)
	var r0: Vector3 = p.global_position
	await _wait(2.0)
	_ok("Floß nimmt Rusty mit", p.is_on_floor() and p.global_position.distance_to(r0) > 2.0, "%.1f m gefahren" % p.global_position.distance_to(r0))
	# Bröckel-Platte
	await _at(N("Broeckel0").position + Vector3(0, 0.4, 0), 0.0, 1.4)
	_ok("Bröckel-Platte stürzt ab", (N("Broeckel0") as CollisionObject3D).collision_layer == 0, "y %.1f" % (p.global_position.y - me.global_position.y))
	await _wait(1.0)
	# Geysir
	var gey: Geyser = N("Geysir") as Geyser
	await _at(Vector3(36, 0.4, 8), 0.0, 0.05)
	while gey.erupting(): await _wait(0.05)
	while not gey.erupting(): await _wait(0.05)
	_ok("Geysir trägt nach oben", await _peak(1.2) - me.global_position.y > 8.0, "")
	await _wait(1.5)
	# Aufwind mit Flattern
	await _at(Vector3(40, 0.4, -12), 0.0, 0.2)
	await _tap(&"jump"); await _wait(0.35); _act(&"jump", true)
	var up: float = await _peak(2.0); _act(&"jump", false)
	_ok("Aufwind hebt beim Flattern", up - me.global_position.y > 10.0, "Gipfel %.1f m" % (up - me.global_position.y))
	await _wait(2.0)
	# Kisten, Krug, Honig
	var screws0: int = GameState.count(&"screw")
	await _at(Vector3(-4, 0.2, 17.4), 180.0, 0.6); p.facing = 0.0; await _wait(0.1)
	await _tap(&"attack"); await _wait(1.2)
	_ok("Kiste zerbricht, 3 Schrauben", (N("Kiste0") as Triggerable).is_completed, "")
	for c: Variant in me.get_children():
		if not is_instance_valid(c):      # liegen zwei Schrauben dicht beieinander, ist die zweite schon mit eingesammelt und inzwischen weg
			continue
		if c is Collectible and (c as Collectible).kind == &"screw" and c.global_position.distance_to(N("Kiste0").global_position) < 4.0:
			await _at(me.to_local((c as Node3D).global_position) - Vector3(0, 0.8, 0), 0.0, 0.15)
	_ok("Schrauben aus der Kiste eingesammelt", GameState.count(&"screw") >= screws0 + 3, "+%d" % (GameState.count(&"screw") - screws0))
	GameState.damage(2)
	var hp: int = GameState.health
	await _at(Vector3(1, 0.2, 17.4), 0.0, 0.6)
	await _tap(&"attack"); await _wait(1.2)
	for c: Node in me.get_children():
		if c is Collectible and (c as Collectible).kind == &"honey":
			await _at(me.to_local((c as Node3D).global_position) - Vector3(0, 0.8, 0), 0.0, 0.2)
	_ok("Honigtopf aus dem Krug heilt", GameState.health >= hp + 1, "%d -> %d" % [hp, GameState.health])
	# Stampf-Stelle, rissige Wand
	await _at(Vector3(-10, 3.0, 18), 0.0, 0.05); await _tap(&"crouch"); await _wait(0.8)
	_ok("Stampf-Stelle gibt Honig frei", (N("StampfHonig") as Node3D).visible or not is_instance_valid(N("StampfHonig")), "")
	GameState.unlock(&"ram_fist", false)
	await _at(Vector3(-17.8, 0.2, 2), -90.0, 0.3); p.facing = deg_to_rad(90.0)
	_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.5); _act(&"crouch", false)
	_ok("Ramm-Faust bricht rissige Wand", (N("RissWand") as Triggerable).is_completed, "")
	# Krabben flüchten
	var crab: Node3D = N("Krabbe0")
	var c0: Vector3 = crab.global_position
	await _at(me.to_local(c0) + Vector3(1.5, 0.2, 0), 0.0, 1.0)
	_ok("Strandkrabbe flüchtet", crab.global_position.distance_to(p.global_position) > 2.5, "Abstand %.1f" % crab.global_position.distance_to(p.global_position))
	# Gezeiten
	var tide: TideController = TideController.new()
	var pool: Node3D = lv.get_node("SystemeEcke/Becken/Wasser")
	tide.water = tide.get_path_to(pool) if false else NodePath()
	me.add_child(tide)
	tide.water = tide.get_path_to(pool); tide.levels = PackedFloat32Array([pool.global_position.y, pool.global_position.y - 2.5]); tide.duration = 0.5
	tide.trigger(); await _wait(0.8)
	_ok("Gezeiten: Wasser sinkt", absf(pool.global_position.y - tide.levels[1]) < 0.05, "Wasser bei %.2f" % pool.global_position.y)
	print("==== M1 ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()
