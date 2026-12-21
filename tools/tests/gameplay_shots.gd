extends Node
## Screenshots der Gameplay-Ecke (nur lokal).
var out: String = "/home/claude/shots_p3/"
func _ready() -> void:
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
	level.get_node("DebugOverlay").visible = false
	var p: Player = level.get_node("Player")
	var rig: CameraRig = level.get_node("CameraRig")
	var ge: Node3D = level.get_node("GameplayEcke")
	for spot: Array in [["c1_kaefer", Vector3(-18, 0.2, 8), 0.0], ["c2_feinde", Vector3(0, 0.2, -1), 0.0], ["c3_pad_wind", Vector3(20, 0.2, 10), 0.0],
			["c4_fluegel", Vector3(0, 0.2, -10), 0.0], ["c5_roboter", Vector3(0, 0.2, 4), 180.0], ["c6_bruno", Vector3(-30, 0.2, 5), 180.0], ["c7_kurbel", Vector3(16, 0.2, 13), 180.0]]:
		p.global_position = ge.to_global(spot[1]); p.velocity = Vector3.ZERO
		rig.yaw = deg_to_rad(spot[2]); rig.yaw_goal = rig.yaw
		GameState.heal_full()
		await _wait(1.2)
		await _shot(spot[0])
	get_tree().quit()
