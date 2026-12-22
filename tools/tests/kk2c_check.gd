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
	# Runde 4: Himmels-Archipel
	var ar: Array = [N("Wiese/Insel").global_position + Vector3(-3.5, 0, 0.5)]
	for i in 3: ar.append(PTS["Himmelstritt%d" % i])
	ar.append(PTS["Himmelsweide"] + Vector3(3.0, 0, -2.0))
	await _chain("Himmelstritte zur Himmelsweide (38 m)", ar)
	await _bounce(N("Himmel/WeidenPilz"), PTS["Pilzwolke"] + Vector3(1.0, 0, 1.0), 47.0, Vector3(2.0, 0, 0))
	_ok("Sprungpilz auf die Pilzwolke (46 m)", p.is_on_floor() and absf(p.global_position.y - 46.0) < 0.7, "y %.1f" % p.global_position.y)
	await _put(N("Himmel/PilzAufwind").global_position)
	await _tap(&"jump"); await _wait(0.3)
	await _fly(PTS["Windturm"], 6.0, true, 59.0)
	_ok("Aufwind trägt zur Windturm-Insel (58 m)", p.is_on_floor() and absf(p.global_position.y - 58.0) < 0.7, "y %.1f" % p.global_position.y)
	var tr: Array = [PTS["Windturm"] + Vector3(2.0, 0, -1.0)]
	for i in 4: tr.append(PTS["Himmelstreppe%d" % i])
	tr.append(PTS["Himmelsgarten"] + Vector3(-2.0, 0, -2.0))
	await _chain("Felstreppe zum Himmelsgarten (68 m)", tr)
	var zg: Node3D = N("Himmel/GartenSeil")
	await _put(zg.global_position + Vector3(-0.5, -3.0, 0.3))
	await _tap(&"jump")
	rode = false
	for i in 100:
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and _state() != &"Zipline" and p.is_on_floor(): break
	_ok("Seilrutsche Himmelsgarten -> Kronen-Plateau", rode and absf(p.global_position.y - 52.0) < 0.8, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	# Runde 5: Mühlen-Ausguck -> Bröckelplatten -> Wetterfels -> Kanone zur Krone
	var wt: Array = [N("Muehle/Ausguck").global_position]
	for i in 3: wt.append(N("Himmel/WetterBroeckel%d" % i).global_position)
	wt.append(PTS["Wetterfels"] + Vector3(1.2, 0, 0.5))
	await _chain("Bröckelplatten vom Mühlen-Ausguck zum Wetterfels (41.6 m)", wt)
	var wk: Node3D = N("Himmel/WetterKanone")
	await _put(wk.global_position + Vector3(1.8, 0.2, 0))
	await _walk(wk.global_position, 1.2)
	var caught: bool = _state() == &"Cannon"
	await _tap(&"jump"); await _wait(2.0)
	for i in 30:
		if p.is_on_floor(): break
		await _wait(0.1)
	_ok("Wetter-Kanone schießt auf das Kronen-Plateau", caught and p.is_on_floor() and absf(p.global_position.y - 52.0) < 0.8, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	# Runde 6: Kran -> Hängebrücke -> Molenturm -> Felstritte -> Möwenfels; Seilrutsche vom Leuchtturm
	await _put(Vector3(66, 2.0, 15.6))
	_aim(Vector3(66, 2, 20))
	_ok("Kran-Leiter (12 m)", await _climb(12.3, 5.0), "y %.1f" % p.global_position.y)
	await _put(Vector3(66.8, 12.3, 18.5))
	var at: Vector3 = await _walk(Vector3(83.0, 12.3, 6.5), 6.0)
	_ok("Hängebrücke zum Molenturm", absf(at.y - 12.3) < 0.6 and Vector2(at.x - 84, at.z - 6).length() < 3.0, "bei %s" % at.snapped(Vector3.ONE * 0.1))
	var mw: Array = [Vector3(84, 12.3, 4.5)]
	for i in 3: mw.append(PTS["Moewentritt%d" % i])
	mw.append(Vector3(86, 20, -12))
	await _chain("Felstritte zum Möwenfels (20 m)", mw)
	var lzl: Node3D = N("Himmel/LeuchtSeilMoewe")
	await _put(lzl.global_position + Vector3(-0.3, -2.8, 0))
	await _tap(&"jump")
	rode = false
	for i in 80:
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and _state() != &"Zipline" and p.is_on_floor(): break
	_ok("Seilrutsche Leuchtturm-Umgang -> Möwenfels", rode and absf(p.global_position.y - 20.0) < 0.8, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	# Runde 7: mittlere Etage
	var hw: Array = [Vector3(22, 3.6, 21)]
	for i in 4: hw.append(PTS["Hochweg%d" % i])
	hw.append(Vector3(8, 9, -5.5))
	await _chain("Hochweg vom Brückenfels zum Felssockel", hw)
	var sqr: Array = [Vector3(-26.8, 1.3, 6.5)]
	for i in 9: sqr.append(PTS["Seequerung%d" % i])
	sqr.append(Vector3(-28.5, 7, -47.5))
	await _chain("Seequerung zur Klippenbank", sqr)
	var lc: int = _ledge_count()
	await _chain("Klettersimse Bank -> Scheiben-Sims -> Absatz", [Vector3(6.5, 7, -46.6), PTS["Sims%d" % (lc - 9)], PTS["Sims%d" % (lc - 8)], Vector3(0.9, 13.5, -50.6), PTS["Sims%d" % (lc - 7)], Vector3(-3.5, 17, -55)])
	# Runde 8: Klippenhöhle 1 -> Loch im Boden -> Schmugglerhalle -> Ranken wieder hoch
	await _put(Vector3(-20.3, 7.0, -58.0))
	var hall: Vector3 = await _walk(Vector3(-20.3, 7.0, -62.5), 2.0)
	await _wait(1.0)
	_ok("Durchs Loch in die Schmugglerhalle", p.global_position.y < 2.5 and p.global_position.z < -59.0, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	var rv: Node3D = N("Unterwelt/SchachtRanken")
	await _put(rv.global_position + Vector3(-1.2, 0.2, 0))
	_aim(rv.global_position + Vector3(2, 0, 0))
	_ok("Schacht-Ranken zurück in Klippenhöhle 1", await _climb(7.0, 6.0), "y %.1f" % p.global_position.y)
	await _put(N("Unterwelt/Roboter4").global_position + Vector3(0, 0, 1.5))
	_ok("Roboter in der Halle erreichbar", p.is_on_floor() and absf(p.global_position.y - N("Unterwelt/Roboter4").global_position.y) < 0.8, "y %.1f" % p.global_position.y)
	# Runde 9: Baumkronen-Dorf – Brücken Baumhaus 1 -> 2 -> 3, Pilz-Simse am dritten Baum
	var t1: Vector3 = N("Wiese/Riesenbaum").global_position + Vector3(0, 20.5, 0)
	var t2: Vector3 = N("Himmel/Riesenbaum2").global_position + Vector3(0, 20.5, 0)
	var t3: Vector3 = N("Himmel/Riesenbaum3").global_position + Vector3(0, 20.5, 0)
	await _put(t1 + (t2 - t1).normalized() * 1.5)
	var b2: Vector3 = await _walk(t2, 6.0)
	_ok("Hängebrücke Baumhaus 1 -> 2", absf(b2.y - t2.y) < 0.6 and Vector2(b2.x - t2.x, b2.z - t2.z).length() < 2.5, "bei %s" % b2.snapped(Vector3.ONE * 0.1))
	var b3: Vector3 = await _walk(t3, 8.0)
	_ok("Hängebrücke Baumhaus 2 -> 3", absf(b3.y - t3.y) < 0.6 and Vector2(b3.x - t3.x, b3.z - t3.z).length() < 2.5, "bei %s" % b3.snapped(Vector3.ONE * 0.1))
	var tb: Vector3 = N("Himmel/Riesenbaum3").global_position
	var sh3: Array = [tb + Vector3(7.0, 0, 2.0)]
	for s3: Vector2 in [Vector2(0, 2.2), Vector2(75, 4.6), Vector2(150, 7.0), Vector2(225, 9.4), Vector2(300, 11.8), Vector2(15, 14.2)]:
		var a3: float = deg_to_rad(s3.x)
		sh3.append(tb + Vector3(4.8 * cos(a3), s3.y, -4.8 * sin(a3)))
	await _chain("Pilz-Simse am dritten Riesenbaum", sh3)
	_report("KLAPPERKLIPPEN 2.0 C (Himmel)")
	get_tree().quit()
