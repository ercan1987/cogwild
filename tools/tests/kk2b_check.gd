extends "res://tools/tests/play_base.gd"
## Klapperklippen 2.0 (Teil B, nur lokal): Zahlen und Verdrahtung, Windmühlenhügel, Sandrutsche, Riesenbaum + Wolken,
## Hafen (Leuchtturm, Kran, Seilrutsche), Gezeitenhöhle und Wasser – mit der echten Steuerung.

func _ready() -> void:
	_run.call_deferred()

func _top(path: String, y_off: float = 0.0) -> Vector3:
	return N(path).global_position + Vector3.UP * y_off

func _climb_to(target_y: float, seconds: float) -> void:
	_act(&"move_forward", true)
	for i in int(seconds / 0.05):
		await _wait(0.05)
		if p.is_on_floor() and p.global_position.y > target_y - 0.5: break
	_act(&"move_forward", false)
	await _wait(0.4)

func _run() -> void:
	lv = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await _wait(1.2)
	_ok("Gesamtzahlen Welt 1", GameState.total(&"gear") == 10 and GameState.total(&"screw") == 100 and GameState.total(&"robot") == 5
		and GameState.total(&"oil_can") == 2 and GameState.total(&"clock_key") == 5, "Zahnräder %d, Schrauben %d, Schlüssel %d" % [GameState.total(&"gear"), GameState.total(&"screw"), GameState.total(&"clock_key")])
	var missing: Array[String] = []
	var broken: Array[String] = []
	for n: Node in lv.find_children("*", "", true, false):
		for prop: String in ["dialogue_ids", "repeat_ids"]:
			var ids: Variant = n.get(prop)
			if ids is PackedStringArray:
				for id: String in ids:
					if not DialogueDB.has_line(id): missing.append(id)
		if n is LogicCounter:
			for s: NodePath in (n as LogicCounter).sources:
				if not n.get_node_or_null(s) is Triggerable: broken.append("%s -> %s" % [n.name, s])
			if n.get_node_or_null((n as LogicCounter).reward_target) == null: broken.append("%s: Ziel fehlt" % n.name)
	_ok("Alle Dialog-IDs vorhanden", missing.is_empty(), str(missing))
	_ok("Rätsel-Verdrahtung", broken.is_empty(), str(broken))
	# Windmühlenhügel: Rampe T1 -> T2, Muschel -> T3, Bröckeltritte -> T4, Mühlenstufen -> Ausguck
	await _put(Vector3(33.5, 5.0, -27.6))
	_ok("Rampe auf Terrasse 2", (await _walk(Vector3(44.5, 10, -35.5), 6.0)).y > 9.5, "y %.1f" % p.global_position.y)
	var clam: Node3D = N("Muehle/TerrassenMuschel")
	await _bounce(clam, Vector3(50, 15, -42), 15.6, Vector3(0, 0, 2.0))
	_ok("Muschel auf Terrasse 3", p.is_on_floor() and absf(p.global_position.y - 15.0) < 0.7, "y %.1f" % p.global_position.y)
	await _chain("Bröckeltritte auf Terrasse 4", [Vector3(47.5, 15, -41), _top("Muehle/Broeckel0"), _top("Muehle/Broeckel1"), Vector3(49.5, 20, -46.5)])
	var st: Array = [Vector3(49.5, 20, -46.5)]
	for i in 9: st.append(_top("Muehle/MuehlenStufe%d" % i))
	st.append(_top("Muehle/Ausguck"))
	await _chain("Mühlenstufen bis zum Ausguck", st)
	# Sandrutsche ins Meer
	await _put(Vector3(53.8, 20.0, -50.0))
	rig.yaw = deg_to_rad(-90.0); rig.yaw_goal = rig.yaw
	_act(&"move_forward", true); await _wait(0.4); _act(&"move_forward", false)
	var slid: bool = false
	for i in 80:
		await _wait(0.05)
		slid = slid or _state() == &"Slide"
		if _state() == &"Swim": break
	_ok("Sandrutsche von der Mühle ins Meer", slid and _state() == &"Swim", "Zustand %s bei %s" % [_state(), p.global_position.snapped(Vector3.ONE * 0.1)])
	# Riesenbaum: Pilz-Simse, Sprungpilz zum Baumhaus, Wolken zur Insel
	var tree: Vector3 = _top("Wiese/Riesenbaum")
	var sh: Array = [tree + Vector3(7.0, 0, 2.0)]
	for s: Vector2 in [Vector2(0, 2.2), Vector2(75, 4.6), Vector2(150, 7.0), Vector2(225, 9.4), Vector2(300, 11.8), Vector2(15, 14.2)]:
		var a: float = deg_to_rad(s.x)
		sh.append(tree + Vector3(4.8 * cos(a), s.y, -4.8 * sin(a)))
	await _chain("Pilz-Simse um den Riesenbaum", sh)
	_ok("Letzter Sims -> Sprungpilz trägt hoch", await _hop(sh[-1], _top("Wiese/BaumPilz") + Vector3(0, 0.6, 0), 3.0) or p.global_position.y > tree.y + 17.0, "y %.1f" % (p.global_position.y - tree.y))
	await _put(_top("Wiese/BaumPilz", 2.0))
	await _fly(tree + Vector3(0, 20.5, 0), 3.5, true, tree.y + 21.5)
	_ok("Sprungpilz aufs Baumhaus", p.is_on_floor() and absf(p.global_position.y - tree.y - 20.5) < 0.8, "y %.1f" % (p.global_position.y - tree.y))
	var cl: Array = [tree + Vector3(1.0, 20.5, 1.0)]
	for i in 5: cl.append(_top("Wiese/Wolke%d" % i))
	cl.append(_top("Wiese/Insel") + Vector3(1.5, 0, -1.0))
	await _chain("Wolkenpfad zur schwebenden Insel", cl)
	# Leuchtturm: Kurbel aufziehen, Stufen hoch
	GameState.unlock(&"ram_fist", false)
	var crank: Crank = N("Hafen/LeuchtturmKurbel") as Crank
	for i in 3:
		await _put(crank.global_position + crank.global_basis.z * 1.6)
		p.facing = crank.global_rotation.y; rig.yaw = p.facing
		_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.45); _act(&"crouch", false)
	await _wait(1.0)
	_ok("Kurbel fährt Stufen aus", crank.is_completed and N("Hafen/Stufen/Stufe0").visible)
	var ls: Array = [crank.global_position]
	for i in 14: ls.append(_top("Hafen/Stufen/Stufe%d" % i))
	ls.append(_top("Hafen/LeuchtturmZahnrad", -1.1))
	await _chain("Leuchtturm-Stufen bis zum Umgang", ls)
	# Kran-Leiter, Seilrutsche vom Leuchtturm-Fels aufs Hüttendach
	await _put(Vector3(66, 2.0, 15.6))
	_aim(Vector3(66, 2, 20))
	await _climb_to(12.3, 5.0)
	_ok("Kran-Leiter hoch auf die Plattform", p.is_on_floor() and p.global_position.y > 11.8, "y %.1f, Zustand %s" % [p.global_position.y, _state()])
	var zl: Node3D = N("Hafen/LeuchtSeil")
	await _put(zl.global_position + Vector3(0, -2.4, -0.4))
	await _tap(&"jump")
	var rode: bool = false
	for i in 60:
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and p.is_on_floor(): break
	_ok("Seilrutsche Leuchtturm-Fels -> Hüttendach", rode and absf(p.global_position.y - 5.5) < 0.8, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	# Gezeitenhöhle: Schalter stampfen -> Wasser läuft ab
	var water: Node3D = N("Hoehle/GezeitenWasser")
	var high: float = water.global_position.y
	await _put(N("Turm/GezeitenSchalter").global_position + Vector3(0, 4.5, 0))  # hoch genug, dass Rusty beim Stampfen noch fällt
	await _tap(&"crouch"); await _wait(4.5)
	_ok("Gezeiten-Schalter senkt das Höhlenwasser", high > 1.0 and water.global_position.y < 0.0, "%.1f -> %.1f, Schalter %s, Rusty %s %s" % [high, water.global_position.y,
		(N("Turm/GezeitenSchalter") as Triggerable).is_completed, p.global_position.snapped(Vector3.ONE * 0.1), _state()])
	await _put(Vector3(-42, 3.0, -24), 1.5)
	_ok("Schwimmen im See", _state() == &"Swim", "Zustand %s" % _state())
	await _put(Vector3(0, 3.0, 90), 1.5)
	_ok("Schwimmen im Meer", _state() == &"Swim", "Zustand %s" % _state())
	_report("KLAPPERKLIPPEN 2.0 B")
	get_tree().quit()
