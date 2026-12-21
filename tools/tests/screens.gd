extends Node
## Macht Screenshots vom Trainingsplatz (nur lokal). Start mit Bildausgabe:
## godot --path . res://tools/tests/screens.tscn
var out: String = "/home/claude/shots_p1/"
func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(out)
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	await _wait(1.0)
	await _shot("01_start")
	p.global_position = Vector3(-13, 0.2, -4); rig.yaw = 0.0; rig.yaw_goal = 0.0
	await _wait(1.0)
	await _shot("02_sprunghoehen")
	Input.action_press("crouch"); await _wait(0.05); Input.action_press("jump"); await _wait(0.45)
	await _shot("03_salto"); Input.action_release("jump"); Input.action_release("crouch"); await _wait(1.2)
	p.global_position = Vector3(9.5, 0.2, -4); await _wait(1.0)
	await _shot("04_kantenhilfe")
	p.global_position = Vector3(8, 1.2, 10); rig.yaw = -PI * 0.5; rig.yaw_goal = rig.yaw; await _wait(1.0)
	await _shot("05_flatterluecken")
	p.global_position = Vector3(-46, 0.2, 20); rig.yaw = -PI * 0.5; rig.yaw_goal = rig.yaw; await _wait(1.0)
	await _shot("06_rampen")
	p.global_position = Vector3(16, 0.2, 24); await _wait(1.6)
	await _shot("07_kamerazone")
	p.global_position = Vector3(-4, 0.2, 29); rig.yaw = 0.0; rig.yaw_goal = 0.0; await _wait(1.0)
	Input.action_press("attack"); await _wait(0.12); Input.action_release("attack")
	await _shot("08_krallenhieb")
	await _wait(0.5)
	Input.action_press("first_person"); await _wait(0.05); Input.action_release("first_person")
	var ev := InputEventAction.new(); ev.action = &"first_person"; ev.pressed = true; Input.parse_input_event(ev)
	await _wait(0.4)
	await _shot("09_egoblick")
	get_tree().quit()
