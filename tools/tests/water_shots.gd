extends Node
## Screenshots Tauchbecken / Ramm-Faust / Ego-Blick (nur lokal).
var out: String = "/home/claude/shots_p3/"
func _ready() -> void:
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _act(action: StringName, pressed: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = pressed
	Input.parse_input_event(ev)
func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	level.get_node("DebugOverlay").visible = false
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	var se: Node3D = level.get_node("SystemeEcke")
	var water: WaterVolume = se.get_node("Becken/Wasser")
	p.global_position = water.global_position + Vector3(0, 1, 2); rig.yaw = 0.0; rig.yaw_goal = 0.0
	await _wait(2.0)
	await _shot("b1_schwimmen")
	_act(&"crouch", true); await _wait(0.1); _act(&"crouch", false); await _wait(0.1)
	_act(&"crouch", true); await _wait(0.8); _act(&"crouch", false)
	_act(&"move_forward", true); await _wait(0.6)
	await _shot("b2_tauchen"); _act(&"move_forward", false)
	p.global_position = se.get_node("Felsen").global_position + Vector3(0, 0.3, 2.4); p.facing = 0.0
	await _wait(1.0)
	_act(&"crouch", true); _act(&"attack", true); await _wait(0.25)
	await _shot("b3_rammfaust"); _act(&"crouch", false); _act(&"attack", false)
	await _wait(0.6)
	p.global_position = se.to_global(Vector3(-16, 0.3, -3)); p.facing = 0.0; rig.yaw = 0.0; rig.yaw_goal = 0.0
	await _wait(1.0)
	_act(&"first_person", true); await _wait(0.1); _act(&"first_person", false)
	rig.pitch = deg_to_rad(-20.0)
	await _wait(0.6)
	await _shot("b4_egoblick")
	get_tree().quit()
