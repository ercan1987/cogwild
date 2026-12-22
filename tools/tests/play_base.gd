extends Node
## Gemeinsame Helfer für Spiel-Tests mit der echten Steuerung (nur lokal).
var results: Array[String] = []
var fails: int = 0
var p: Player
var rig: CameraRig
var lv: Node3D

func _ok(name: String, cond: bool, info: String = "") -> void:
	results.append("%s  %s  –  %s" % ["OK    " if cond else "FEHLER", name, info])
	print("  > ", results.back())
	if not cond: fails += 1

func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _act(action: StringName, pressed: bool) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = action; ev.pressed = pressed
	Input.parse_input_event(ev)

func _tap(action: StringName) -> void:
	_act(action, true); await _wait(0.08); _act(action, false); await _wait(0.1)

func _stick(strength: float) -> void:
	var ev: InputEventAction = InputEventAction.new(); ev.action = &"move_forward"
	ev.pressed = strength > 0.01; ev.strength = strength
	Input.parse_input_event(ev)

func _release_all() -> void:
	for a: StringName in [&"move_forward", &"move_back", &"move_left", &"move_right", &"jump", &"crouch", &"attack"]: _act(a, false)

func N(path: String) -> Node3D:
	return lv.get_node(path) as Node3D

## Teleport (Zustand zurücksetzen, damit keine alten Überlappungen greifen).
func _put(pos: Vector3, settle: float = 0.35) -> void:
	await _unlock()
	_release_all()
	p.state_machine.transition_to(&"Air")
	p.global_position = pos + Vector3.UP * 0.3; p.velocity = Vector3.ZERO
	await _wait(settle)

func _aim(to: Vector3) -> float:
	var d: Vector3 = to - p.global_position
	rig.yaw = atan2(-d.x, -d.z); rig.yaw_goal = rig.yaw
	return Vector2(d.x, d.z).length()

## Steht auf "from", springt Richtung "to", lenkt nach und flattert bei Bedarf. true = oben gelandet.
func _hop(from: Vector3, to: Vector3, tol: float = 2.2) -> bool:
	await _put(from)
	await _unlock()
	var ok: bool = false
	var fluttered: bool = false
	_aim(to); _stick(1.0)
	await _wait(0.05)
	_act(&"jump", true)
	for i in 80:
		await _wait(0.05)
		if i == 6 and not fluttered: _act(&"jump", false)
		var flat: float = _aim(to)
		_stick(clampf(flat / 2.5, 0.0, 1.0) if flat > 0.4 else 0.0)
		if not fluttered and i > 6 and p.velocity.y < 0.0 and p.global_position.y < to.y + 0.8 and not p.is_on_floor():
			fluttered = true
			_act(&"jump", true)
		if p.is_on_floor() and i > 2:
			ok = absf(p.global_position.y - to.y) < 0.7 and flat < tol
			break
	_stick(0.0); _act(&"jump", false)
	if not ok:
		print("  SPRUNG ", from.snapped(Vector3.ONE * 0.1), " -> ", to.snapped(Vector3.ONE * 0.1), " gelandet ", p.global_position.snapped(Vector3.ONE * 0.1), " ", p.state_machine.state_name())
	await _wait(0.1)
	return ok

func _chain(name: String, pts: Array) -> void:
	var good: int = 0
	var bad: Array[int] = []
	for i in pts.size() - 1:
		if await _hop(pts[i], pts[i + 1], 2.2 if i + 2 < pts.size() else 6.0): good += 1
		else: bad.append(i)
	_ok(name, bad.is_empty(), "%d/%d Sprünge geschafft%s" % [good, pts.size() - 1, "" if bad.is_empty() else ", nicht: %s" % str(bad)])

## Läuft (Stick voll) bis zum Ziel oder bis die Zeit um ist; liefert die erreichte Position.
func _walk(to: Vector3, seconds: float) -> Vector3:
	_stick(1.0)
	for i in int(seconds / 0.05):
		await _wait(0.05)
		if _aim(to) < 0.8: break
	_stick(0.0)
	await _wait(0.3)
	return p.global_position

## Hält Sprung (für Flattern / Sprungpolster) und lenkt dabei Richtung "to"; liefert die höchste Höhe.
## Gelenkt wird erst, wenn Rusty höher als "steer_above" ist (z. B. erst aus dem Aufwind heraus, wenn er oben ist).
func _fly(to: Vector3, seconds: float, hold_jump: bool = true, steer_above: float = -999.0) -> float:
	var top: float = -999.0
	if hold_jump: _act(&"jump", true)
	for i in int(seconds / 0.05):
		await _wait(0.05)
		top = maxf(top, p.global_position.y)
		var flat: float = _aim(to)
		var steer: bool = p.global_position.y > steer_above
		_stick(clampf(flat / 2.5, 0.0, 1.0) if flat > 0.4 and steer else 0.0)
		if i > 6 and p.is_on_floor(): break
	_stick(0.0); _act(&"jump", false)
	await _wait(0.2)
	return top

## Wartet, bis keine Sperre (Jubel, Dialog) mehr aktiv ist; Dialoge werden weitergeklickt.
func _unlock() -> void:
	for i in 80:
		if not p.input_locked: return
		await _tap(&"jump"); await _wait(0.15)

## Wie ein Spieler: von neben dem Sprungpolster mit gehaltenem Sprung draufhüpfen, oben Richtung Ziel lenken.
func _bounce(pad: Node3D, to: Vector3, steer_above: float, side: Vector3 = Vector3(0, 0, -2.0)) -> void:
	await _put(pad.global_position + side)
	_aim(pad.global_position); _stick(0.6)
	await _wait(0.05)
	_act(&"jump", true)
	for i in 14:
		await _wait(0.05)
		_aim(pad.global_position)
		if p.global_position.y > steer_above - 2.0 and p.velocity.y > 0.0 and i > 4: break
	await _fly(to, 3.5, true, steer_above)

func _state() -> StringName:
	return p.state_machine.state_name()

func _report(title: String) -> void:
	print("==== %s ====" % title)
	for r: String in results: print(r)
	print("Fehlgeschlagen: %d" % fails)

## Benannte Punkte aus tools/tests/kk2_points.txt (vom Level-Generator geschrieben).
var PTS: Dictionary = {}

func _load_points() -> void:
	var f: FileAccess = FileAccess.open("res://tools/tests/kk2_points.txt", FileAccess.READ)
	while f and not f.eof_reached():
		var v: PackedStringArray = f.get_line().split(",")
		if v.size() == 4: PTS[v[0]] = Vector3(float(v[1]), float(v[2]), float(v[3]))

## Klettert vorwärts (Leiter/Ranken), bis Rusty oben auf festem Boden steht.
func _climb(target_y: float, seconds: float) -> bool:
	_act(&"move_forward", true)
	for i in int(seconds / 0.05):
		await _wait(0.05)
		if p.is_on_floor() and p.global_position.y > target_y - 0.5: break
	_act(&"move_forward", false)
	await _wait(0.4)
	return p.is_on_floor() and p.global_position.y > target_y - 0.6
