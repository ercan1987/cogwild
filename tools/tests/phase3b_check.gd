extends Node
## Phase-3b-Prüfung (nur lokal): Schwimmen, Tauchen, Luft, Torpedo, Ramm-Faust, Muttern-Spucker.
var results: Array[String] = []
var fails: int = 0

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

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	var p: Player = level.get_node("Player")
	var se: Node3D = level.get_node("SystemeEcke")
	var basin: Node3D = se.get_node("Becken")
	var water: WaterVolume = basin.get_node("Wasser")
	await _wait(0.6)
	var sm: StateMachine = p.state_machine
	# Schwimmen
	p.global_position = water.global_position + Vector3(0, 1.5, 0); p.velocity = Vector3.ZERO
	await _wait(1.2)
	_ok("Schwimmt an der Oberfläche", sm.state_name() == &"Swim" and absf(p.swim.depth() - 0.95) < 0.2, "Zustand %s, Tiefe %.2f" % [sm.state_name(), p.swim.depth()])
	# Abtauchen
	await _tap(&"crouch"); _act(&"crouch", true); await _wait(1.0); _act(&"crouch", false)
	_ok("Taucht ab", sm.state_name() == &"Dive" and p.swim.depth() > 2.0, "Zustand %s, Tiefe %.2f" % [sm.state_name(), p.swim.depth()])
	await _wait(0.5)
	_ok("Luft nimmt ab", p.swim.air < p.movement.air_time - 0.3, "Luft %.1f s" % p.swim.air)
	# Ertrinken
	var hp: int = GameState.health
	p.swim.air = 0.2
	await _wait(0.6)
	_ok("Ohne Luft: Segment weg", GameState.health == hp - 1, "Leben %d -> %d" % [hp, GameState.health])
	# Luftblasen
	var bubbles: Node3D = basin.get_node("Luftblasen")
	p.global_position = bubbles.global_position + Vector3(0, 1.0, 0); p.velocity = Vector3.ZERO
	await _wait(0.4)
	_ok("Luftblasen füllen auf", p.swim.air >= p.movement.air_time - 0.1, "Luft %.1f s" % p.swim.air)
	# Torpedo auf Unterwasser-Ziel
	var tgt: HitTarget = basin.get_node("Tauchziel")
	p.global_position = tgt.global_position + Vector3(0, 0.3, 2.6); p.velocity = Vector3.ZERO; p.facing = 0.0
	await _wait(0.2)
	await _tap(&"attack")
	await _wait(0.5)
	_ok("Torpedo öffnet Unterwasser-Ziel", tgt.is_completed, "Zustand %s" % sm.state_name())
	# Auftauchen und raus springen
	_act(&"jump", true); await _wait(1.6); _act(&"jump", false); await _wait(0.3)
	_ok("Auftauchen", sm.state_name() == &"Swim", "Zustand %s, Tiefe %.2f" % [sm.state_name(), p.swim.depth()])
	await _tap(&"jump"); await _wait(0.25)
	_ok("Aus dem Wasser springen", sm.state_name() == &"Air" and p.global_position.y > water.surface_y() - 0.2, "y %.2f, Oberfläche %.2f" % [p.global_position.y, water.surface_y()])
	await _wait(1.5)
	# Ramm-Faust
	var rock: BreakableRock = se.get_node("Felsen")
	p.global_position = rock.global_position + Vector3(0, 0.2, 2.2); p.velocity = Vector3.ZERO; p.facing = 0.0
	await _wait(0.6)
	await _tap(&"attack"); await _wait(0.6)
	_ok("Krallenhieb sprengt Felsen nicht", not rock.is_completed, "Felsen heil")
	_act(&"crouch", true); await _wait(0.1); await _tap(&"attack"); await _wait(0.5); _act(&"crouch", false)
	_ok("Ramm-Faust sprengt Felsen", rock.is_completed, "Zustand %s" % sm.state_name())
	# Muttern-Spucker
	var target: HitTarget = se.get_node("Scheibe0")
	var nut: NutProjectile = (load("res://scenes/gameplay/projectiles/nut.tscn") as PackedScene).instantiate()
	level.add_child(nut)
	var from: Vector3 = target.hit_position() + Vector3(0, 0.5, 8)
	nut.launch(from, (target.hit_position() - from).normalized() * 30.0 + Vector3.UP * 0.5, p)
	await _wait(0.6)
	_ok("Mutter trifft Zielscheibe", target.is_completed, "Scheibe umgeklappt")
	await _wait(0.5)
	_tap(&"first_person"); await _wait(0.3)
	await _tap(&"attack"); await _wait(0.05)
	_ok("Ego-Blick + Angriff spuckt Mutter", get_tree().get_nodes_in_group(&"nut").size() >= 1, "%d Muttern unterwegs" % get_tree().get_nodes_in_group(&"nut").size())
	print("==== PHASE 3b ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()
