extends Node
## Screenshots + Budget-Messung im Showroom (nur lokal, mit Bildausgabe starten).
var out: String = "/home/claude/shots_p2/"
func _ready() -> void:
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var prims: float = Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
	var calls: float = Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	print("BUDGET %s: %d Dreiecke, %d Draw Calls" % [n, prims, calls])
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _place(p: Player, rig: CameraRig, pos: Vector3, yaw_deg: float) -> void:
	p.global_position = pos; p.velocity = Vector3.ZERO
	rig.yaw = deg_to_rad(yaw_deg); rig.yaw_goal = rig.yaw
	await _wait(1.2)
func _run() -> void:
	var level: Node3D = (load("res://scenes/levels/trainingsplatz.tscn") as PackedScene).instantiate()
	add_child(level)
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	await _wait(1.0)
	await _shot("s01_start")
	await _place(p, rig, Vector3(0, 0.2, -26), 0); await _shot("s02_terrain_reihe1")
	await _place(p, rig, Vector3(-12, 0.2, -38), 0); await _shot("s03_terrain_reihe2")
	await _place(p, rig, Vector3(0, 0.2, -50), 0); await _shot("s04_requisiten")
	await _place(p, rig, Vector3(-40, 0.2, -28), -30); await _shot("s05_parcours")
	await _place(p, rig, Vector3(40, 0.2, -27), 0); await _shot("s06_raetsel")
	rig.config.distance = 4.0
	await _place(p, rig, Vector3(-28, 0.2, -50), 180); await _shot("s07_rusty_nah")
	Input.action_press("move_back"); await _wait(0.5); await _shot("s08_rusty_lauf"); Input.action_release("move_back")
	get_tree().quit()
