extends Node
## Screenshots der Mechanik-Ecke (nur lokal, mit Bildausgabe starten).
var out: String = "/home/claude/shots_m1/"
var p: Player
var rig: CameraRig
var me: Node3D
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _act(a: StringName, on: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = a; ev.pressed = on
	Input.parse_input_event(ev)
func _at(v: Vector3, yaw: float) -> void:
	p.state_machine.transition_to(&"Air")
	p.global_position = me.to_global(v); p.velocity = Vector3.ZERO
	rig.yaw = deg_to_rad(yaw); rig.yaw_goal = rig.yaw
	await _wait(0.6)
func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	level.get_node("DebugOverlay").visible = false
	p = level.get_node("Player"); rig = level.get_node("CameraRig"); me = level.get_node("MechanikEcke")
	await _at(Vector3(4, 0.3, 22), 0.0); await _wait(1.0)
	await _shot("b1_ueberblick")
	await _at(Vector3(-8, 0.2, 1.4), 30.0)
	_act(&"move_forward", true); await _wait(1.2); _act(&"move_forward", false)
	await _shot("b2_palme")
	await _at(Vector3(12, 6.6, 7.2), 0.0)
	_act(&"move_forward", true); await _wait(0.9); _act(&"move_forward", false)
	await _shot("b3_rutsche")
	await _at(Vector3(12, 6.4, 9.8), -60.0)
	_act(&"jump", true); await _wait(0.1); _act(&"jump", false); await _wait(0.8)
	await _shot("b4_seilrutsche")
	await _at(Vector3(-14, 0.3, 12.5), 20.0)
	_act(&"move_forward", true); await _wait(0.6); _act(&"move_forward", false)
	await _shot("b5_kanone")
	_act(&"jump", true); await _wait(0.1); _act(&"jump", false); await _wait(0.45)
	await _shot("b6_flug")
	await _at(Vector3(36, 0.4, 14), 0.0); await _wait(3.0)
	await _shot("b7_geysir")
	get_tree().quit()
