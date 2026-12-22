extends "res://tools/tests/play_base.gd"
## Klapperklippen 2.0 (Teil C, nur lokal): die Himmels-Etagen – Wege mit der echten Steuerung.

func _ready() -> void:
	_load_points()
	_run.call_deferred()

func _run() -> void:
	lv = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await _wait(1.2)
	# Runde 1-2: Gipfel -> Kronen-Wendel -> Plateau -> Leiter -> Glockenstube
	var cr: Array = [Vector3(4.5, 37, -16)]
	for i in 9: cr.append(PTS["Krone%d" % i])
	cr.append(PTS["KronenPlateau"] + Vector3(-3.5, 0, 0))
	await _chain("Kronen-Wendel vom Gipfel zum Plateau (52 m)", cr)
	var tw: Node3D = N("Himmel/Glockenturm")
	await _put(tw.global_position + Vector3(0, 0, -3.6))
	_aim(tw.global_position)
	_ok("Leiter hoch in die Glockenstube (59 m)", await _climb(tw.global_position.y + 7.3, 6.0), "y %.1f" % p.global_position.y)
	_report("KLAPPERKLIPPEN 2.0 C (Himmel)")
	get_tree().quit()
