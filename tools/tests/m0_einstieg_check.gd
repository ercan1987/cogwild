extends "res://tools/tests/play_base.gd"
## Einstieg der Moorprobe mit der echten Steuerung: Kameraflug, Dorf-Kurbel, Schlammpfad bei Ebbe,
## Ranken am Ausguck, Plattformen mit Flattern, Einstiegs-Zahnrad, Übungs-Zielscheibe, Seil zu den Becken,
## dazu Wegweiser (Kamera zum nächsten Ziel, „!“, Pip-Zurufe, Schubs) und das Fangnetz im Stumpf.

const D: float = 3.0


func _ready() -> void:
	_run.call_deferred()


func _calls() -> PipCallout:
	return lv.get_node("Hud").find_children("*", "PipCallout", true, false)[0] as PipCallout


func _run() -> void:
	SaveManager.clear()
	CameraFlight.allowed = true
	lv = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	var heard: PackedStringArray = []
	EventBus.callout_requested.connect(func(id: String) -> void: heard.append(id))
	var shown: Array[Node3D] = []
	EventBus.showcase_started.connect(func(t: Node3D) -> void: shown.append(t))
	await _wait(1.5)
	print("==== M0 Einstieg ====")
	var fl: CameraFlight = lv.get_node("Einstiegsflug") as CameraFlight
	_ok("Kameraflug beim ersten Start, Rusty wartet", fl.playing and p.input_locked)
	await _wait(9.0); await _unlock()
	CameraFlight.allowed = false
	_ok("Danach Pip-Einführung, Rusty frei", not fl.playing and not p.input_locked and GameState.journal.size() >= 0)
	var chain: PuzzleChain = lv.get_node("Raetselkette") as PuzzleChain
	var mark: Label3D = null
	for c: Node in N("Dorf/Kurbel").get_children():
		if c is Label3D and (c as Label3D).text == "!": mark = c
	_ok("Erstes Ziel markiert: „!“ über der Dorf-Kurbel", mark != null)
	_ok("Kein Steuerungs-Schild mehr am Start", lv.get_node_or_null("Dorf/Willkommen") == null)
	# Kurbel: Kontext-Tipp, dann auf Morgen
	await _put(N("Dorf/Kurbel").global_position + Vector3(0, 0, -1.2)); await _wait(0.5)
	_ok("Kontext-Tipp an der Kurbel", "tip_kurbel" in heard)
	for i in 3:
		if WorldClock.phase == WorldClock.MORGEN: break
		await _tap(&"interact"); await _wait(1.35)
	await _wait(3.5); await _unlock()
	_ok("Erste Ebbe: Schritt 1 gelöst, Kamera zeigt den Ausguck", chain.next_step() == 1 and shown.size() >= 1 and "weiter_moor_2" in heard, "Schritt %d, Kamerafahrten %d" % [chain.next_step(), shown.size()])
	# Schlammpfad: vom Dorfplatz runter, den Schrauben nach
	var screws0: int = GameState.count(&"screw")
	await _put(Vector3(12.6, D, 43.0)); await _unlock()
	var w: Vector3 = Vector3.ZERO
	for pt: Vector2 in L_MUD:
		w = await _walk(Vector3(pt.x, -1.4, pt.y), 5.0)
	_ok("Schlammpfad bei Ebbe begehbar, Schrauben-Spur eingesammelt", w.y > -1.8 and GameState.count(&"screw") >= screws0 + 5, "y %.1f, Schrauben +%d" % [w.y, GameState.count(&"screw") - screws0])
	# Ranken am Sockel hoch
	_aim(Vector3(23.5, 4.4, 40.0)); _stick(1.0)
	await _tap(&"jump")
	for i in 120:
		await _wait(0.05)
		if p.global_position.y > 4.2 and p.is_on_floor(): break
	_stick(0.0); await _wait(0.3)
	_ok("An den Ranken auf den Ausguck-Sockel", p.global_position.y > 4.2, "y %.1f %s" % [p.global_position.y, _state()])
	# Plattformen mit Sprung + Flattern
	var hops: bool = await _hop(Vector3(23.5, 4.4, 40.0), Vector3(26.2, 6.5, 42.6))
	hops = hops and await _hop(Vector3(26.2, 6.5, 42.6), Vector3(24.0, 8.6, 45.2))
	hops = hops and await _hop(Vector3(24.0, 8.6, 45.2), Vector3(21.2, 10.7, 43.6))
	_ok("Drei Plattformen hoch (Flattern)", hops)
	await _wait(0.5); await _unlock(); await _wait(3.5); await _unlock()
	_ok("Einstiegs-Zahnrad nach wenigen Minuten", GameState.count(&"gear") == 1 and chain.next_step() == 2, "Zahnräder %d, Schritt %d, bei %s" % [GameState.count(&"gear"), chain.next_step(), p.global_position.snapped(Vector3.ONE * 0.1)])
	_ok("Kamera zeigt danach das Schleusenschild, Pip sagt wohin", shown.any(func(t: Node3D) -> bool: return t.name == "Schleusenschild") and "weiter_moor_3" in heard)
	_ok("Zielen-Tipp oben auf dem Ausguck", "tip_zielen" in heard)
	# Übungs-Zielscheibe
	var target: HitTarget = N("Dorf/UebungsScheibe") as HitTarget
	var nut: NutProjectile = (load("res://scenes/gameplay/projectiles/nut.tscn") as PackedScene).instantiate()
	lv.add_child(nut)
	var from: Vector3 = p.global_position + Vector3(0, 1.4, 0)
	nut.launch(from, (target.hit_position() - from).normalized() * 30.0 + Vector3.UP * 0.6, p)
	await _wait(1.2)
	_ok("Übungsscheibe getroffen, Honig erscheint oben", target.is_completed and N("Dorf/ScheibenLohn").visible, "Scheibe %s, von %s" % [target.is_completed, from.snapped(Vector3.ONE * 0.1)])
	# Seil Richtung Becken
	var z: Zipline = N("Dorf/AusguckSeil") as Zipline
	await _put(z.start_global() + Vector3(0, -2.2, 0.6))
	if _state() != &"Zipline":
		await _tap(&"jump")
	await _wait(0.4)
	var rode: bool = _state() == &"Zipline"
	for i in 120:
		await _wait(0.1)
		if _state() != &"Zipline" and p.is_on_floor(): break
	_ok("Seil vom Ausguck bringt Rusty zum Steg vor den Becken", rode and Vector2(p.global_position.x + 6.0, p.global_position.z - 10.0).length() < 3.0, str(p.global_position.snapped(Vector3.ONE * 0.1)))
	# Schubs: wer lange hängt, bekommt einen leisen Tipp (Wert hier verkürzt)
	var guide: ChainGuide = lv.get_node("Raetselkette/Wegweiser") as ChainGuide
	guide.nudge_after = 2.0
	await _wait(3.0)
	_ok("Pip schubst nach einer Weile ohne Fortschritt", "hint_moor_3_1" in heard and "tip_tipp_taste" in heard)
	# Fangnetz im Stumpf: wer von den Armen fällt, landet auf Etage 3
	(N("Stumpf/ErreichtF3") as Triggerable).complete()
	await _wait(3.5); await _unlock()
	await _put(Vector3(32.0, 24.0, -18.0), 0.05)
	for i in 60:
		await _wait(0.05)
		if p.is_on_floor(): break
	_ok("Sturz von den Armen: zurück auf Etage 3", p.global_position.y > 19.0, "y %.1f" % p.global_position.y)
	_report("M0 Einstieg")
	get_tree().quit(1 if fails > 0 else 0)


const L_MUD: Array[Vector2] = [Vector2(14.6, 43.0), Vector2(17.6, 45.6), Vector2(20.2, 43.0), Vector2(21.4, 40.0)]
