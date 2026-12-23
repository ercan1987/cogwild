class_name TouchRouter
extends RefCounted
## Ordnet jeden Finger genau einem Ziel zu: Knopf (Treffer), sonst Stick (Stick-Seite), sonst Kamera.
## - Vom Ducken-Knopf auf Sprung/Hieb rutschen: beide gedrückt (Salto, Ramm-Faust).
## - Vom Sprung-Knopf weiterwischen: Sprung bleibt gedrückt (Flattern), der Daumen dreht die Kamera.
## - Doppelt tippen auf der Kamera-Seite: Kamera hinter Rusty.
## - Während Dialog, Jubel oder Kamerafahrt: ein Tipp irgendwo = weiter (wie Springen).

## Sperren, bei denen ein Tipp irgendwo „weiter“ bedeutet (nicht Ego-Blick oder Pip allein – da steuert der Daumen).
const WAITING: Array[StringName] = [&"dialogue", &"showcase", &"flight", &"celebration"]

var controls: TouchControls
var _owner: Dictionary = {}   # Finger -> "stick" | "cam" | TouchButton
var _extra: Dictionary = {}   # Finger -> zusätzlich gedrückter Knopf
var _cam_from_jump: Dictionary = {}   # Finger -> true, wenn er vom Sprung-Knopf aus die Kamera dreht
var _tap_release: int = 0     # Bilder, bis der „Weiter“-Tipp wieder losgelassen wird


func button_at(pos: Vector2) -> TouchButton:
	var best: TouchButton = null
	for b: TouchButton in controls.buttons:
		if b.hit(pos, controls.config.hit_scale) and (best == null or pos.distance_to(b.center) < pos.distance_to(best.center)):
			best = b
	return best


func press(i: int, pos: Vector2, double_tap: bool = false) -> void:
	var b: TouchButton = button_at(pos)
	if b == controls.options:
		controls.settings.open = true
		return
	if b:
		b.hold(i, controls.config.haptic_ms)
		_owner[i] = b
		return
	var p: Player = controls.get_tree().get_first_node_in_group(&"player") as Player
	if p and WAITING.any(func(r: StringName) -> bool: return p.is_locked_by(r)):
		TouchInput.send(&"jump", true)   # weiter im Dialog / Kamerafahrt überspringen
		_tap_release = 2
		return
	if controls.in_stick_zone(pos) and not controls.stick.active:
		controls.stick.begin(pos)
		_owner[i] = "stick"
	elif not controls.cam.active:
		controls.cam.begin()
		_owner[i] = "cam"
		if double_tap:
			_recenter()


func drag(i: int, pos: Vector2, rel: Vector2) -> void:
	var o: Variant = _owner.get(i)
	if o is String and o == "stick":
		controls.stick.move(pos, controls.config.stick_radius * controls.size.y)
	elif o is String and o == "cam":
		controls.cam.drag(rel, controls.size.y)
	elif o is TouchButton:
		var from: TouchButton = o as TouchButton
		if _cam_from_jump.has(i):
			controls.cam.drag(rel, controls.size.y)
			return
		var over: TouchButton = button_at(pos)
		if from.action == &"jump" and over == null and pos.distance_to(from.center) > from.radius * controls.config.jump_drag_start \
				and not controls.cam.active:
			controls.cam.begin()
			_cam_from_jump[i] = true
			return
		if over == null or over == from or over == _extra.get(i) or over == controls.options:
			return
		if from.action == &"crouch":   # Ducken bleibt gedrückt, der neue Knopf kommt dazu
			if _extra.has(i):
				(_extra[i] as TouchButton).release(i)
			over.hold(i, controls.config.haptic_ms)
			_extra[i] = over
		else:
			from.release(i)
			over.hold(i, controls.config.haptic_ms)
			_owner[i] = over


func lift(i: int) -> void:
	var o: Variant = _owner.get(i)
	if o is String and o == "stick":
		controls.stick.end()
	elif o is String and o == "cam":
		controls.cam.end()
	elif o is TouchButton:
		(o as TouchButton).release(i)
	if _cam_from_jump.has(i):
		controls.cam.end()
	if _extra.has(i):
		(_extra[i] as TouchButton).release(i)
	_owner.erase(i)
	_extra.erase(i)
	_cam_from_jump.erase(i)


func update() -> void:
	if _tap_release > 0:
		_tap_release -= 1
		if _tap_release == 0:
			TouchInput.send(&"jump", false)


func release_everything() -> void:
	for i: int in _owner.keys():
		lift(i)


func _recenter() -> void:
	var rig: CameraRig = controls.get_tree().get_first_node_in_group(&"camera_rig") as CameraRig
	if rig and rig.target:
		rig.yaw_goal = rig.target.facing
