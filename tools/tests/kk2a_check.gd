extends "res://tools/tests/play_base.gd"
## Klapperklippen 2.0 (Teil A, nur lokal): Strand, Klapperfels, Steilklippe – echte Wege mit der echten Steuerung.

## Simse des Wendelpfads (aus tools/blender/island_shape.py, x/z)
var LEDGES: Array = []

func _ready() -> void:
	var f: FileAccess = FileAccess.open("res://tools/tests/kk2_ledges.txt", FileAccess.READ)
	while f and not f.eof_reached():
		var v: PackedFloat64Array = f.get_line().split_floats(",")
		if v.size() == 3: LEDGES.append(Vector3(v[0], v[2], v[1]))
	_run.call_deferred()

func _ledge(i: int) -> Vector3:
	return LEDGES[i]

func _cannon(c: Node3D, land_check: Callable, name: String, flight: float) -> void:
	await _put(c.global_position + Vector3(0, 0.2, 1.8))
	await _walk(c.global_position, 1.2)
	var caught: bool = _state() == &"Cannon"
	await _tap(&"jump")
	await _wait(flight)
	for i in 30:
		if p.is_on_floor(): break
		await _wait(0.1)
	_ok(name, caught and land_check.call(), "gefangen %s, gelandet bei %s" % [caught, p.global_position.snapped(Vector3.ONE * 0.1)])

func _run() -> void:
	lv = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await _wait(1.2)
	_ok("Start auf dem Strand", p.is_on_floor(), "y %.2f" % p.global_position.y)
	_ok("Erster Hüpfer auf den Dünenfels", await _hop(Vector3(-7, 1.0, 50.5), Vector3(-7, 3.2, 46)))
	await _put(Vector3(24, 2.2, 7.5))
	_ok("Rampe hoch auf den Felssockel", (await _walk(Vector3(8, 9, -10), 7.0)).y > 8.5, "y %.1f" % p.global_position.y)
	# Wendelpfad um den Klapperfels
	var sp: Array = [Vector3(5.1, 9.0, -9.6)]
	for i in LEDGES.size(): sp.append(_ledge(i))
	sp.append(Vector3(-4.5, 23.0, -15.0))
	await _chain("Wendelpfad bis zum Mittelteil", sp)
	# Geysir -> Sims an der Spitze -> Ranken -> Gipfel
	var gey: Geyser = N("Turm/TurmGeysir") as Geyser
	await _put(gey.global_position)
	for i in 100:
		if gey.erupting(): break
		await _wait(0.05)
	await _fly(Vector3(-5.6, 30.5, -17.2), 4.0, false, 29.0)
	_ok("Geysir trägt zum Sims oder direkt an die Ranken", p.global_position.y > 30.0, "y %.1f, Zustand %s" % [p.global_position.y, _state()])
	await _put(Vector3(-5.6, 30.5, -17.0))
	await _walk(Vector3(2, 37, -17), 5.0)
	_ok("Ranken hoch zum Gipfel", p.global_position.y > 36.5, "y %.1f, Zustand %s" % [p.global_position.y, _state()])
	var isl: Vector3 = N("Wiese/Insel").global_position
	await _cannon(N("Turm/GipfelKanone"), func() -> bool: return p.is_on_floor() and Vector2(p.global_position.x - isl.x, p.global_position.z - isl.z).length() < 6.0, "Gipfel-Kanone schießt zur schwebenden Insel", 2.2)
	# Seilrutsche von der Insel zum Strand
	var zl: Node3D = N("Wiese/InselSeil")
	await _put(zl.global_position + Vector3(0, -2.4, 0.6))
	await _tap(&"jump")
	var rode: bool = false
	for i in 60:
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and p.is_on_floor(): break
	_ok("Seilrutsche Insel -> Strand", rode and p.global_position.y < 8.0 and p.global_position.z > 40.0, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	# Steilklippe: Aufwind -> Absatz, Felstritte -> Kante, Seilrutsche -> Klapperfels, Kanone zurück
	await _put(Vector3(-6, 7.0, -47.3))
	await _tap(&"jump"); await _wait(0.3)
	await _fly(Vector3(-6, 17, -54.5), 5.0, true, 17.5)
	_ok("Aufwind trägt auf den Absatz", p.is_on_floor() and absf(p.global_position.y - 17.0) < 0.7, "y %.1f" % p.global_position.y)
	var wind: Node = N("Klippe/Wind")
	var steps: Array = [Vector3(-2, 17, -55), Vector3(-4, 19.2, -57.6), Vector3(-9, 21.4, -57.4), Vector3(-14, 23.6, -57.6), Vector3(-17, 26, -62)]
	var good: int = 0
	for i in steps.size() - 1:
		for k in 100:  # wie ein Spieler: Böe abwarten
			if not wind.gusting(): break
			await _wait(0.05)
		if await _hop(steps[i], steps[i + 1], 2.7 if i + 2 < steps.size() else 6.0): good += 1
	_ok("Felstritte im Wind bis zur Kante (Böen abwarten)", good == steps.size() - 1, "%d/%d" % [good, steps.size() - 1])
	var zip: Node3D = N("Klippe/Seilrutsche")
	await _put(zip.global_position + Vector3(0, -2.4, -0.5))
	await _tap(&"jump")
	rode = false
	for i in 60:
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and p.is_on_floor(): break
	_ok("Seilrutsche Kante -> Klapperfels", rode and absf(p.global_position.y - 23.0) < 0.8, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	await _cannon(N("Turm/TurmKanone"), func() -> bool: return p.is_on_floor() and absf(p.global_position.y - 26.0) < 0.8, "Turm-Kanone schießt auf die Klippenkante", 1.6)
	# Brandungsfels: Muschel -> Trittfels -> Palme drumherum klettern -> Absprung
	var clam: Node3D = N("Strand/Sprungmuschel")
	await _bounce(clam, Vector3(-13, 4.5, 69), clam.global_position.y + 5.0, Vector3(0, 0, -2.0))
	_ok("Sprungmuschel auf den Trittfels", p.is_on_floor() and absf(p.global_position.y - 4.5) < 0.7, "y %.1f" % p.global_position.y)
	var palm: Node3D = N("Strand/FelsPalme")
	await _put(palm.global_position + Vector3(1.6, 0, 0.6))
	_aim(palm.global_position); _stick(1.0); await _wait(0.6); _stick(0.0)
	_act(&"move_forward", true); await _wait(1.6); _act(&"move_forward", false)
	var rock: Vector3 = Vector3(-22, 9, 64)
	for i in 60:
		var out: Vector3 = (p.global_position - palm.global_position) * Vector3(1, 0, 1)
		if out.normalized().dot(((rock - palm.global_position) * Vector3(1, 0, 1)).normalized()) > 0.9: break
		_act(&"move_right", true); await _wait(0.05)
	_act(&"move_right", false)
	await _tap(&"jump")
	await _fly(rock, 3.0, false)
	_ok("Palme umrunden und auf den Brandungsfels springen", p.is_on_floor() and absf(p.global_position.y - 9.0) < 0.7, "y %.1f" % p.global_position.y)
	var bclam: Node3D = N("Strand/BogenMuschel")
	await _bounce(bclam, Vector3(37, 9, 61.5), 9.6, Vector3(-2.0, 0, 0))
	_ok("Gehaltener Muschel-Sprung auf den Felsbogen", p.is_on_floor() and absf(p.global_position.y - 9.0) < 0.7, "y %.1f" % p.global_position.y)
	_report("KLAPPERKLIPPEN 2.0 A")
	get_tree().quit()
