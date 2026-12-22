extends Node
## Phase-3c-Prüfung (nur lokal): Gegner, Spring-Pad, Wind, Mühlenflügel, Roboter, Bonus-Fass, Bruno, Buddeln, Kurbel.
var results: Array[String] = []
var fails: int = 0
var p: Player
var ge: Node3D
var events: Dictionary = {"dialogue_started": 0, "dialogue_finished": 0}

func _ok(name: String, cond: bool, info: String) -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _act(action: StringName, pressed: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = pressed
	Input.parse_input_event(ev)

func _tap(action: StringName) -> void:
	_act(action, true); await _wait(0.08); _act(action, false); await _wait(0.1)

func _put(pos: Vector3, facing: float = 0.0, settle: float = 0.4) -> void:
	p.global_position = pos; p.velocity = Vector3.ZERO; p.facing = facing
	await _wait(settle)

func _face_to(target: Vector3) -> float:
	var d: Vector3 = target - p.global_position
	return atan2(-d.x, -d.z)

func _ram() -> void:
	_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.45); _act(&"crouch", false); await _wait(0.1)

func _ready() -> void:
	for sig: String in events:
		EventBus.connect(sig, func(_a: Variant = null) -> void: events[sig] += 1)
	_run.call_deferred()

func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	p = level.get_node("Player")
	ge = level.get_node("GameplayEcke")
	await _wait(0.6)
	# Käfer
	var beetle: RustBeetle = ge.get_node("Kaeferplage/Kaefer0")
	await _put(beetle.global_position + Vector3(5, 0.2, 0), 0.0, 0.1)
	var d0: float = beetle.global_position.distance_to(p.global_position)
	await _wait(1.0)
	_ok("Käfer verfolgt Rusty", beetle.global_position.distance_to(p.global_position) < d0 - 1.5, "Abstand %.1f -> %.1f" % [d0, beetle.global_position.distance_to(p.global_position)])
	var hp: int = GameState.health
	await _wait(1.5)
	_ok("Käfer beißt", GameState.health < hp, "Leben %d -> %d" % [hp, GameState.health])
	await _wait(1.6)
	for i in 5:
		var b: RustBeetle = ge.get_node_or_null("Kaeferplage/Kaefer%d" % i)
		for tries in 4:
			if b == null or not is_instance_valid(b) or b.is_defeated: break
			await _put(b.global_position + Vector3(0, 0.2, 1.4), 0.0, 0.05)
			p.facing = _face_to(b.global_position)
			await _tap(&"attack"); await _wait(0.4)
	await _wait(0.8)
	_ok("Käferplage -> Zahnrad", (ge.get_node("Kaeferplage") as EnemyGroup).is_completed and (ge.get_node("KaeferZahnrad") as Node3D).visible, "übrig %d" % (ge.get_node("Kaeferplage") as EnemyGroup).remaining())
	GameState.heal_full(); await _wait(1.6)
	# Krabbe
	var crab: CrabCannon = ge.get_node("Krabbe")
	await _put(crab.global_position + Vector3(0, 0.2, 9), 0.0, 0.1)
	var balls: int = 0
	for t in 40:  # 4 s lang beobachten (Schussabstand 2.6 s, Flugzeit 1.3 s)
		await _wait(0.1)
		for n: Node in level.get_children():
			if n is Cannonball: balls = maxi(balls, 1)
	_ok("Krabbe schießt", balls >= 1 or GameState.health < GameState.max_health, "%d Kugeln, Leben %d" % [balls, GameState.health])
	for k in 3:
		if not is_instance_valid(crab) or crab.is_defeated: break
		await _put(crab.global_position + Vector3(0, 0.2, 1.6), 0.0, 0.05)
		await _tap(&"attack"); await _wait(0.8)
	_ok("Krabbe besiegt (2 Treffer)", not is_instance_valid(crab) or crab.is_defeated, "")
	GameState.heal_full(); await _wait(1.6)
	# Möwe
	var gull: GullDrone = ge.get_node("Moewe")
	await _put(gull.home + Vector3(0, 0.2, 0), 0.0, 0.1)
	var low: float = 99.0
	for i in 40:
		await _wait(0.1); low = minf(low, gull.global_position.y - p.global_position.y)
	_ok("Möwe stößt herab", low < 2.0, "tiefster Abstand %.1f m" % low)
	GameState.heal_full(); await _wait(1.6)
	# Spring-Pad
	var pad: Node3D = ge.get_node("SpringPad")
	await _put(pad.global_position + Vector3(0, 0.9, 0), 0.0, 0.5)
	var y0: float = p.global_position.y
	await _tap(&"jump")
	var peak: float = y0
	for i in 20:
		await _wait(0.05); peak = maxf(peak, p.global_position.y)
	_ok("Spring-Pad: Riesensprung", peak - y0 > 8.0, "%.1f m hoch" % (peak - y0))
	await _wait(1.5)
	# Wind
	var wind: WindZone = ge.get_node("Wind")
	await _put(wind.global_position + Vector3(0, -1.6, 0), 0.0, 0.05)
	while not wind.gusting(): await _wait(0.05)
	var w0: Vector3 = p.global_position
	await _wait(0.8)
	var push: Vector3 = (p.global_position - w0) * Vector3(1, 0, 1)
	_ok("Windböe schiebt", push.dot(-wind.global_basis.z) > 1.5, "%.1f m in Windrichtung" % push.dot(-wind.global_basis.z))
	# Mühlenflügel
	var blades: Rotator = ge.get_node("Fluegel")
	var b0: Vector3 = blades.global_rotation
	await _wait(0.5)
	_ok("Mühlenflügel drehen", not blades.global_rotation.is_equal_approx(b0), "")
	# Roboter
	for i in 5:
		var r: WindupRobot = ge.get_node("Roboter%d" % i)
		await _put(r.global_position + Vector3(0, 0.2, -1.4), PI, 0.15)
		await _tap(&"attack"); await _wait(0.35)
	await _wait(0.5)
	_ok("5 Roboter gerettet -> Zahnrad", GameState.count(&"robot") == 5 and (ge.get_node("RoboterZahnrad") as Node3D).visible, "Roboter %d" % GameState.count(&"robot"))
	# Bonus-Fass
	var barrel: BonusBarrel = ge.get_node("BonusFass")
	await _put(barrel.global_position + Vector3(0, 0.2, 1.6), 0.0, 0.2)
	await _tap(&"attack"); await _wait(0.3)
	var cogs: Array = barrel.get_children().filter(func(c: Node) -> bool: return c is Collectible)
	_ok("Bonus-Fass startet (12 Rädchen)", cogs.size() == 12, "%d Rädchen" % cogs.size())
	for c: Node3D in cogs:
		await _put(c.global_position - Vector3(0, 0.8, 0), 0.0, 0.12)
	await _wait(0.3)
	_ok("Alle Rädchen in der Zeit -> Zahnrad", barrel.is_completed and (ge.get_node("BonusZahnrad") as Node3D).visible, "")
	# Bruno
	var cage: BrunoCage = ge.get_node("BrunoKaefig")
	await _put(cage.hit_position() + Vector3(0, 2.5, 0) - cage.global_basis.z * 0.8, 0.0, 0.15)
	await _tap(&"crouch"); await _wait(2.2)
	_ok("Schloss gestampft -> Bruno spricht", events.dialogue_started >= 1, "Dialoge %d" % events.dialogue_started)
	for i in 8:
		await _tap(&"jump"); await _wait(0.45)
		if events.dialogue_finished >= 1: break
	_ok("Bruno befreit, Ramm-Faust frei", cage.is_completed and GameState.has_ability(&"ram_fist"), "")
	await _wait(0.5)
	# Buddeln
	var wrong: DigSpot = ge.get_node("Buddel0")
	var right: DigSpot = ge.get_node("Buddel2")
	await _put(wrong.global_position + Vector3(0, 0.2, 1.3), 0.0); await _ram()
	_ok("Falsche Stelle: nichts", wrong.is_completed and not (ge.get_node("BuddelSchluessel") as Node3D).visible, "")
	await _put(right.global_position + Vector3(0, 0.2, 1.3), 0.0); await _ram()
	_ok("Richtige Stelle: Schlüssel", (ge.get_node("BuddelSchluessel") as Node3D).visible, "")
	# Kurbel
	var crank: Crank = ge.get_node("Kurbel")
	var gate: Node3D = ge.get_node("KurbelTor"); var gy: float = gate.global_position.y
	for i in 3:
		await _put(crank.global_position + Vector3(0, 0.2, 1.5), 0.0, 0.2); await _ram()
	await _wait(1.3)
	_ok("Kurbel öffnet Tor", crank.is_completed and gate.global_position.y > gy + 3.0, "Tor %.1f -> %.1f" % [gy, gate.global_position.y])
	await _wait(8.5)
	_ok("Tor schließt nach 8 s wieder", not crank.is_completed and gate.global_position.y < gy + 0.3, "Tor bei %.1f" % gate.global_position.y)
	print("==== PHASE 3c ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()
