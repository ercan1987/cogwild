extends "res://tools/tests/play_base.gd"
## Meilenstein M0 (nur lokal): die komplette Rätselkette der Moorprobe mit der echten Steuerung –
## Schleusen in richtiger Reihenfolge, Werkstatt, Uhren, Tresor, Hemmung tragen, Zielscheibe über dem Gitter,
## Kuckucksstumpf über Flut, Nachtpilze und Uhrwerk-Arme, dazu Hinweise und das Nachladen des Bergs.

const SX: float = 32.0
const SZ: float = -18.0


func _ready() -> void:
	_run.call_deferred()


func _polar(r: float, deg: float, y: float) -> Vector3:
	return Vector3(SX + r * cos(deg_to_rad(deg)), y, SZ + r * sin(deg_to_rad(deg)))


## Neben ein Objekt stellen und F drücken.
func _use(target: String, offset: Vector3, taps: int = 1) -> void:
	await _put(N(target).global_position + offset)
	for i in taps:
		await _tap(&"interact")
		await _wait(0.25)


func _crank_to(path: String, phase: int, offset: Vector3 = Vector3(0, 0, 1.2)) -> void:
	await _put(N(path).global_position + offset)
	for i in 4:
		if WorldClock.phase == phase:
			break
		await _tap(&"interact")
		await _wait(1.35)


func _basin(n: String) -> WaterBasin:
	return N("Becken/Becken" + n) as WaterBasin


func _pump(n: String) -> void:
	await _use("Becken/Pumpe" + n, Vector3(1.1, 0, 0) if n != "C" else Vector3(0, 0, 1.1))
	await _wait(2.8)


## Sprung ohne Teleport (für fahrende Arme): zielen, springen, bei Bedarf flattern.
func _jump_to(to: Vector3, flutter: bool = true) -> bool:
	_aim(to); _stick(1.0)
	_act(&"jump", true)
	var fl: bool = false
	for i in 60:
		await _wait(0.05)
		if i == 6: _act(&"jump", false)
		var flat: float = _aim(to)
		_stick(clampf(flat / 2.0, 0.0, 1.0) if flat > 0.3 else 0.0)
		if flutter and not fl and i > 6 and p.velocity.y < 0.0 and p.global_position.y < to.y + 0.8:
			fl = true; _act(&"jump", true)
		if p.is_on_floor() and i > 2: break
	_stick(0.0); _act(&"jump", false)
	await _wait(0.15)
	return absf(p.global_position.y - to.y) < 0.8


## Springt auf den (mitdrehenden) Arm i und zielt dabei laufend auf seine Mitte.
func _jump_track(i: int, top: float) -> bool:
	var to: Vector3 = _polar(2.6, _arm_deg(i), top)
	_aim(to); _stick(1.0)
	_act(&"jump", true)
	for k in 50:
		await _wait(0.05)
		to = _polar(2.6, _arm_deg(i), top)
		var flat: float = _aim(to)
		_stick(clampf(flat / 1.5, 0.0, 1.0) if flat > 0.25 else 0.0)
		if k > 8 and p.is_on_floor(): break
	_stick(0.0); _act(&"jump", false)
	await _wait(0.2)
	return absf(p.global_position.y - top) < 0.6


## Gerade hochspringen (ohne Lenken), landen lassen.
func _jump_up(top: float) -> bool:
	_act(&"jump", true)
	for k in 40:
		await _wait(0.05)
		if k == 6: _act(&"jump", false)
		if p.is_on_floor() and k > 2: break
	_act(&"jump", false)
	await _wait(0.15)
	return absf(p.global_position.y - top) < 0.6


func _arm_deg(i: int) -> float:
	return fposmod(-rad_to_deg(N("Stumpf/Arm%d" % i).rotation.y), 360.0)


func _wait_angle(get_deg: Callable, want: float, timeout: float) -> bool:
	for i in int(timeout / 0.05):
		if absf(angle_difference(deg_to_rad(get_deg.call()), deg_to_rad(want))) < deg_to_rad(12.0):
			return true
		await _wait(0.05)
	return false


## Wartet, bis Arm i kurz vor Rustys Winkel ist (er kommt heran), und springt dann auf ihn.
func _board(i: int, top: float) -> bool:
	var speeds: PackedFloat32Array = (lv.get_node("Stumpf/Uhrwerk") as Mechanism).speeds
	# Vom Sims: Rusty springt auf den Arm zu. Von einem Arm: gerade hoch – Rusty behält dabei den Schwung
	# seines Arms, also zählt die Geschwindigkeit relativ zueinander; oben ist er nach ~0.3 s.
	var speed: float = speeds[i - 1] - (speeds[i - 2] if i > 1 else 0.0)
	var lead: float = absf(speed) * (0.3 if i > 1 else 0.55)
	var prev: float = 999.0
	for k in 600:
		var me: float = rad_to_deg(atan2(p.global_position.z - SZ, p.global_position.x - SX))
		var behind: float = rad_to_deg(angle_difference(deg_to_rad(_arm_deg(i)), deg_to_rad(me))) * signf(-speed)  # positive Drehung = kleiner werdender Winkel
		if p.is_on_floor() and behind <= lead and prev > lead and prev < lead + 10.0:   # der Arm kommt gerade heran
			if i == 1:
				return await _jump_to(_polar(3.1, me, top), false)
			return await _jump_up(top)
		prev = behind
		await _wait(0.03)
	return false

func _run() -> void:
	lv = (load("res://scenes/levels/moorprobe.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.2)
	var chain: PuzzleChain = lv.get_node("Raetselkette") as PuzzleChain
	# Hilfe: H gibt den ersten Tipp, nochmal H den deutlicheren
	await _tap(&"hint"); await _unlock(); await _tap(&"hint"); await _unlock()
	_ok("Tipp-Taste: Stufe 1 und 2 zum ersten Schritt", GameState.journal.has("hint_moor_1_1") and GameState.journal.has("hint_moor_1_2"), str(GameState.journal))
	# Einstieg (ausführlich in m0_einstieg_check): Dorf-Kurbel auf Morgen, oben auf dem Ausguck das erste Zahnrad
	await _crank_to("Dorf/Kurbel", WorldClock.MORGEN, Vector3(0, 0, -1.2))
	await _put(Vector3(21.2, 10.9, 43.6), 1.0); await _unlock(); await _wait(1.5); await _unlock(); await _wait(3.0); await _unlock()
	_ok("Einstieg: erste Ebbe und Ausguck-Zahnrad", chain.next_step() == 2 and GameState.count(&"gear") == 1, "Schritt %d" % chain.next_step())
	WorldClock.set_phase(WorldClock.MITTAG); await _wait(3.0)
	# 1-3: Schleusen – erst falsch (Mittag / volles Ziel), dann richtige Reihenfolge bei Ebbe
	await _pump("C")
	_ok("Pumpe C geht mittags nicht (Moor zu hoch)", _basin("C").full)
	await _crank_to("Becken/Kurbel", WorldClock.MORGEN)
	await _wait(3.2)
	var moor: Node3D = N("Moor/WasserSued")
	_ok("Kurbel: Morgen = Ebbe senkt das Moor", WorldClock.phase == WorldClock.MORGEN and absf(moor.global_position.y + 2.5) < 0.1, "Wasser %.2f" % moor.global_position.y)
	await _pump("B")
	_ok("Pumpe B in volles Becken C geht nicht", _basin("B").full)
	for n: String in ["C", "B", "C", "A", "B", "C"]:
		await _pump(n)
	_ok("Reihenfolge C,B,C,A,B,C: alle drei Becken leer", not _basin("A").full and not _basin("B").full and not _basin("C").full)
	var gate: Node3D = N("Becken/Tor")
	var gate_y: float = gate.position.y
	await _use("Becken/Schleuse", Vector3(0, 0, 1.1))
	await _wait(0.5)
	_ok("Schleuse morgens: kein Druck, bleibt zu", absf(gate.position.y - gate_y) < 0.05)
	await _crank_to("Becken/Kurbel", WorldClock.ABEND)
	await _use("Becken/Schleuse", Vector3(0, 0, 1.1))
	await _wait(2.3)
	_ok("Schleuse bei Flut: Tor offen, Zahnrad erscheint", gate.position.y > gate_y + 3.0 and N("Becken/ZahnradSchleuse").visible)
	# 4-5: durch Becken C in die Werkstatt laufen (sammelt das Zahnrad), Notiz lesen
	await _put(Vector3(-37.0, -6.3, -5.0))
	await _walk(Vector3(-49.5, -6.5, -5.0), 7.0); await _unlock(); await _walk(Vector3(-49.5, -6.5, -5.0), 4.0)
	_ok("Durchs offene Tor in die Werkstatt gelaufen", p.global_position.x < -46.5, "x %.1f, Zahnräder %d" % [p.global_position.x, GameState.count(&"gear")])
	await _use("Werkstatt/Notiz", Vector3(0, 0, 1.2)); await _unlock()
	_ok("Notiz gelesen", (N("Werkstatt/Notiz") as Triggerable).is_completed)
	# Abkürzung: Riegel innen öffnet die Tür zum Dorf
	var exit_door: Node3D = N("Werkstatt/Ausgang")
	var ey: float = exit_door.position.y
	await _use("Werkstatt/Riegel", Vector3(0, 0, 1.1)); await _wait(2.2)
	_ok("Riegel von innen öffnet die Abkürzung", exit_door.position.y > ey + 3.0)
	# 6: Schlamm am Dorf wegstampfen (geht nicht bei Flut – erst auf Mittag)
	await _crank_to("Dorf/Kurbel", WorldClock.MITTAG, Vector3(0, 0, -1.2))
	await _wait(3.2)
	var lid: Node3D = N("Dorf/Schlammdeckel")
	await _put(lid.global_position + Vector3(0, 3.0, 0), 0.05)
	await _tap(&"crouch"); await _wait(1.2)
	_ok("Bohrer-Stampfer legt die rote Uhr frei", not is_instance_valid(lid) or (lid as Triggerable).is_completed)
	_ok("Blaue Zeiger nur nachts sichtbar", not (N("Dorf/NachtZeiger") as TimeVisibility).is_shown())
	# 7: Tresor mit Rot 4, Grün 9, Blau 2
	var tr: String = "Werkstatt/Tresor/Door/Dial"
	await _use(tr + "R", Vector3(1.1, -1.35, 0), 4)
	await _use(tr + "G", Vector3(1.1, -1.35, 0), 9)
	await _use(tr + "B", Vector3(1.1, -1.35, 0), 2)
	await _wait(1.0)
	var lock: DialLock = N("Werkstatt/Tresor") as DialLock
	_ok("Tresor öffnet mit 4-9-2", lock.is_completed, "Räder %d %d %d" % [(N(tr + "R") as CodeDial).value, (N(tr + "G") as CodeDial).value, (N(tr + "B") as CodeDial).value])
	await _put(N("Werkstatt/ZahnradTresor").global_position + Vector3(0, -0.6, 0)); await _wait(0.5); await _unlock()
	# 8: Hemmung tragen, ablegen, wieder aufheben
	var hem: Carryable = N("Werkstatt/Hemmung") as Carryable
	await _use("Werkstatt/Hemmung", Vector3(1.0, 0, 0))
	_ok("Hemmung aufgehoben", hem.carrier == p)
	await _put(Vector3(SX, 2.6, SZ + 11.5))
	await _tap(&"interact"); await _wait(0.3)
	_ok("Hemmung vor dem Stumpf abgelegt", hem.carrier == null and hem.global_position.distance_to(p.global_position) < 3.0)
	# Gitter ist zu: Rusty kommt nicht an die Halterung
	await _put(Vector3(35.0, 2.6, SZ))
	await _walk(Vector3(39.0, 2.5, SZ), 2.0)
	_ok("Gitter versperrt die Kammer", p.global_position.x < 37.1, "x %.2f" % p.global_position.x)
	# Zielscheibe über dem Gitter mit dem Muttern-Spucker treffen: Zugschnur zieht den Riegel
	var screws0: int = GameState.count(&"screw")
	var target: HitTarget = N("Stumpf/Zielscheibe") as HitTarget
	await _put(Vector3(34.0, 2.6, SZ))
	var nut: NutProjectile = (load("res://scenes/gameplay/projectiles/nut.tscn") as PackedScene).instantiate()
	lv.add_child(nut)
	var from: Vector3 = p.global_position + Vector3(0, 1.4, 0)
	nut.launch(from, (target.hit_position() - from).normalized() * 30.0 + Vector3.UP * 0.6, p)
	await _wait(2.0)
	_ok("Mutter trifft die Scheibe über dem Gitter, Riegel geht auf", target.is_completed and (N("Stumpf/Riegel") as Triggerable).is_completed)
	await _walk(Vector3(38.6, 2.5, SZ - 1.0), 2.0); await _walk(Vector3(38.6, 2.5, SZ + 1.0), 2.0)
	_ok("Gitter offen, Kammer-Schrauben geholt", GameState.count(&"screw") >= screws0 + 3, "Schrauben +%d" % (GameState.count(&"screw") - screws0))
	# 9: Hemmung einsetzen
	await _put(hem.global_position + Vector3(1.0, 0, 0)); await _tap(&"interact"); await _wait(0.2)
	await _put(Vector3(35.5, 2.6, SZ))
	await _walk(Vector3(38.0, 2.5, SZ), 2.0)
	await _tap(&"interact"); await _wait(1.6)
	var mech: Mechanism = lv.get_node("Stumpf/Uhrwerk") as Mechanism
	_ok("Hemmung eingesetzt, Uhrwerk läuft", (N("Stumpf/Halterung") as Triggerable).is_completed and mech.running)
	# 10: Flut im Stumpf, nach oben schwimmen
	await _crank_to("Stumpf/KurbelUnten", WorldClock.ABEND, (Vector3(SX, 0, SZ) - N("Stumpf/KurbelUnten").global_position).normalized() * Vector3(1.2, 0, 1.2))
	await _wait(3.4)
	await _put(Vector3(SX, 11.6, SZ + 1.5), 0.4)
	var f2: Vector3 = _polar(4.6, 90.0, 12.5)
	_aim(f2); _stick(1.0)
	for i in 30:
		await _wait(0.1)
		_aim(f2)
		if i % 5 == 0: await _tap(&"jump")
		if p.is_on_floor() and p.global_position.y > 12.0: break
	_stick(0.0); await _wait(0.3)
	_ok("Flut trägt hoch: Etage 2 erreicht (12.5 m)", (N("Stumpf/ErreichtF2") as Triggerable).is_completed, "y %.1f" % p.global_position.y)
	# 11: Nacht -> Leuchtpilze bis Etage 3
	await _crank_to("Stumpf/KurbelMitte", WorldClock.NACHT, Vector3(0, 0, -1.2))
	await _wait(0.6)
	var pts: Array = [_polar(4.6, 30.0, 12.5)]
	for f: Array in [[5.0, 14.0], [-12.0, 15.5], [-29.0, 17.0], [-46.0, 18.5]]:
		pts.append(_polar(4.5, f[0], f[1]))
	pts.append(_polar(5.4, 295.0, 20.0))
	await _chain("Nachts über die Leuchtpilze auf Etage 3 (20 m)", pts)
	await _wait(0.3)
	_ok("Etage 3 erreicht", (N("Stumpf/ErreichtF3") as Triggerable).is_completed)
	# 12: drehende Wendeltreppe bis Etage 4 – vom Sims auf den heranfahrenden Arm, dann Arm für Arm hoch
	await _put(_polar(4.8, 270.0, 20.0))
	var rode: bool = await _board(1, 22.0)
	rode = rode and await _jump_track(2, 23.85)
	rode = rode and await _jump_track(3, 25.7)
	rode = rode and await _wait_angle(func() -> float: return rad_to_deg(atan2(p.global_position.z - SZ, p.global_position.x - SX)), 100.0, 22.0)
	rode = rode and await _jump_to(_polar(4.8, 90.0, 27.5))
	_ok("Auf den drehenden Armen bis Etage 4 (27.5 m)", rode and p.global_position.y > 27.0, "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	var gears: int = GameState.count(&"gear")
	await _crank_to("Stumpf/KurbelOben", (WorldClock.phase + 1) % 4, (Vector3(SX, 0, SZ) - N("Stumpf/KurbelOben").global_position).normalized() * Vector3(1.2, 0, 1.2))
	await _wait(0.8)
	await _put(_polar(5.4, 90.0, 27.5))
	await _walk(_polar(8.6, 90.0, 27.5), 3.0); await _wait(0.5); await _unlock()
	_ok("Kuckuckstür auf, Balkon-Zahnrad geholt", GameState.count(&"gear") == gears + 1 and (N("Stumpf/ErreichtBalkon") as Triggerable).is_completed)
	_ok("Alle 4 Zahnräder, Kette gelöst", GameState.count(&"gear") == 4 and chain.is_solved(), "Zahnräder %d, offener Schritt %d" % [GameState.count(&"gear"), chain.next_step()])
	# Nachladen: Berg-Zelle lädt im Tunnel, Fernsicht verschwindet, Eingesammeltes bleibt weg
	var st: RegionStreamer = lv.get_node("BergZelle") as RegionStreamer
	_ok("Berg anfangs nicht geladen, Fernsicht sichtbar", not st.is_loaded() and N("Fernsicht").visible)
	await _put(Vector3(0, 3.3, -75.0), 1.5)
	_ok("Im Tunnel: Berg nachgeladen, Fernsicht aus", st.is_loaded() and not N("Fernsicht").visible)
	var s1: Node3D = null
	for c: Node in st.cell.get_children():
		if c.name.begins_with("Schraube"):
			s1 = c as Node3D
			break
	var s1_name: String = s1.name
	var before: int = GameState.count(&"screw")
	await _put(s1.global_position + Vector3(0, -0.6, 0), 0.6)
	_ok("Schraube auf der Spirale im Berg geholt", GameState.count(&"screw") == before + 1)
	await _put(Vector3(0, 3.3, 30.0), 1.0)
	_ok("Zurück im Dorf: Berg wieder entladen", not st.is_loaded() and N("Fernsicht").visible)
	await _put(Vector3(0, 3.3, -75.0), 1.5)
	_ok("Wieder geladen: geholte Schraube bleibt weg", st.is_loaded() and st.cell.get_node_or_null(s1_name) == null)
	await _put(Vector3(0, 3.3, -145.0 + 26.0), 0.8)
	_ok("Höhle betreten (Tunnelende)", p.is_on_floor(), "bei %s" % p.global_position.snapped(Vector3.ONE * 0.1))
	_report("M0 Moorprobe – Rätselkette")
	get_tree().quit(1 if fails > 0 else 0)

