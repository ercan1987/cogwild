extends Node
## Klapperklippen: Rundgang mit Screenshots + Budget-Messung (nur lokal, mit Bildausgabe starten).
var out: String = "/home/claude/shots_p3/"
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
	var level: Node3D = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(level)
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	await _wait(1.5)
	print("TOTALS gear %d screw %d robot %d oil %d key %d" % [GameState.total(&"gear"), GameState.total(&"screw"), GameState.total(&"robot"), GameState.total(&"oil_can"), GameState.total(&"clock_key")])
	await _shot("k01_start")
	var spots: Array = [["k02_hafen", Vector3(40, 3, 0), -90.0], ["k03_leuchtturm", Vector3(58, 3, -10), -60.0], ["k04_muehle", Vector3(40, 7, -30), -30.0],
		["k05_klippe", Vector3(0, 3, -26), 0.0], ["k06_see", Vector3(-30, 3, 10), 60.0], ["k07_hoehle", Vector3(-20, 0.5, -6), 90.0],
		["k08_wiese", Vector3(-30, 3, 52), 120.0], ["k09_arena", Vector3(30, 2, 26), -90.0], ["k10_klippe_oben", Vector3(0, 25, -58), 180.0]]
	for s: Array in spots:
		var pos: Vector3 = s[1]
		p.global_position = pos; p.velocity = Vector3.ZERO
		rig.yaw = deg_to_rad(s[2]); rig.yaw_goal = rig.yaw
		rig.anchor_y = pos.y
		await _wait(1.3)
		await _shot(s[0])
	get_tree().quit()
