extends Node
## Screenshots der Systeme-Ecke (nur lokal, mit Bildausgabe starten).
var out: String = "/home/claude/shots_p3/"
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _tap(action: StringName) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = true
	Input.parse_input_event(ev); await _wait(0.08)
	var up: InputEventAction = InputEventAction.new(); up.action = action; up.pressed = false
	Input.parse_input_event(up); await _wait(0.1)
func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	level.get_node("DebugOverlay").visible = false
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	var se: Node3D = level.get_node("SystemeEcke")
	p.global_position = se.to_global(Vector3(0, 0.3, 7)); rig.yaw = 0.0; rig.yaw_goal = 0.0
	await _wait(1.5)
	await _shot("a1_ecke")
	p.global_position = se.to_global(Vector3(0.5, 0.3, 2.2)); await _wait(0.8)
	await _shot("a2_npc_nah")
	await _tap(&"interact"); await _wait(1.5)
	await _shot("a3_dialog")
	for i in 8:
		await _tap(&"jump"); await _wait(0.4)
	await _wait(0.6)
	await _shot("a4_belohnung")
	p.global_position = se.get_node("Belohnung").global_position - Vector3(0, 1.0, 0)
	await _wait(1.0)
	await _shot("a5_jubel")
	await _wait(2.5)
	p.global_position = se.to_global(Vector3(-4, 0.3, 3.0)); await _wait(0.25)
	await _shot("a6_treffer")
	get_tree().quit()
