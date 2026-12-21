extends PlayerState
## Seilrutsche: Rusty hängt am Seil und saust zum Ende. Springen = loslassen mit Schwung.

var _line: Zipline
var _t: float = 0.0
var _speed: float = 0.0


func enter(msg: Dictionary) -> void:
	var p: Player = player
	_line = msg.line
	var a: Vector3 = _line.start_global()
	var b: Vector3 = _line.end_global()
	_t = clampf((p.global_position + Vector3.UP * cfg().zipline_hang - a).dot(b - a) / (b - a).length_squared(), 0.0, 0.9)
	_speed = maxf(4.0, p.motor.horizontal_velocity().length() * 0.5)
	p.flutter_used = false
	p.jump_buffer_t = 0.0
	p.anim.squash(Vector3(0.85, 1.2, 0.85))


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var a: Vector3 = _line.start_global()
	var b: Vector3 = _line.end_global()
	var dir: Vector3 = (b - a).normalized()
	_speed = move_toward(_speed, c.zipline_speed, c.zipline_accel * delta)
	_t += _speed * delta / a.distance_to(b)
	p.global_position = a.lerp(b, minf(_t, 1.0)) - Vector3.UP * c.zipline_hang
	p.velocity = Vector3.ZERO
	p.facing = atan2(-dir.x, -dir.z)
	if p.consume_jump():
		_release(dir * _speed * 0.9 + Vector3.UP * c.jump_velocity() * 0.7)
	elif _t >= 1.0:
		_release(dir * _speed * 0.6 + Vector3.UP * 3.0)


func _release(v: Vector3) -> void:
	machine.transition_to(&"Air", {"launch_velocity": v, "control_lock": 0.15})
