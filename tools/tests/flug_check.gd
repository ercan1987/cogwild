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
	_ok("Mit Fähigkeit beginnt der Flug", _state() == &"Flight", str(_state()))
	await _wait(3.0)
	var up: float = p.global_position.y - start.y
	_ok("Springen halten = steigen", up > 15.0 and _state() == &"Flight", "%.1f m in 3,4 s, %.1f m/s" % [up, p.velocity.y])
	_ok("Animation Fly läuft", p.anim.current() == &"Fly", str(p.anim.current()))
	_ok("Kamera steigt mit", absf(rig.anchor_y - p.global_position.y) < 2.5, "Kamera %.1f, Figur %.1f" % [rig.anchor_y, p.global_position.y])
	_act(&"jump", false)
	await _wait(1.5)
	_ok("Loslassen = langsam sinken", _state() == &"Flight" and p.velocity.y < -1.0 and p.velocity.y > -3.5, "%.1f m/s" % p.velocity.y)
	var from: Vector3 = p.global_position
	_act(&"jump", true)
	_aim(from + Vector3(0, 0, -40)); _stick(1.0)
	await _wait(2.0)
	var flat: float = Vector2(p.global_position.x - from.x, p.global_position.z - from.z).length()
	_ok("Lenken im Flug", flat > 13.0, "%.1f m in 2 s" % flat)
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
	_ok("Sanft absetzen", p.is_on_floor() and _state() == &"Idle" and p.anim.current() != &"Land", "%s, Animation %s" % [_state(), p.anim.current()])
	_report("Flug-Skill")
	get_tree().quit(1 if fails > 0 else 0)
