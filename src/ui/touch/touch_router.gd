class_name TouchRouter
extends RefCounted
## Ordnet jeden Finger genau einem Ziel zu: Knopf (Treffer), sonst Stick (linke Seite), sonst Kamera.
## Rutscht ein Finger vom Ducken-Knopf auf einen anderen Knopf, bleiben beide gedrückt (Salto, Ramm-Faust).

var controls: TouchControls
var _owner: Dictionary = {}   # Finger -> "stick" | "cam" | TouchButton
var _extra: Dictionary = {}   # Finger -> zusätzlich gedrückter Knopf


func button_at(pos: Vector2) -> TouchButton:
	var best: TouchButton = null
	for b: TouchButton in controls.buttons:
		if b.hit(pos, controls.config.hit_scale) and (best == null or pos.distance_to(b.center) < pos.distance_to(best.center)):
			best = b
	return best


func press(i: int, pos: Vector2) -> void:
	var b: TouchButton = button_at(pos)
	if b:
		b.hold(i, controls.config.haptic_ms)
		_owner[i] = b
	elif pos.x < controls.size.x * controls.config.stick_zone and not controls.stick.active:
		controls.stick.begin(pos)
		_owner[i] = "stick"
	elif not controls.cam.active:
		controls.cam.begin()
		_owner[i] = "cam"


func drag(i: int, pos: Vector2, rel: Vector2) -> void:
	var o: Variant = _owner.get(i)
	if o is String and o == "stick":
		controls.stick.move(pos, controls.config.stick_radius * controls.size.y)
	elif o is String and o == "cam":
		controls.cam.drag(rel, controls.size.y)
	elif o is TouchButton:
		var from: TouchButton = o as TouchButton
		var over: TouchButton = button_at(pos)
		if over == null or over == from or over == _extra.get(i):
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
	if _extra.has(i):
		(_extra[i] as TouchButton).release(i)
	_owner.erase(i)
	_extra.erase(i)


func release_everything() -> void:
	for i: int in _owner.keys():
		lift(i)
