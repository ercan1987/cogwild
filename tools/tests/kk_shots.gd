extends Node
## Klapperklippen: Rundgang mit Screenshots + Budget-Messung (nur lokal, mit Bildausgabe starten).
var out: String = "/home/claude/shots_kk2/"
func _ready() -> void:
	_run.call_deferred()
func _shot(n: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	print("BUDGET %s: %d Dreiecke, %d Draw Calls" % [n, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	get_viewport().get_texture().get_image().save_png(out + n + ".png")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _run() -> void:
	DirAccess.make_dir_recursive_absolute(out)
	var level: Node3D = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(level)
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	await _wait(1.5)
	print("TOTALS gear %d screw %d robot %d oil %d key %d" % [GameState.total(&"gear"), GameState.total(&"screw"), GameState.total(&"robot"), GameState.total(&"oil_can"), GameState.total(&"clock_key")])
	await _shot("k01_start")
	var spots: Array = [["h01_krone", Vector3(8, 41.4, -24), 160.0], ["h02_glocke", Vector3(16, 59.3, -9.5), 120.0], ["h03_adlerhorst", Vector3(-20, 44, -66), 150.0],
		["h04_weide", Vector3(-50, 38, 44), 200.0], ["h05_garten", Vector3(-38, 68, 18), 60.0], ["h06_moewenfels", Vector3(86, 20, -13), 100.0],
		["h07_baumdorf", Vector3(-56, 26.5, 31), 160.0], ["h08_halle", Vector3(-19, 0.8, -66), 0.0]]
	for s: Array in spots:
		var pos: Vector3 = s[1]
		p.global_position = pos; p.velocity = Vector3.ZERO
		rig.yaw = deg_to_rad(s[2]); rig.yaw_goal = rig.yaw
		rig.anchor_y = pos.y
		await _wait(1.3)
		await _shot(s[0])
	get_tree().quit()
