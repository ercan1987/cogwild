extends Node
## Phase-3d-Prüfung (nur lokal): Klapperklippen – Zahlen, Texte, Rätsel-Verdrahtung und echte Sprung-Ketten
## (Simse, Mühlenterrassen, Wolkenpfad, Leuchtturm-Stufen) mit der echten Steuerung.
var results: Array[String] = []
var fails: int = 0
var p: Player
var rig: CameraRig
var lv: Node3D

func _ok(name: String, cond: bool, info: String) -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _act(action: StringName, pressed: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = pressed
	Input.parse_input_event(ev)

func _tap(action: StringName) -> void:
	_act(action, true); await _wait(0.08); _act(action, false); await _wait(0.1)

func _ready() -> void:
	_run.call_deferred()

func _stick(strength: float) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = &"move_forward"
	ev.pressed = strength > 0.01; ev.strength = strength
	Input.parse_input_event(ev)

## Steht auf "from" (oben), springt Richtung "to" (Oberkante), lenkt wie ein Spieler nach und flattert,
## wenn es knapp wird. true = oben gelandet.
func _hop(from: Vector3, to: Vector3, tol: float = 2.2) -> bool:
	p.global_position = from + Vector3.UP * 0.3; p.velocity = Vector3.ZERO
	await _wait(0.35)
	var ok: bool = false
	var fluttered: bool = false
	_aim(to)
	_stick(1.0)
	await _wait(0.05)
	_act(&"jump", true)
	for i in 80:
		await _wait(0.05)
		if i == 6 and not fluttered:
			_act(&"jump", false)
		var flat: float = _aim(to)
		_stick(clampf(flat / 2.5, 0.0, 1.0) if flat > 0.4 else 0.0)
		if not fluttered and i > 6 and p.velocity.y < 0.0 and p.global_position.y < to.y + 0.8 and not p.is_on_floor():
			fluttered = true
			_act(&"jump", true)  # Flattern
		if p.is_on_floor() and i > 2:
			ok = absf(p.global_position.y - to.y) < 0.6 and flat < tol
			break
	_stick(0.0); _act(&"jump", false)
	if not ok:
		print("  SPRUNG ", from.snapped(Vector3.ONE * 0.1), " -> ", to.snapped(Vector3.ONE * 0.1), " gelandet ", p.global_position.snapped(Vector3.ONE * 0.1), " ", p.state_machine.state_name())
	await _wait(0.1)
	return ok


func _aim(to: Vector3) -> float:
	var d: Vector3 = to - p.global_position
	rig.yaw = atan2(-d.x, -d.z); rig.yaw_goal = rig.yaw
	return Vector2(d.x, d.z).length()


func _ground(x: float, z: float) -> Vector3:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(x, 80, z), Vector3(x, -20, z), 1)
	var hit: Dictionary = lv.get_world_3d().direct_space_state.intersect_ray(q)
	return hit.position if not hit.is_empty() else Vector3(x, 0, z)


func _unlocked() -> void:
	for i in 60:
		if not p.input_locked: return
		await _wait(0.1)


func _chain(name: String, pts: Array) -> void:
	var good: int = 0
	var bad: Array[int] = []
	for i in pts.size() - 1:
		if await _hop(pts[i], pts[i + 1], 2.2 if i + 2 < pts.size() else 6.0): good += 1
		else: bad.append(i)
	_ok(name, bad.is_empty(), "%d/%d Sprünge geschafft%s" % [good, pts.size() - 1, "" if bad.is_empty() else ", nicht: %s" % str(bad)])

func _top(path: String, y_off: float = 0.0) -> Vector3:
	return (lv.get_node(path) as Node3D).global_position + Vector3.UP * y_off

func _run() -> void:
	lv = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	p = lv.get_node("Player"); rig = lv.get_node("CameraRig")
	await _wait(1.2)
	_ok("Gesamtzahlen Welt 1", GameState.total(&"gear") == 10 and GameState.total(&"screw") == 100 and GameState.total(&"robot") == 5
		and GameState.total(&"oil_can") == 2 and GameState.total(&"clock_key") == 5, "Zahnräder %d, Schrauben %d" % [GameState.total(&"gear"), GameState.total(&"screw")])
	_ok("Start auf dem Strand", p.is_on_floor(), "y %.2f" % p.global_position.y)
	var missing: Array[String] = []
	for n: Node in lv.find_children("*", "", true, false):
		for prop: String in ["dialogue_ids", "repeat_ids"]:
			var ids: Variant = n.get(prop)
			if ids is PackedStringArray:
				for id: String in ids:
					if not DialogueDB.has_line(id): missing.append(id)
	_ok("Alle Dialog-IDs vorhanden", missing.is_empty(), str(missing))
	var broken: Array[String] = []
	for n: Node in lv.find_children("*", "", true, false):
		if n is LogicCounter:
			for s: NodePath in (n as LogicCounter).sources:
				if not n.get_node_or_null(s) is Triggerable: broken.append("%s -> %s" % [n.name, s])
			if n.get_node_or_null((n as LogicCounter).reward_target) == null: broken.append("%s: Ziel fehlt" % n.name)
	_ok("Rätsel-Verdrahtung", broken.is_empty(), str(broken))
	# Simse der Steilklippe
	GameState.unlock(&"ram_fist", false)
	for e: Node in get_tree().get_nodes_in_group(&"enemy"):
		e.process_mode = Node.PROCESS_MODE_DISABLED  # Sprung-Ketten ohne Störenfriede prüfen
	var ledges: Array = []
	for k in 9: ledges.append(_top("Klippe/Sims%d" % k))
	ledges.push_front(_ground(ledges[0].x - 2.0, ledges[0].z + 3.0))
	await _chain("Simse bis aufs Plateau", ledges + [Vector3(20, 24.0, -57)])
	# Mühlenterrassen + Ausguck
	var ter: Array = []
	for i in 9: ter.append(_top("Muehle/Terrasse%d" % i, 4.19))
	ter.append(_top("Muehle/Ausguck"))
	await _chain("Mühlenterrassen bis zum Ausguck", ter)
	await _unlocked()
	# Wolkenpfad zur schwebenden Insel
	var pad: Vector3 = _top("Wiese/SpringPad", 0.7)
	p.global_position = pad + Vector3.UP * 0.2; p.velocity = Vector3.ZERO
	await _wait(0.4)
	await _tap(&"jump")
	var peak: float = 0.0
	for i in 20:
		await _wait(0.05); peak = maxf(peak, p.global_position.y)
	_ok("Spring-Pad reicht bis zur ersten Wolke", peak > _top("Wiese/Wolke0").y + 0.5, "Gipfel %.1f, Wolke %.1f" % [peak, _top("Wiese/Wolke0").y])
	var cl: Array = []
	for i in 6: cl.append(_top("Wiese/Wolke%d" % i))
	cl.append(_top("Wiese/Insel") + Vector3(2.0, 0, -1.0))
	await _chain("Wolkenpfad zur Insel", cl)
	await _unlocked()
	# Leuchtturm: Kurbel aufziehen, Stufen hoch
	var crank: Crank = lv.get_node("Hafen/LeuchtturmKurbel")
	for i in 3:
		p.global_position = crank.global_position + crank.global_basis.z * 1.6 + Vector3.UP * 0.3; p.velocity = Vector3.ZERO
		p.facing = crank.global_rotation.y; rig.yaw = p.facing
		await _wait(0.3)
		_act(&"crouch", true); await _wait(0.05); await _tap(&"attack"); await _wait(0.45); _act(&"crouch", false)
	await _wait(1.0)
	_ok("Kurbel fährt Stufen aus", crank.is_completed and (lv.get_node("Hafen/Stufen/Stufe0") as Node3D).visible, "")
	var st: Array = [Vector3(crank.global_position.x, 4.5, crank.global_position.z)]
	for i in 14: st.append(_top("Hafen/Stufen/Stufe%d" % i))
	st.append(_top("Hafen/LeuchtturmZahnrad", -1.1))
	await _chain("Leuchtturm-Stufen bis zum Umgang", st)
	# Wasser
	p.global_position = Vector3(S_LAKE.x, 3.0, S_LAKE.z); p.velocity = Vector3.ZERO
	await _wait(1.5)
	_ok("Schwimmen im See", p.state_machine.state_name() == &"Swim", "Zustand %s" % p.state_machine.state_name())
	p.global_position = Vector3(0, 3.0, 100); p.velocity = Vector3.ZERO
	await _wait(1.5)
	_ok("Schwimmen im Meer", p.state_machine.state_name() == &"Swim", "Zustand %s" % p.state_machine.state_name())
	print("==== PHASE 3d ====")
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)
	get_tree().quit()

const S_LAKE: Vector3 = Vector3(-56, 0.8, -6)
