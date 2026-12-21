extends PlayerState
## Rutschen: Rusty saust bergab, lenkt etwas mit links/rechts und kann jederzeit abspringen
## (der Schwung bleibt erhalten). Endet auf ebenem Boden außerhalb der Rutsche.

var _zone: SlideZone


func enter(msg: Dictionary) -> void:
	_zone = msg.get("zone")
	player.anim.squash(Vector3(1.2, 0.8, 1.2))


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var down: Vector3 = _downhill()
	var right: Vector3 = down.cross(Vector3.UP).normalized()
	var steer: float = right.dot(p.move_input)
	var target: Vector3 = down * c.slide_max_speed + right * steer * c.slide_steer
	p.motor.accelerate_to(target, c.slide_accel, delta)
	var hv: Vector3 = p.motor.horizontal_velocity()
	if hv.length() > 0.5:
		p.facing = atan2(-hv.x, -hv.z)
	if p.is_on_floor():
		p.velocity.y = -4.0  # am Hang kleben
	else:
		p.motor.apply_gravity(delta)
	if p.consume_jump():
		machine.transition_to(&"Air", {"jump": true})
	elif not p.is_on_floor() and time > 0.15:
		machine.transition_to(&"Air", {})
	elif not _in_zone() and (hv.length() < 3.0 or p.get_floor_normal().y > 0.97):
		machine.transition_to(p.ground_state())


func _downhill() -> Vector3:
	var p: Player = player
	if p.is_on_floor():
		var n: Vector3 = p.get_floor_normal()
		var d: Vector3 = (Vector3.DOWN - n * n.dot(Vector3.DOWN)) * Vector3(1, 0, 1)
		if d.length() > 0.08:
			return d.normalized()
	return _zone.downhill() if is_instance_valid(_zone) else p.motor.forward()


func _in_zone() -> bool:
	return is_instance_valid(_zone) and _zone.overlaps_body(player)
