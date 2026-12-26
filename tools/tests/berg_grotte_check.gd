extends "res://tools/tests/play_base.gd"
## Zone 1, Teil B des Bergs (Gezeitengrotte und Rostzanges Riff): Zahlen, Verdrahtung und jede Station mit der echten Steuerung.
## Orte kommen aus tools/tests/berg_grotte_orte.json (schreibt tools/levelgen/berg/gen_berg.py).
## godot --headless --fixed-fps 60 --path . res://tools/tests/berg_grotte_check.tscn [-- station ...]   (eingang, kurbel, flut, tauchen, ebbe, riff)

const SCENE: String = "res://scenes/levels/berg.tscn"
var O: Dictionary = {}

func _ready() -> void:
	_run.call_deferred()

func V(a: Variant) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

func Z(name: String) -> Node3D:      # Grotte: alles im Berg; Riff: Rostzanges Riff und der Strand davor
	return (lv.get_node_or_null("Grotte/" + name) if lv.has_node("Grotte/" + name) else lv.get_node_or_null("Riff/" + name)) as Node3D

func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()

func _free() -> void:
	for i in 90:
		if not p.input_locked: return
		await _tap(&"jump"); await _wait(0.15)

func _face(to: Vector3) -> void:
	p.facing = atan2(-(to.x - p.global_position.x), -(to.z - p.global_position.z)); rig.yaw = p.facing; rig.yaw_goal = p.facing

## Stellt die Figur vor ein Ding und schlägt mit der Ramm-Faust zu.
func _ram(node: Node3D, from: Vector3) -> void:
	await _put(node.global_position + from, 0.25)
	_face(node.global_position)
	_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.5); _act(&"crouch", false)

## Geht oder schwimmt zum Ziel; im Wasser hüpft die Figur in Zielnähe heraus. true = steht am Ziel auf festem Boden.
func _reach(to: Vector3, seconds: float, near: float = 2.6) -> bool:
	_stick(1.0)
	for i in int(seconds / 0.05):
		await _wait(0.05)
		var flat: float = _aim(to)
		if _state() == &"Swim" and flat < near + 3.5 and i % 10 == 9: await _tap(&"jump")
		if p.is_on_floor() and flat < near and absf(p.global_position.y - to.y) < 0.8: break
	_stick(0.0)
	await _wait(0.3)
	return p.is_on_floor() and _flat(p.global_position, to) < near + 0.6 and absf(p.global_position.y - to.y) < 0.8

func _tide() -> void:
	(Z("Gezeiten") as TideController).trigger()
	await _wait(5.6)

func _run() -> void:
	O = JSON.parse_string(FileAccess.get_file_as_string("res://tools/tests/berg_grotte_orte.json"))
	lv = (load(SCENE) as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await _wait(1.2)
	GameState.unlock(&"ram_fist", false)      # die Kurbel und die Truhe brauchen Brunos Ramm-Faust (Station "bruno" im Hafen-Test)
	_ok("Zahlen der Welt", GameState.total(&"gear") == 13, "Zahnräder %d, Schrauben %d, Schlüssel %d, Ölkannen %d, Roboter %d" % [GameState.total(&"gear"),
		GameState.total(&"screw"), GameState.total(&"clock_key"), GameState.total(&"oil_can"), GameState.total(&"robot")])
	var missing: Array[String] = []
	var broken: Array[String] = []
	for n: Node in lv.get_node("Grotte").find_children("*", "", true, false) + lv.get_node("Riff").find_children("*", "", true, false):
		for prop: String in ["dialogue_ids", "repeat_ids", "quip_ids", "intro_ids", "outro_ids"]:
			var ids: Variant = n.get(prop)
			if ids is PackedStringArray:
				for id: String in ids:
					if not DialogueDB.has_line(id): missing.append(id)
		for prop: String in ["reward", "reward_target", "water"]:
			var path: Variant = n.get(prop)
			if path is NodePath and not (path as NodePath).is_empty() and n.get_node_or_null(path) == null: broken.append("%s.%s" % [n.name, prop])
	_ok("Alle Texte vorhanden", missing.is_empty(), str(missing))
	_ok("Rätsel-Verdrahtung", broken.is_empty(), str(broken))
	var only: PackedStringArray = OS.get_cmdline_user_args()      # z. B. "-- riff": nur diese Station (zum Nachstellen)
	for station: String in (only if not only.is_empty() else PackedStringArray(["eingang", "kurbel", "flut", "tauchen", "ebbe", "riff"])):
		await call("_" + station)
	_report("Berg, Zone 1 Teil B: Gezeitengrotte und Rostzanges Riff")
	get_tree().quit(1 if fails > 0 else 0)

func _eingang() -> void:
	var e: Dictionary = O["eingang"]
	await _put(V(e["mund"]) + Vector3(0, 0.3, 0), 0.6)
	for g: Variant in e["gang"]: await _walk(V(g), 8.0)
	var sims: Vector3 = V(e["sims"])
	var ok: bool = await _reach(sims, 8.0)
	_ok("Vom Strand durch den Wasserfall hinauf zum Eingangssims", ok, "bei %s, Sims %s" % [p.global_position.snapped(Vector3.ONE * 0.1), sims.snapped(Vector3.ONE * 0.1)])

func _kurbel() -> void:
	var crank: Crank = Z("GezeitenKurbel") as Crank
	var water: Node3D = Z("GrottenWasser")
	var lang: float = crank.unwind_time
	crank.unwind_time = 9.0                                   # für den Test kürzer: Flut kommt, Flut geht
	var seen: Array[float] = []
	var ticks: Array[int] = [0]
	var on_timer: Callable = func(left: float, shown: bool) -> void: seen.append(left if shown else -1.0)
	var on_sfx: Callable = func(id: String) -> void:
		if id == "tick": ticks[0] += 1
	EventBus.minigame_timer.connect(on_timer)
	EventBus.sfx_requested.connect(on_sfx)
	_ok("Ebbe zu Beginn", absf(water.global_position.y - float(O["grotte"]["ebbe"])) < 0.05, "Wasser auf %.1f" % water.global_position.y)
	for i in 3: await _ram(crank, -crank.global_basis.z * 1.6 + Vector3(0, 0.2, 0))
	await _wait(5.8)
	_ok("Kurbel lässt die Flut steigen", crank.is_completed and absf(water.global_position.y - float(O["grotte"]["flut"])) < 0.1, "Wasser auf %.1f" % water.global_position.y)
	await _wait(9.0 + 5.8)
	_ok("Läuft die Kurbel ab, kommt die Ebbe zurück", absf(water.global_position.y - float(O["grotte"]["ebbe"])) < 0.1, "Wasser auf %.1f" % water.global_position.y)
	EventBus.minigame_timer.disconnect(on_timer)
	EventBus.sfx_requested.disconnect(on_sfx)
	_ok("Die Restzeit der Flut steht am Bildschirm und tickt zum Schluss", seen.size() >= 9 and seen[0] > 8.5 and seen[-1] < 0.0 and ticks[0] >= 8,
		"%d Meldungen, erste %.1f, letzte %.1f, %d Ticks" % [seen.size(), seen[0] if seen.size() > 0 else 0.0, seen[-1] if seen.size() > 0 else 0.0, ticks[0]])
	_ok("Der Griff der Kurbel ist zurückgelaufen", absf((crank.get_node("Model/handle") as Node3D).rotation.y) < 0.02 and not crank.is_completed, "")
	crank.unwind_time = lang

func _flut() -> void:
	await _tide()
	await _put(V(O["grotte"]["brett"]) + Vector3(0, 0.3, 0), 0.4)
	var names: Array[String] = ["Nordsims (Uhrwerk-Schlüssel)", "Ostsims (Aufzieh-Roboter)", "Südwestsims (Ölkanne)"]
	var loot: Array[String] = ["GrottenSchluessel", "", "GrottenOel"]
	for k: int in 3:
		var sims: Vector3 = V(O["grotte"]["simse"][k])
		var swam: bool = false
		var kind: StringName = Z(loot[k]).get(&"kind") if loot[k] != "" and is_instance_valid(Z(loot[k])) else &""
		var had: int = GameState.count(kind) if kind != &"" else 0      # vor dem Schwimmen gezählt: Manches liegt gleich an der Simskante
		_stick(1.0)
		for i in 500:
			await _wait(0.05)
			var flat: float = _aim(sims)
			swam = swam or _state() == &"Swim"
			if _state() == &"Swim" and flat < 7.0 and i % 10 == 9: await _tap(&"jump")
			if p.is_on_floor() and flat < 2.8 and absf(p.global_position.y - sims.y) < 0.8: break
		_stick(0.0); await _wait(0.3)
		_ok("Bei Flut schwimmend zum %s" % names[k], swam and p.is_on_floor() and _flat(p.global_position, sims) < 3.4 and absf(p.global_position.y - sims.y) < 0.8,
			"bei %s, Zustand %s" % [p.global_position.snapped(Vector3.ONE * 0.1), _state()])
		if kind != &"":
			if is_instance_valid(Z(loot[k])) and GameState.count(kind) == had: await _walk(Z(loot[k]).global_position, 3.0)
			await _free()
			_ok("%s eingesammelt" % loot[k], GameState.count(kind) == had + 1, "%s: %d" % [kind, GameState.count(kind)])

func _tauchen() -> void:
	if absf(Z("GrottenWasser").global_position.y - float(O["grotte"]["flut"])) > 0.2: await _tide()
	var gang: Array = O["lager"]["gang"]
	var a: Vector3 = V(gang[0])
	var b: Vector3 = V(gang[1])
	var lager: Vector3 = V(O["lager"]["mitte"])
	await _put(Vector3(a.x + 3.0, float(O["grotte"]["flut"]) - 0.6, a.z), 0.6)
	var dived: bool = false
	_stick(1.0)
	for target: Vector3 in [a, b, lager]:                    # abtauchen und auf Ganghöhe hindurch
		for i in 240:
			await _wait(0.05)
			var flat: float = _aim(target)
			if _state() == &"Swim": await _tap(&"crouch")
			dived = dived or _state() == &"Dive"
			_act(&"crouch", p.global_position.y > a.y + 2.4)
			_act(&"jump", p.global_position.y < a.y + 0.9)
			if flat < 1.6: break
	_act(&"crouch", false)
	_act(&"jump", true)                                       # im Lager auftauchen
	for i in 80:
		await _wait(0.05)
		if _state() == &"Swim": break
	_act(&"jump", false); _stick(0.0)
	_ok("Bei Flut durch den überfluteten Gang ins Lager getaucht", dived and _state() == &"Swim" and _flat(p.global_position, lager) < 7.0,
		"bei %s, Zustand %s, Luft %.0f %%" % [p.global_position.snapped(Vector3.ONE * 0.1), _state(), p.swim.air / p.movement.air_time * 100.0])
	var sims: Vector3 = V(O["lager"]["sims"])
	var up: bool = await _reach(sims, 14.0, 3.2)
	_ok("Aus dem Wasser auf den Lagersims", up, "bei %s, Zustand %s" % [p.global_position.snapped(Vector3.ONE * 0.1), _state()])
	var chest: Node3D = Z("GrottenTruhe")
	var gears: int = GameState.count(&"gear")
	await _ram(chest, -chest.global_basis.z * 1.5 + Vector3(0, 0.2, 0))
	await _wait(0.8); await _free()
	var gear: Node3D = Z("GrottenZahnrad")                   # liegt es schon in Reichweite, ist es sofort eingesammelt
	_ok("Ramm-Faust öffnet die Schmugglertruhe", (chest as Triggerable).is_completed and (not is_instance_valid(gear) or gear.visible), "Zustand %s" % _state())
	if is_instance_valid(gear): await _put(gear.global_position - Vector3(0, 0.8, 0), 0.4)
	await _free()
	_ok("Grotten-Zahnrad eingesammelt", GameState.count(&"gear") == gears + 1, "Zahnräder %d" % GameState.count(&"gear"))

func _ebbe() -> void:
	if absf(Z("GrottenWasser").global_position.y - float(O["grotte"]["ebbe"])) > 0.2: await _tide()
	var g: Dictionary = O["grotte"]
	var brett: Vector3 = V(g["brett"])
	var mitte: Vector3 = V(g["mitte"])
	await _put(brett + Vector3(0, 0.3, 0), 0.4)
	_ok("Sprungbrett trägt", p.is_on_floor() and absf(p.global_position.y - brett.y) < 0.4, "y %.2f" % p.global_position.y)
	await _walk(mitte, 6.0)
	await _wait(0.8)
	_ok("Bei Ebbe steht man unten auf dem Felsboden", p.is_on_floor() and absf(p.global_position.y - mitte.y) < 0.5 and _state() in [&"Idle", &"Move"], "y %.2f, Zustand %s" % [p.global_position.y, _state()])
	await _put(V(g["stampf"]) + Vector3(0, 4.8, 0))
	await _tap(&"crouch"); await _wait(1.8)
	_ok("Stampfstelle gibt den Honig frei", Z("GrottenHonig") == null or not is_instance_valid(Z("GrottenHonig")) or Z("GrottenHonig").visible)
	var gang: Array = O["lager"]["gang"]
	await _put(V(gang[0]) + Vector3(2.5, 0.3, 0), 0.4)
	await _walk(V(gang[0]), 4.0)
	await _walk(V(gang[1]), 10.0)
	var lager: Vector3 = V(O["lager"]["mitte"])
	var at: Vector3 = await _walk(lager, 6.0)
	_ok("Bei Ebbe zu Fuß durch den niedrigen Gang ins Lager", _flat(at, lager) < 3.0 and p.is_on_floor() and absf(at.y - lager.y) < 0.6, "bei %s" % at.snapped(Vector3.ONE * 0.1))
	var had: int = GameState.count(&"oil_can")
	if is_instance_valid(Z("LagerOel")): await _walk(Z("LagerOel").global_position, 4.0)
	await _free()
	_ok("Ölkanne im Lager eingesammelt", GameState.count(&"oil_can") == had + 1, "Ölkannen %d" % GameState.count(&"oil_can"))
	var clam: Node3D = Z("GrottenMuschel")
	var away: Vector3 = (clam.global_position - brett) * Vector3(1, 0, 1)
	await _put(clam.global_position + away.normalized() * 2.0)
	_aim(clam.global_position); _stick(0.6)
	await _wait(0.05)
	_act(&"jump", true)
	var top: float = 0.0
	for i in 120:
		await _wait(0.05)
		top = maxf(top, p.global_position.y)
		var flat: float = _aim(brett if p.global_position.y > clam.global_position.y + 3.0 else clam.global_position)
		_stick(1.0 if p.global_position.y > clam.global_position.y + 3.0 and flat > 0.5 else (0.6 if p.global_position.y < clam.global_position.y + 1.0 else 0.0))
		if i > 10 and p.is_on_floor() and p.global_position.y > brett.y - 0.5: break
	_stick(0.0); _act(&"jump", false)
	print("  Muschel: höchster Punkt %.1f, Brett %.1f" % [top, brett.y])
	await _wait(0.4)
	_ok("Über der Muschel ist Platz: Der Sprung reicht gut über das Brett", top > brett.y + 2.4, "höchster Punkt %.1f, Brett %.1f" % [top, brett.y])
	_ok("Sprungmuschel trägt zurück auf das Sprungbrett", p.is_on_floor() and p.global_position.y > brett.y - 0.5, "bei %s, Zustand %s" % [p.global_position.snapped(Vector3.ONE * 0.1), _state()])
	var out: Vector3 = V(O["eingang"]["gang"][0])
	await _walk(V(O["eingang"]["sims"]), 5.0)
	for k: int in range(3, -1, -1): await _walk(V(O["eingang"]["gang"][k]), 8.0)
	at = await _walk(V(O["eingang"]["mund"]), 10.0)
	_ok("Und wieder hinaus an den Strand", _flat(at, V(O["eingang"]["mund"])) < 2.5 and p.is_on_floor(), "bei %s (Gang unten %s)" % [at.snapped(Vector3.ONE * 0.1), out.snapped(Vector3.ONE * 0.1)])

func _riff() -> void:
	var r: Dictionary = O["riff"]
	var boss: BossRostzange = Z("Rostzange") as BossRostzange
	boss.process_mode = Node.PROCESS_MODE_INHERIT
	await _put(V(r["strand"]) + Vector3(0, 0.8, 0), 0.6)
	var at: Vector3 = await _walk(V(r["rand"]), 16.0)
	_ok("Zu Fuß über den Steg auf das Riff", _flat(at, V(r["rand"])) < 2.5 and p.is_on_floor() and absf(at.y - V(r["rand"]).y) < 0.8, "bei %s, Ziel %s" % [at.snapped(Vector3.ONE * 0.1), V(r["rand"]).snapped(Vector3.ONE * 0.1)])
	var was_waiting: bool = boss.state == BossRostzange.S.WAIT
	await _put(boss.center + Vector3(-6, 0.3, 0), 0.6)
	_ok("Rostzange stellt sich beim Betreten des Riffs", was_waiting and boss.state == BossRostzange.S.TALK, "Zustand %d" % boss.state)
	await _free()
	var pounds: int = 0
	for loop in 900:
		GameState.heal_full()
		if boss.state == BossRostzange.S.DONE: break
		if boss.vulnerable:
			p.global_position = boss.center + Vector3(0, 30, 0); p.velocity = Vector3.ZERO      # erst raus aus der Trefferzone
			await _wait(0.05)
			p.global_position = boss.hit_position() + Vector3(0, 3.0, 0); p.velocity = Vector3.ZERO
			p.state_machine.transition_to(&"Air")              # versetzt = in der Luft (sonst zählt Ducken noch als Boden-Ducken)
			await _wait(0.03)
			await _tap(&"crouch"); await _wait(0.5)
			if p.is_on_floor() and p.global_position.y > boss.global_position.y + 2.0:
				await _tap(&"jump"); await _wait(0.25); await _tap(&"crouch"); await _wait(0.5)
			pounds += 1
		else:
			p.global_position = boss.center + Vector3(-9, 0.3, 0); p.velocity = Vector3.ZERO
			await _wait(0.1)
	_ok("Rostzange besiegt (drei Phasen)", boss.state == BossRostzange.S.DONE, "%d Stampfer, Phase %d" % [pounds, boss.phase])
	await _free(); await _wait(0.6); await _free()
	var gears: int = GameState.count(&"gear")
	var gear: Node3D = Z("BossZahnrad")
	_ok("Sein Zahnrad erscheint auf dem Riff", gear != null and gear.visible)
	if is_instance_valid(gear): await _put(gear.global_position - Vector3(0, 0.8, 0), 0.4)
	await _free()
	_ok("Boss-Zahnrad eingesammelt", GameState.count(&"gear") == gears + 1, "Zahnräder %d" % GameState.count(&"gear"))
