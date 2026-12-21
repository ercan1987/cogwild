extends Node
## Phase-2-Prüfung (nur lokal): Animationen, Baukasten-Kollision, Rätsel-Kette, Schrauben.
var results: Array[String] = []
var fails: int = 0
var picked: int = 0

func _ok(name: String, cond: bool, info: String) -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _ready() -> void:
	_run.call_deferred()

func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	EventBus.collectible_picked.connect(func(_k: StringName, _w: Vector3) -> void: picked += 1)
	var p: Player = level.get_node("Player")
	var sr: Node3D = level.get_node("BaukastenShowroom")
	await _wait(0.5)
	var ap: AnimationPlayer = p.find_children("*", "AnimationPlayer", true, false)[0]
	_ok("Animationen", ap.get_animation_list().size() >= 10, str(ap.get_animation_list()))
	Input.action_press("move_forward"); await _wait(0.4)
	_ok("Lauf-Animation", ap.current_animation == "Run", "aktuell: %s, Tempo %.2f" % [ap.current_animation, ap.speed_scale])
	Input.action_release("move_forward"); await _wait(0.4)
	# Baukasten-Kollision: auf terrace_block (Oberkante 1.19) und terrace_block_tall (2.19) landen
	for n: String in ["TerraceBlock", "TerraceBlockTall"]:
		var piece: Node3D = sr.get_node("Terrain/" + n)
		p.global_position = piece.global_position + Vector3(0, 4, 0); p.velocity = Vector3.ZERO
		await _wait(1.2)
		_ok("Kollision " + n, p.is_on_floor() and p.global_position.y > 1.0, "steht auf y = %.2f" % p.global_position.y)
	# Rätsel: 2 Schalter stampfen, Zielscheibe hauen -> Tor fährt hoch
	var gate: Node3D = sr.get_node("Raetsel/Tor"); var gate_y: float = gate.global_position.y
	for s: String in ["Schalter1", "Schalter2"]:
		var sw: Node3D = sr.get_node("Raetsel/" + s)
		p.global_position = sw.global_position + Vector3(0, 3.5, 0); p.velocity = Vector3.ZERO
		await _wait(0.25)
		Input.action_press("crouch"); await _wait(0.1); Input.action_release("crouch")
		await _wait(1.2)
		_ok("Stampf-Schalter " + s, (sw as Triggerable).is_completed, "ausgelöst")
	var counter: LogicCounter = sr.get_node("Raetsel/LogicCounter")
	_ok("LogicCounter nach 2 Schaltern", not counter.is_completed and counter.progress() == 2, "%d / %d" % [counter.progress(), counter.needed()])
	var tgt: Node3D = sr.get_node("Raetsel/Zielscheibe")
	p.global_position = tgt.global_position + Vector3(0, 0.3, 1.5); p.velocity = Vector3.ZERO
	p.facing = 0.0
	await _wait(0.6)
	Input.action_press("attack"); await _wait(0.1); Input.action_release("attack"); await _wait(0.6)
	_ok("Zielscheibe", (tgt as Triggerable).is_completed, "getroffen")
	await _wait(1.5)
	_ok("Tor öffnet", counter.is_completed and gate.global_position.y > gate_y + 3.0, "Tor-Höhe %.2f -> %.2f" % [gate_y, gate.global_position.y])
	# Schrauben-Pfade
	var path: Path3D = sr.get_node("Raetsel/Schrauben_Belohnung")
	var screws: Array[Node] = path.get_children().filter(func(c: Node) -> bool: return c.has_meta(&"screw_path"))
	_ok("ScrewPath verteilt", screws.size() == 8, "%d Schrauben" % screws.size())
	for s: Node in screws.slice(0, 3):
		p.global_position = (s as Node3D).global_position - Vector3(0, 0.6, 0); p.velocity = Vector3.ZERO
		await _wait(0.3)
	_ok("Schrauben einsammeln", picked == 3, "%d Signale" % picked)
	await _wait(0.8)
	_ok("Schrauben verschwinden", path.get_children().filter(func(c: Node) -> bool: return c.has_meta(&"screw_path")).size() == 5, "Rest %d" % path.get_child_count())
	print("==== PHASE 2 ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()
