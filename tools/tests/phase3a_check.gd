extends Node
## Phase-3a-Prüfung (nur lokal): Zähler, Dialog, Zahnrad-Jubel, Schaden, Öldosen, Sturz, Niederlage, HUD.
var results: Array[String] = []
var fails: int = 0
var events: Dictionary = {}

func _ok(name: String, cond: bool, info: String) -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _tap(action: StringName) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = true
	Input.parse_input_event(ev); await _wait(0.08)
	var up: InputEventAction = InputEventAction.new(); up.action = action; up.pressed = false
	Input.parse_input_event(up); await _wait(0.1)

func _ready() -> void:
	for sig: String in ["dialogue_started", "dialogue_finished", "gear_celebration_started", "gear_celebration_finished", "player_defeated", "player_hurt"]:
		events[sig] = 0
		EventBus.connect(sig, func(_a: Variant = null) -> void: events[sig] += 1)
	_run.call_deferred()

func _put(p: Player, pos: Vector3) -> void:
	p.global_position = pos; p.velocity = Vector3.ZERO
	await _wait(0.4)

func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	var p: Player = level.get_node("Player")
	var se: Node3D = level.get_node("SystemeEcke")
	await _wait(0.6)
	_ok("Gesamtzahlen", GameState.total(&"gear") >= 3 and GameState.total(&"oil_can") == 2 and GameState.total(&"screw") >= 20,
		"Zahnräder %d, Schrauben %d, Öldosen %d, Schlüssel %d" % [GameState.total(&"gear"), GameState.total(&"screw"), GameState.total(&"oil_can"), GameState.total(&"clock_key")])
	await _put(p, se.to_global(Vector3(0, 0.3, 6.5)))
	_ok("Schraube zählt", GameState.count(&"screw") >= 1, "Schrauben %d" % GameState.count(&"screw"))
	# Dialog
	await _put(p, se.to_global(Vector3(0, 0.3, 2.0)))
	await _tap(&"interact")
	_ok("Dialog startet", events.dialogue_started == 1 and p.input_locked, "gestartet %d, gesperrt %s" % [events.dialogue_started, p.input_locked])
	for i in 9:
		await _tap(&"jump"); await _wait(0.5)
		if events.dialogue_finished > 0: break
	await _wait(0.2)
	var reward: Collectible = se.get_node("Belohnung")
	_ok("Dialog endet + Belohnung", events.dialogue_finished == 1 and not p.input_locked and reward.visible, "beendet %d, Zahnrad sichtbar %s" % [events.dialogue_finished, reward.visible])
	# Zahnrad-Jubel
	await _put(p, reward.global_position - Vector3(0, 1.0, 0))
	var ap: AnimationPlayer = p.find_children("*", "AnimationPlayer", true, false)[0]
	_ok("Zahnrad-Jubel", events.gear_celebration_started == 1 and p.input_locked and ap.current_animation == "Cheer", "Animation %s" % ap.current_animation)
	_ok("HUD zeigt Zahnräder", (level.get_node("Hud/Counters").get_child(0) as Control).visible, "Zeile sichtbar")
	await _wait(2.6)
	_ok("Jubel vorbei", events.gear_celebration_finished == 1 and not p.input_locked and GameState.count(&"gear") == 1, "Zahnräder %d" % GameState.count(&"gear"))
	# Schaden
	var hp: int = GameState.health
	await _put(p, se.to_global(Vector3(-4, 0.3, 3.0)))
	_ok("Seeigel trifft", GameState.health == hp - 1 and p.damage.is_invulnerable(), "Leben %d -> %d, Zustand %s" % [hp, GameState.health, p.state_machine.state_name()])
	await _wait(2.0)
	# Öldosen
	for n: String in ["Oeldose1", "Oeldose2"]:
		await _put(p, (se.get_node(n) as Node3D).global_position - Vector3(0, 0.8, 0))
	_ok("2 Öldosen = +1 Segment", GameState.max_health == 6 and GameState.health == 6, "Leben %d / %d" % [GameState.health, GameState.max_health])
	# Sturz
	await _put(p, Vector3(0, 0.3, 6)); await _wait(1.0)
	p.global_position = Vector3(0, -25, 6)
	await _wait(0.3)
	_ok("Sturz: -1 und zurück auf sicheren Boden", GameState.health == 5 and p.global_position.y > -1.0, "Leben %d, y %.1f" % [GameState.health, p.global_position.y])
	await _wait(2.0)
	# Niederlage
	GameState.health = 1
	await _put(p, se.to_global(Vector3(-4, 0.3, 3.0)))
	await _wait(p.damage.collapse_time + 0.5)   # erst der Zusammenbruch, dann der Rücksetzpunkt
	_ok("Niederlage: volle Segmente, zurück zum Start", events.player_defeated == 1 and GameState.health == GameState.max_health and p.global_position.distance_to(Vector3(0, 0.15, 6)) < 1.5,
		"Leben %d, Position %s" % [GameState.health, p.global_position])
	print("==== PHASE 3a ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()
