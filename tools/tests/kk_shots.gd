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
	var spots: Array = [["k02_hub", Vector3(4, 2, 24), 0.0], ["k03_wendel", Vector3(12, 11.7, -10), 40.0], ["k04_gipfel", Vector3(2, 37, -17), 150.0],
		["k05_hafen", Vector3(48, 2, -8), -110.0], ["k06_kran", Vector3(66, 12.3, 16), 0.0], ["k07_muehle", Vector3(36, 5, -30), -40.0],
		["k08_bank", Vector3(-4, 7, -46), 0.0], ["k09_wasserfall", Vector3(-26, 2, -36), 40.0], ["k10_kante", Vector3(-12, 26, -63), 150.0],
		["k11_wiese", Vector3(-38, 3.5, 34), 60.0], ["k12_baumhaus", Vector3(-50, 24.5, 16), 140.0], ["k13_hoehle", Vector3(-10, 0.3, -14), 90.0],
		["k14_strand", Vector3(20, 1, 56), -30.0], ["k15_arena", Vector3(28, 1.2, 38), -90.0]]
	for s: Array in spots:
		var pos: Vector3 = s[1]
		p.global_position = pos; p.velocity = Vector3.ZERO
		rig.yaw = deg_to_rad(s[2]); rig.yaw_goal = rig.yaw
		rig.anchor_y = pos.y
		await _wait(1.3)
		await _shot(s[0])
	get_tree().quit()
