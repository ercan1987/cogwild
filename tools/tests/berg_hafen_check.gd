extends "res://tools/tests/play_base.gd"
## Zone 1 des Bergs (Ankunftsbucht und Muschelhafen): Zahlen, Verdrahtung und jede Station mit der echten Steuerung.
## Orte kommen aus tools/tests/berg_hafen_orte.json (schreibt tools/levelgen/berg/gen_berg.py).
## godot --headless --fixed-fps 60 --path . res://tools/tests/berg_hafen_check.tscn [-- station ...]   (bruno, klippen, strand, wege, hafen, leuchtturm, wrack)

const SCENE: String = "res://scenes/levels/berg.tscn"
var O: Dictionary = {}

func _ready() -> void:
	_run.call_deferred()

func V(a: Variant) -> Vector3:
	return Vector3(float(a[0]), float(a[1]), float(a[2]))

func Z(name: String) -> Node3D:
	return lv.get_node_or_null("Hafen/" + name) as Node3D

## Stellt die Figur vor ein Ding und schlägt zu: "attack" = Hieb, "ram" = Ramm-Faust.
func _hit(node: Node3D, kind: StringName = &"attack", from: Vector3 = Vector3(0, 0.2, 1.5)) -> void:
	var at: Vector3 = node.global_position + from
	await _put(at, 0.25)
	p.facing = atan2(-(node.global_position.x - at.x), -(node.global_position.z - at.z)); rig.yaw = p.facing; rig.yaw_goal = p.facing
	if kind == &"ram":
		_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.5); _act(&"crouch", false)
	else:
		await _tap(&"attack"); await _wait(0.65)

## Bohrer-Stampfer von oben auf einen Ort (aus 4,5 m fallen und dabei ducken).
func _pound(at: Vector3) -> void:
	await _put(at + Vector3(0, 4.5, 0))      # hoch genug, dass die Figur beim Stampfen noch fällt
	await _tap(&"crouch"); await _wait(1.8)

## Stellt die Figur unter den Griff einer Seilrutsche und fährt mit; true = gefahren und am Ende gelandet.
func _ride(zl: Node3D, seconds: float) -> bool:
	await _put(zl.global_position + Vector3(0, -2.5, 0), 0.25)
	if _state() != &"Zipline": await _tap(&"jump")
	var rode: bool = false
	for i in int(seconds / 0.1):
		await _wait(0.1)
		rode = rode or _state() == &"Zipline"
		if rode and p.is_on_floor(): break
	return rode and p.is_on_floor()

func _free() -> void:
	for i in 90:
		if not p.input_locked: return
		await _tap(&"jump"); await _wait(0.15)

func _grab(node: Node3D, name: String) -> void:
	if node == null or not is_instance_valid(node):
		_ok(name, false, "Ding fehlt")
		return
	var before: int = GameState.count(node.get(&"kind"))
	var kind: StringName = node.get(&"kind")
	await _put(node.global_position - Vector3(0, 0.6, 0), 0.3)
	await _free()
	_ok(name, GameState.count(kind) == before + 1, "%s: %d" % [kind, GameState.count(kind)])

func _run() -> void:
	O = JSON.parse_string(FileAccess.get_file_as_string("res://tools/tests/berg_hafen_orte.json"))
	lv = (load(SCENE) as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	for e: Node in get_tree().get_nodes_in_group(&"enemy"): e.process_mode = Node.PROCESS_MODE_DISABLED
	await _wait(1.2)
	_ok("Zahlen der Welt", GameState.total(&"gear") == 13 and GameState.total(&"wichtel") == 28 and GameState.total(&"screw") >= 500,
		"Zahnräder %d, Wichtel %d, Schrauben %d, Schlüssel %d, Ölkannen %d" % [GameState.total(&"gear"), GameState.total(&"wichtel"), GameState.total(&"screw"), GameState.total(&"clock_key"), GameState.total(&"oil_can")])
	var missing: Array[String] = []
	var broken: Array[String] = []
	for n: Node in lv.find_children("*", "", true, false):
		for prop: String in ["dialogue_ids", "repeat_ids", "quip_ids"]:
			var ids: Variant = n.get(prop)
			if ids is PackedStringArray:
				for id: String in ids:
					if not DialogueDB.has_line(id): missing.append(id)
		if n is LogicCounter:
			for s: NodePath in (n as LogicCounter).sources:
				if not n.get_node_or_null(s) is Triggerable: broken.append("%s -> %s" % [n.name, s])
			if n.get_node_or_null((n as LogicCounter).reward_target) == null: broken.append("%s: Ziel fehlt" % n.name)
		for prop: String in ["reward", "reward_target"]:
			var path: Variant = n.get(prop)
			if path is NodePath and not (path as NodePath).is_empty() and n.get_node_or_null(path) == null: broken.append("%s: %s fehlt" % [n.name, prop])
	_ok("Alle Dialog-IDs vorhanden", missing.is_empty(), str(missing))
	_ok("Rätsel-Verdrahtung", broken.is_empty(), str(broken))
	var only: PackedStringArray = OS.get_cmdline_user_args()      # z. B. "-- wrack": nur diese Station (zum Nachstellen)
	if not only.is_empty():
		GameState.unlock(&"ram_fist", false)
		for station: String in only: await call("_" + station)
		_report("Berg, Zone 1 (nur %s)" % ", ".join(only))
		get_tree().quit()
		return
	await _bruno()
	await _klippen()
	await _strand()
	await _wege()
	await _hafen()
	await _leuchtturm()
	await _wrack()
	await _wait(0.5); await _free()
	_ok("Alle fünf Wichtel -> Zahnrad beim Bürgermeister", GameState.count(&"wichtel") == 5 and Z("WichtelZahnrad") != null and Z("WichtelZahnrad").visible, "Wichtel %d" % GameState.count(&"wichtel"))
	if Z("WichtelZahnrad") and Z("WichtelZahnrad").visible: await _grab(Z("WichtelZahnrad"), "Wichtel-Zahnrad eingesammelt")
	_ok("Vier Zahnräder der Bucht", GameState.count(&"gear") == 4, "Zahnräder %d" % GameState.count(&"gear"))
	_report("Berg, Zone 1: Ankunftsbucht und Muschelhafen")
	get_tree().quit()

func _bruno() -> void:
	var cage: BrunoCage = Z("BrunosKaefig") as BrunoCage
	await _pound(cage.global_position + cage.global_basis * Vector3(0, 0.0, -2.7))
	await _wait(1.8); await _free(); await _wait(0.3)
	_ok("Bruno befreit: Ramm-Faust", cage.is_completed and GameState.has_ability(&"ram_fist"), "Käfig offen %s" % cage.is_completed)

func _klippen() -> void:
	var st: Array = []
	for k: Variant in O["klippen"]: st.append(V(k))
	var first: Vector3 = st[0]
	var beach: Vector3 = first + (Vector3(0, 0, 0) - Vector3(first.x, 0, first.z)).normalized() * 7.5
	await _put(Vector3(beach.x, first.y + 1.0, beach.z), 0.8)
	await _chain("Klippensprung: fünf Trittfelsen hinaus", [p.global_position] + st)
	await _grab(Z("Wichtel5"), "Wichtel 5 auf der letzten Klippe")
	await _pound(Z("KlippenSchalter").global_position + Vector3(0, 0.3, 0))
	_ok("Stampfschalter gibt die Ölkanne frei", Z("KlippenOel").visible)
	await _grab(Z("KlippenOel"), "Ölkanne eingesammelt")
	var rode: bool = await _ride(Z("KlippenSeil"), 14.0)
	_ok("Seilrutsche von der Klippe zurück an den Strand", rode and p.global_position.y < 6.0, "bei %s, Zustand %s" % [p.global_position.snapped(Vector3.ONE * 0.1), _state()])

func _strand() -> void:
	var palm: Node3D = Z("WichtelPalme")
	await _put(palm.global_position + Vector3(0, 0.3, 1.4))
	_aim(palm.global_position)
	_act(&"move_forward", true)
	for i in 120:
		await _wait(0.05)
		if not is_instance_valid(Z("Wichtel1")) or GameState.count(&"wichtel") >= 2: break
	_act(&"move_forward", false)
	_ok("Palme hoch zu Wichtel 1", GameState.count(&"wichtel") == 2, "Höhe %.1f, Zustand %s" % [p.global_position.y - palm.global_position.y, _state()])
	var w4: int = GameState.count(&"wichtel")
	await _pound(V(O["stampf"]) + Vector3(0, 0.3, 0))
	await _wait(0.6)
	if is_instance_valid(Z("Wichtel4")) and Z("Wichtel4").visible: await _put(Z("Wichtel4").global_position - Vector3(0, 0.6, 0), 0.3)
	_ok("Stampfstelle im Sand gibt Wichtel 4 frei", GameState.count(&"wichtel") == w4 + 1, "Wichtel %d" % GameState.count(&"wichtel"))

func _wege() -> void:
	var names: Array[String] = ["Zu Fuß vom Strand über den Steg aufs Hauptdeck", "Zu Fuß vom Strand über den Steg auf den Leuchtfels"]
	for k: int in names.size():
		var pts: Array = O["wege"][k]
		await _put(V(pts[0]) + Vector3(0, 0.3, 0))
		var at: Vector3 = p.global_position
		for i: int in range(1, pts.size()): at = await _walk(V(pts[i]), 16.0)
		var goal: Vector3 = V(pts[pts.size() - 1])
		_ok(names[k], Vector2(at.x - goal.x, at.z - goal.z).length() < 2.5 and absf(at.y - goal.y) < 1.2 and p.is_on_floor(), "bei %s, Ziel %s" % [at.snapped(Vector3.ONE * 0.1), goal.snapped(Vector3.ONE * 0.1)])

func _hafen() -> void:
	var deck: Vector3 = V(O["deck"])
	await _put(deck + Vector3(0, 0.4, 0))
	_ok("Hauptdeck trägt", p.is_on_floor() and absf(p.global_position.y - deck.y) < 0.5, "y %.2f" % p.global_position.y)
	var kran: Vector3 = V(O["kran"])
	await _put(Vector3(kran.x + 1.3, deck.y + 0.3, kran.z))
	_aim(Vector3(kran.x, deck.y, kran.z))
	_ok("Kranpfosten hoch auf den Ausguck", await _climb(kran.y, 6.0), "y %.1f (Ausguck %.1f), Zustand %s" % [p.global_position.y, kran.y, _state()])
	for name: String in ["Ziel1", "Ziel2", "Zielfloss/Ziel3"]:      # Muttern-Spucker: aus 9 m auf die Scheibe
		var target: HitTarget = Z(name) as HitTarget
		var nut: NutProjectile = (load("res://scenes/gameplay/projectiles/nut.tscn") as PackedScene).instantiate()
		lv.add_child(nut)
		var front: Vector3 = -target.global_basis.z
		var from: Vector3 = target.hit_position() + Vector3(front.x, 0.0, front.z).normalized() * (3.0 if name.contains("floss") else 9.0) + Vector3(0, 0.3, 0)
		nut.launch(from, (target.hit_position() - from).normalized() * 30.0 + Vector3.UP * 0.5, p)
		await _wait(0.7)
		_ok("Mutter trifft %s" % name, target.is_completed)
	await _wait(0.6); await _free()
	_ok("Drei Ziele -> Zahnrad auf dem Hauptdeck", Z("ZielZahnrad").visible)
	await _grab(Z("ZielZahnrad"), "Hafen-Zahnrad eingesammelt")
	var clam: Node3D = Z("WichtelMuschel")
	var wichtel: Node3D = Z("Wichtel2")
	await _bounce(clam, wichtel.global_position, clam.global_position.y + 3.0, Vector3(0, 0, 2.0))
	await _wait(0.4)
	_ok("Sprungmuschel trägt zu Wichtel 2 auf dem Dach", GameState.count(&"wichtel") == 4, "Wichtel %d, y %.1f" % [GameState.count(&"wichtel"), p.global_position.y])

func _leuchtturm() -> void:
	var crank: Crank = Z("LeuchtturmKurbel") as Crank
	for i in 3: await _hit(crank, &"ram", crank.global_basis.z * 1.6 + Vector3(0, 0.2, 0))
	await _wait(1.0)
	_ok("Kurbel fährt die Stufen aus", crank.is_completed and Z("Stufen/Stufe0").visible)
	var gears: int = GameState.count(&"gear")
	var steps: Array = O["leuchtturm"]["stufen"]
	await _put(V(steps[0]) + Vector3(0, 0.2, 0))
	var pts: Array = []
	for s: Variant in steps: pts.append(V(s))
	pts.append(V(O["leuchtturm"]["umgang"]))
	await _chain("Leuchtturm-Stufen bis zum Umgang", pts)
	await _free()
	if is_instance_valid(Z("LeuchtturmZahnrad")): await _put(Z("LeuchtturmZahnrad").global_position - Vector3(0, 0.8, 0), 0.4)
	await _free()
	_ok("Leuchtturm-Zahnrad auf dem Umgang eingesammelt", GameState.count(&"gear") == gears + 1, "Zahnräder %d" % GameState.count(&"gear"))
	var rode: bool = await _ride(Z("LeuchtSeil"), 22.0)
	var goal: Vector3 = V(O["seil"][1])
	_ok("Seilrutsche vom Leuchtturm auf die erste Schulter", rode and absf(p.global_position.y - goal.y) < 1.5, "bei %s, Zustand %s" % [p.global_position.snapped(Vector3.ONE * 0.1), _state()])

func _wrack() -> void:
	var mast: Vector3 = V(O["wrack"]["mast"])
	var had: int = GameState.count(&"wichtel")
	await _put(Vector3(mast.x + 1.6, 0.2, mast.z), 0.6)      # schwimmt neben dem Mast: herausspringen, festhalten, hinaufklettern
	_aim(Vector3(mast.x, 0.0, mast.z))
	_act(&"move_forward", true)
	await _wait(0.2); await _tap(&"jump")
	for i in 200:
		await _wait(0.05)
		if _state() == &"Swim" and i % 12 == 11: await _tap(&"jump")
		if p.is_on_floor() and p.global_position.y > mast.y - 0.5: break
	_act(&"move_forward", false)
	await _wait(0.4)
	_ok("Am Mast hinauf in den Mastkorb", p.is_on_floor() and absf(p.global_position.y - mast.y) < 0.6, "y %.1f (Korb %.1f), Zustand %s" % [p.global_position.y, mast.y, _state()])
	if is_instance_valid(Z("Wichtel3")): await _walk(Z("Wichtel3").global_position, 1.2)
	_ok("Wichtel 3 im Mastkorb eingesammelt", GameState.count(&"wichtel") == had + 1, "Wichtel %d" % GameState.count(&"wichtel"))
	var chest: Node3D = Z("WrackTruhe")
	var hole: Vector3 = V(O["wrack"]["loch"])
	var from: Vector3 = chest.global_position + (hole - chest.global_position).normalized() * 2.6 + Vector3(0, 0.3, 0)
	await _put(Vector3(from.x, -0.5, from.z), 0.5)      # an der Oberfläche über dem Loch: abtauchen (Ducken), dann vor die Truhe
	_act(&"crouch", true); await _wait(0.7)
	p.global_position = from; p.velocity = Vector3.ZERO
	p.facing = atan2(-(chest.global_position.x - from.x), -(chest.global_position.z - from.z)); rig.yaw = p.facing; rig.yaw_goal = p.facing
	await _wait(0.1); _act(&"crouch", false)
	var gears: int = GameState.count(&"gear")
	await _tap(&"attack"); await _wait(0.9)
	_ok("Torpedo öffnet die Truhe im Wrack", (chest as Triggerable).is_completed, "Zustand %s, Tiefe y %.1f" % [_state(), p.global_position.y])
	await _free()
	if is_instance_valid(Z("WrackZahnrad")) and Z("WrackZahnrad").visible: await _put(Z("WrackZahnrad").global_position - Vector3(0, 0.8, 0), 0.4)
	await _free()
	_ok("Wrack-Zahnrad eingesammelt", GameState.count(&"gear") == gears + 1, "Zahnräder %d" % GameState.count(&"gear"))
