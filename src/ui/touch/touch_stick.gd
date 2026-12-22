class_name TouchStick
extends RefCounted
## Schwebender Analog-Stick: erscheint dort, wo der Daumen aufsetzt; rutscht der Daumen über den
## Rand, wandert die Mitte mit (kein „Festhängen“ am Anschlag). Weiche Kennlinie für feines Schleichen.

var config: TouchConfig
var active: bool = false
var origin: Vector2 = Vector2.ZERO
var thumb: Vector2 = Vector2.ZERO
var knob: Vector2 = Vector2.ZERO
var value: Vector2 = Vector2.ZERO
var _sent: Dictionary = {}


func begin(pos: Vector2) -> void:
	active = true
	origin = pos
	thumb = pos
	knob = pos


func move(pos: Vector2, radius: float) -> void:
	thumb = pos
	var d: Vector2 = thumb - origin
	if d.length() > radius:
		origin = thumb - d.normalized() * radius
	value = _shape(d / radius)


func end() -> void:
	active = false
	value = Vector2.ZERO
	_apply()


## Radialer Totbereich, dann Kurve; ab stick_full volle Kraft. Richtung bleibt stufenlos.
func _shape(v: Vector2) -> Vector2:
	var l: float = v.length()
	if l < config.stick_deadzone:
		return Vector2.ZERO
	var t: float = clampf((l - config.stick_deadzone) / (config.stick_full - config.stick_deadzone), 0.0, 1.0)
	return v / l * pow(t, config.stick_curve)


func update(delta: float) -> void:
	knob = knob.lerp(thumb, 1.0 - exp(-config.stick_knob_smooth * delta)) if active else origin
	_apply()


func _apply() -> void:
	_axis(&"move_left", maxf(-value.x, 0.0))
	_axis(&"move_right", maxf(value.x, 0.0))
	_axis(&"move_forward", maxf(-value.y, 0.0))
	_axis(&"move_back", maxf(value.y, 0.0))


func _axis(action: StringName, s: float) -> void:
	var old: float = float(_sent.get(action, 0.0))
	if absf(old - s) < 0.004 and not (s == 0.0 and old != 0.0):
		return
	_sent[action] = s
	TouchInput.send(action, s > 0.0, s)


func draw(c: CanvasItem, radius: float, alpha: float) -> void:
	if not active:
		return
	c.draw_circle(origin, radius, Color(1, 1, 1, alpha * 0.18))
	c.draw_arc(origin, radius, 0.0, TAU, 48, Color(1, 1, 1, alpha * 0.6), 3.0, true)
	var k: Vector2 = origin + (knob - origin).limit_length(radius)
	c.draw_circle(k, radius * 0.42, Color(1, 0.92, 0.7, alpha))
