extends Node
## Leistungs-Messung Klapperklippen (nur lokal, mit Bildausgabe): Spieler an vielen Orten, Kamera in 4 Richtungen.
## Meldet je Ort die höchsten Draw Calls / Dreiecke; Budget: 120 Draw Calls, 60.000 Dreiecke.
var spots: Array = [["Start", Vector3(0, 1, 56)], ["Hub", Vector3(4, 2, 22)], ["Sockel", Vector3(6, 9, -6)], ["Mitte", Vector3(4, 23, -18)],
	["Gipfel", Vector3(2, 37, -17)], ["Hafen", Vector3(50, 2, -2)], ["Kai", Vector3(62, 2, 18)], ["Leuchtturm", Vector3(58, 8, -26)],
	["Muehle", Vector3(48, 20, -46)], ["Terrasse1", Vector3(36, 5, -34)], ["Bank", Vector3(0, 7, -47)], ["Kante", Vector3(-10, 26, -64)],
	["See", Vector3(-30, 2, -10)], ["Wiese", Vector3(-40, 3, 30)], ["Baumhaus", Vector3(-50, 24.5, 16)], ["Insel", Vector3(-33, 30, 33)],
	["Arena", Vector3(30, 1.2, 38)], ["Hoehle", Vector3(0, 0.3, -14)], ["Krone", Vector3(16, 52, -9.5)], ["Glocke", Vector3(16, 59.3, -9.5)],
	["Adlerhorst", Vector3(-20, 44, -66)], ["Garten", Vector3(-38, 68, 18)], ["Weide", Vector3(-52, 38, 44)], ["Moewenfels", Vector3(86, 20, -13)],
	["Baumdorf", Vector3(-58, 27.5, 35)], ["Halle", Vector3(-19, 0.8, -68)]]
func _ready() -> void:
	_run.call_deferred()
func _run() -> void:
	var lv: Node3D = (load(OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	var p: Player = lv.get_node("Player")
	var rig: CameraRig = lv.get_node("CameraRig")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await get_tree().create_timer(1.0).timeout
	var worst_dc: int = 0
	var worst_tri: int = 0
	for s: Array in spots:
		var best: Array = [0, 0]
		for yaw in [0.0, 90.0, 180.0, 270.0]:
			p.state_machine.transition_to(&"Air")
			p.global_position = s[1] + Vector3.UP * 0.4; p.velocity = Vector3.ZERO
			rig.yaw = deg_to_rad(yaw); rig.yaw_goal = rig.yaw; rig.anchor_y = s[1].y
			await get_tree().create_timer(0.5).timeout
			var dc: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
			var tri: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
			best = [maxi(best[0], dc), maxi(best[1], tri)]
		worst_dc = maxi(worst_dc, best[0]); worst_tri = maxi(worst_tri, best[1])
		print("BUDGET %-11s %4d Draw Calls  %6d Dreiecke%s" % [s[0], best[0], best[1], "  <-- ZU VIEL" if best[0] > 120 or best[1] > 60000 else ""])
	print("BUDGET MAXIMUM %d Draw Calls, %d Dreiecke" % [worst_dc, worst_tri])
	get_tree().quit()
