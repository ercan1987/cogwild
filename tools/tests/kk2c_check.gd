extends "res://tools/tests/play_base.gd"
## Klapperklippen 2.0 (Teil C, nur lokal): die Himmels-Etagen – Wege mit der echten Steuerung.

func _ready() -> void:
	_load_points()
	_run.call_deferred()

func _ledge_count() -> int:
	var c: int = 0
	for k: String in PTS: if k.begins_with("Sims"): c += 1
	return c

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
	# Runde 3: Seilrutsche Krone -> Adlerhorst, dann von der Kante über die Simse und Ranken hoch
	var zk: Node3D = N("Himmel/KronenSeil")
	await _put(zk.global_position + Vector3(0, -2.4, 0.5))
	await _tap(&"jump")
	var rode: bool = false
	for i in 80:
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and p.is_on_floor(): break
	_ok("Seilrutsche Krone -> Adlerhorst (44 m)", rode and absf(p.global_position.y - 44.0) < 0.8, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	var wind: Node = N("Himmel/HorstWind")
	var hs: Array = [Vector3(-20, 26, -58.5)]
	for i in 5: hs.append(PTS["Sims%d" % (_ledge_count() - 5 + i)])
	var good: int = 0
	for i in hs.size() - 1:
		for k in 100:
			if not wind.gusting(): break
			await _wait(0.05)
		if await _hop(hs[i], hs[i + 1], 2.6) or _state() == &"Climb": good += 1
	_ok("Adlerhorst-Simse im Wind", good == hs.size() - 1, "%d/%d" % [good, hs.size() - 1])
	_aim(Vector3(-20, 40, -66))
	_ok("Ranken hoch auf den Adlerhorst", await _climb(44.0, 7.0), "y %.1f" % p.global_position.y)
	_report("KLAPPERKLIPPEN 2.0 C (Himmel)")
	get_tree().quit()
