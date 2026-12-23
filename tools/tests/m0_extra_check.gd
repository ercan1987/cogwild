extends "res://tools/tests/play_base.gd"
## Moorprobe nach dem Feinschliff: Nordsteg mit Lücke und Bröckelplanken, Seilrutschen zurück,
## verdiente Abkürzungen, Tunnel-Nische, Bewohner mit Tagesablauf, Kamerafahrt, Kettenmarker,
## Kurbel in beide Richtungen.

const D: float = 3.0


func _ready() -> void:
	_run.call_deferred()


func _ride(seil: String, to: Vector3, seconds: float = 9.0) -> float:
	var z: Zipline = N(seil) as Zipline
	await _put(z.start_global() + Vector3(0, -2.2, 0.6))
	await _tap(&"jump")
	await _wait(0.4)
	var rode: bool = p.state_machine.state_name() == &"Zipline"
	if not rode:
		print("  SEIL ", seil, " Start ", z.start_global().snapped(Vector3.ONE * 0.1), " Rusty ", p.global_position.snapped(Vector3.ONE * 0.1), " ", p.state_machine.state_name())
	for i in int(seconds / 0.1):
		await _wait(0.1)
		if p.state_machine.state_name() != &"Zipline" and p.is_on_floor(): break
	await _wait(0.3)
	return Vector2(p.global_position.x - to.x, p.global_position.z - to.z).length() if rode else 999.0


func _run() -> void:
	lv = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.2)
	print("==== M0 Moorprobe – Feinschliff ====")
	# Kettenmarker und Kurbel-Vorschau
	var marker: Label3D = null
	for c: Node in N("Dorf/Kurbel").get_children():
		if c is Label3D and (c as Label3D).text == "!": marker = c
	_ok("Startmarker \"!\" über der Dorf-Kurbel", marker != null and marker.text == "!", str(marker))
	var crank: ClockCrank = N("Becken/Kurbel") as ClockCrank
	var before: int = WorldClock.phase
	await _put(crank.global_position + Vector3(0, 0, 1.2)); await _wait(0.2)
	_ok("Kurbel-Hinweis zeigt vor und zurück", crank.prompt_text().contains("zurück"), crank.prompt_text().replace("\n", " | "))
	await _tap(&"attack"); await _wait(0.4)
	_ok("Hieb an der Kurbel dreht die Uhr zurück", WorldClock.phase == posmod(before - 1, 4), "%d -> %d" % [before, WorldClock.phase])
	await _wait(1.3); await _unlock(); await _tap(&"interact"); await _wait(0.4)
	_ok("F dreht wieder vor", WorldClock.phase == before)
	# Nordsteg: Lücke, Fischer-Insel, Zickzack, Bröckelplanken, Tunnel
	N("Nordweg/Moewe").queue_free()   # Weg prüfen, nicht den Kampf (die Möwe kann Rusty ins Moor stoßen)
	WorldClock.set_phase(WorldClock.MITTAG)
	await _put(Vector3(0, D, 20)); await _unlock()
	await _walk(Vector3(0, D, -3.3), 6.0)
	var gap: bool = await _hop(Vector3(0, D, -3.3), Vector3(0, D, -8.0))
	_ok("Sprung über die Steglücke", gap)
	var w: Vector3 = await _walk(Vector3(0, D, -10.5), 2.0)
	for pt: Vector3 in [Vector3(8, D, -11), Vector3(15.5, D, -11), Vector3(15.5, D, -35.4)]:
		w = await _walk(pt, 8.0)
	_ok("Zickzack-Steg bis vor die Planken", w.distance_to(Vector3(15.5, D, -35.4)) < 1.5, str(w.snapped(Vector3.ONE * 0.1)))
	var planks: bool = await _hop(Vector3(15.5, D, -35.4), Vector3(15.5, D, -38.3))
	planks = planks and await _hop(Vector3(15.5, D, -38.3), Vector3(15.5, D, -42.5))
	planks = planks and await _hop(Vector3(15.5, D, -42.5), Vector3(15.5, D, -46.5))
	_ok("Über die Bröckelplanken", planks)
	for pt: Vector3 in [Vector3(6, D, -47), Vector3(0, D, -47), Vector3(0, D, -62)]:
		w = await _walk(pt, 8.0)
	_ok("Weiter bis in den Tunnel", w.z < -58.0 and absf(w.y - D) < 0.6, str(w.snapped(Vector3.ONE * 0.1)))
	# Reingefallen? Ausstieg-Ranken am Steg: aus dem Wasser springen, festhalten, hochklettern
	await _put(Vector3(-2.4, -0.5, 18.0), 1.0)
	var swim: StringName = _state()
	_aim(Vector3(0, D, 18)); _stick(1.0)
	await _tap(&"jump")
	for i in 100:
		await _wait(0.05)
		if p.global_position.y > D - 0.2: _stick(0.0)
		if p.is_on_floor() and _state() in [&"Idle", &"Move"] and p.global_position.y > D - 0.3: break
	_stick(0.0); await _wait(0.3)
	_ok("Aus dem Moor über Ausstieg-Ranken zurück auf den Steg", p.is_on_floor() and p.global_position.y > D - 0.3, "%s -> y %.1f %s" % [swim, p.global_position.y, _state()])
	# Tunnel-Nische hinter dem Fels
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(5.0, D + 1.5, -75.5), Vector3(5.0, D - 1.0, -75.5))
	var hit: Dictionary = space.intersect_ray(q)
	_ok("Nische im Tunnel ist ausgehöhlt (Boden auf Steghöhe)", not hit.is_empty() and absf((hit.position as Vector3).y - D) < 0.5, str(hit.get("position", "-")))
	_ok("Fels versperrt die Nische", N("Tunnel/Fels") != null)
	# Seilrutschen zurück (Möwe am Felsbogen aus dem Weg, sie stößt sonst auch hier herab)
	N("Kletterweg/Moewe").queue_free()
	var d1: float = await _ride("Kletterweg/NadelSeil", Vector3(-6, D, 33))
	_ok("Seil von der Felsnadel zurück ins Dorf", d1 < 3.0, "%.1f m daneben" % d1)
	var d2: float = await _ride("Stumpf/BalkonSeil", Vector3(12.5, D, 38))
	_ok("Seil vom Kuckucksbalkon zurück ins Dorf", d2 < 3.0, "%.1f m daneben" % d2)
	# Verdiente Abkürzungen
	_ok("Ranken anfangs unsichtbar", not N("Stumpf/RankenAbkuerzung").visible)
	(N("Stumpf/ErreichtF2") as Triggerable).complete()
	(N("Stumpf/ErreichtF3") as Triggerable).complete()
	await _wait(0.8)
	_ok("Nach Etage 2/3: Ranken und Dauer-Pilze erscheinen", N("Stumpf/RankenAbkuerzung").visible and N("Stumpf/PilzbrueckeDauer").visible)
	# Bewohner mit Tagesablauf
	WorldClock.set_phase(WorldClock.MORGEN); await _wait(1.0)
	_ok("Morgens: Fischer Quak da, Motte weg", N("Nordweg/Morgens").visible and not N("Dorf/Nachtleben").visible)
	WorldClock.set_phase(WorldClock.NACHT); await _wait(1.0)
	_ok("Nachts: Motte und Frösche da, Quak und Falter weg", N("Dorf/Nachtleben").visible and not N("Nordweg/Morgens").visible and not N("Dorf/Tagleben").visible)
	# Kamerafahrt zum Tor
	await _put(Vector3(-20, D, 4)); await _unlock()
	var cam_before: Camera3D = get_viewport().get_camera_3d()
	(N("Becken/Tor") as Node).call(&"trigger")
	await _wait(0.6)
	var cam_show: Camera3D = get_viewport().get_camera_3d()
	_ok("Tor öffnet: Kamera schwenkt hin, Rusty steht", cam_show != cam_before and p.input_locked)
	await _wait(3.2)
	_ok("Danach zurück zur normalen Kamera", get_viewport().get_camera_3d() == cam_before and not p.input_locked)
	_report("M0 Feinschliff")
	get_tree().quit(1 if fails > 0 else 0)
