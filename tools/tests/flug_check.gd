extends "res://tools/tests/play_base.gd"
## Flug-Skill (Odette trägt Marlo an den Krallen) mit der echten Steuerung auf dem Trainingsplatz.
## godot --headless --fixed-fps 60 --path . res://tools/tests/flug_check.tscn

const SCENE: String = "res://scenes/levels/trainingsplatz.tscn"


func _ready() -> void:
	_run.call_deferred()


## Abspringen und in der Luft noch einmal Springen drücken und halten.
func _take_off() -> void:
	await _tap(&"jump")
	await _wait(0.15)
	_act(&"jump", true)
	await _wait(0.25)


func _run() -> void:
	lv = (load(SCENE) as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.0)
	var start: Vector3 = p.global_position
	await _take_off()
	_ok("Ohne Fähigkeit bleibt es beim Flattern", _state() == &"Flutter", str(_state()))
	_release_all()
	await _wait(2.0)

	GameState.unlock(&"flight", false)
	await _put(start)
	await _take_off()
	_ok("Mit Fähigkeit beginnt der Flug mit dem Zupacken", _state() == &"Flight" and p.anim.current() == &"FlyStart", "%s, Animation %s" % [_state(), p.anim.current()])
	await _wait(3.0)
	var up: float = p.global_position.y - start.y
	_ok("Springen halten = steigen", up > 15.0 and _state() == &"Flight", "%.1f m in 3,4 s, %.1f m/s" % [up, p.velocity.y])
	_ok("Animation Fly läuft", p.anim.current() == &"Fly", str(p.anim.current()))
	_ok("Kamera steigt mit", absf(rig.anchor_y - p.global_position.y) < 2.5, "Kamera %.1f, Figur %.1f" % [rig.anchor_y, p.global_position.y])
	_act(&"jump", false)
	await _wait(1.5)
	_ok("Loslassen = gleitend sinken", _state() == &"Flight" and p.velocity.y < -1.0 and p.velocity.y > -3.5 and p.anim.current() == &"FlyGlide",
		"%.1f m/s, Animation %s" % [p.velocity.y, p.anim.current()])
	var from: Vector3 = p.global_position
	_act(&"jump", true)
	_aim(from + Vector3(0, 0, -40)); _stick(1.0)
	await _wait(2.0)
	var flat: float = Vector2(p.global_position.x - from.x, p.global_position.z - from.z).length()
	_ok("Lenken im Flug", flat > 13.0, "%.1f m in 2 s" % flat)
	_ok("Marlo pendelt beim Vorwärtsfliegen nach hinten", p.body.basis.get_euler().x < -0.1 and p.body.position.z > 0.1,
		"Vorlage %.0f°, Körper %.2f m hinter dem Drehpunkt" % [rad_to_deg(p.body.basis.get_euler().x), p.body.position.z])
	_aim(p.global_position + Vector3(40, 0, 0))                # scharfe Kurve nach rechts: Er schwingt nach außen
	var bank: float = 0.0
	for i in 20:
		await _wait(0.05)
		bank = minf(bank, p.body.basis.get_euler().z)
	_ok("Schräglage in der Kurve", bank < -0.12, "%.0f°" % rad_to_deg(bank))
	_stick(0.0)
	await _wait(10.0)
	up = p.global_position.y - start.y
	_ok("Jede Höhe erreichbar", up > 95.0 and _state() == &"Flight", "%.1f m über dem Start nach rund 16 s" % up)
	_act(&"jump", false)
	await _tap(&"attack")
	_ok("Angriff = loslassen und picken", _state() == &"AirPeck", str(_state()))
	await _wait(0.6)
	_act(&"jump", true); await _wait(0.1); _act(&"jump", false); await _wait(0.3)
	_ok("Danach fängt Odette ihn wieder", _state() == &"Flight", str(_state()))
	await _tap(&"crouch")
	_ok("Ducken = loslassen und stampfen", _state() == &"GroundPound", str(_state()))
	for i in 200:
		await _wait(0.1)
		if p.is_on_floor(): break
	await _wait(1.0)
	_ok("Stampfer bis zum Boden", p.is_on_floor() and _state() in [&"Idle", &"Move"], "%s auf %.1f m" % [_state(), p.global_position.y])

	await _put(start)
	await _take_off()
	await _wait(0.6)
	_act(&"jump", false)
	for i in 100:
		await _wait(0.1)
		if p.is_on_floor(): break
	await _wait(0.4)
	_ok("Sanft absetzen", p.is_on_floor() and _state() == &"Idle" and p.anim.current() == &"FlyLand", "%s, Animation %s" % [_state(), p.anim.current()])
	await _wait(1.0)
	_ok("Danach steht er wieder gerade und Odette sitzt im Rucksack", p.anim.current() == &"Idle" and p.body.basis.is_equal_approx(Basis.IDENTITY)
		and p.body.position.is_equal_approx(Vector3(0, 0.8, 0)), "Animation %s, Körper %s" % [p.anim.current(), p.body.position])

	# Weltrand: Weiter draußen als flight_radius trägt der Wind nicht.
	var info: LevelInfo = get_tree().get_first_node_in_group(&"level_info") as LevelInfo
	var away: Vector3 = Vector3(start.x, 0, start.z).normalized() if Vector3(start.x, 0, start.z).length() > 1.0 else Vector3.FORWARD
	info.flight_radius = Vector3(start.x, 0, start.z).length() + 16.0
	var said: Array[String] = []
	var on_message: Callable = func(id: String) -> void: said.append(id)
	EventBus.hud_message.connect(on_message)
	await _put(start)
	await _take_off()
	_aim(start + away * 80.0); _stick(1.0)
	var farthest: float = 0.0
	for i in 70:
		await _wait(0.1)
		farthest = maxf(farthest, Vector3(p.global_position.x, 0, p.global_position.z).length() - info.flight_radius)
	var end_over: float = Vector3(p.global_position.x, 0, p.global_position.z).length() - info.flight_radius
	_ok("Am Weltrand drückt der Wind zurück und Odette sagt Bescheid", farthest > 0.0 and farthest < 9.0 and end_over < 7.0 and said.has("flight_edge"),
		"höchstens %.1f m über den Rand, am Ende %.1f m, Meldung %s" % [farthest, end_over, said.has("flight_edge")])
	_stick(0.0)
	_act(&"jump", false)
	EventBus.hud_message.disconnect(on_message)
	info.flight_radius = 0.0
	_report("Flug-Skill")
	get_tree().quit(1 if fails > 0 else 0)
