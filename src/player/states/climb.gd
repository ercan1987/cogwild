extends PlayerState
## Klettern an Palmen, Stangen und Ranken-Wänden. Vor/Zurück = hoch/runter, Links/Rechts = drumherum
## bzw. seitwärts. Springen = Absprung nach hinten, Ducken = loslassen. Oben geht es über die Kante.

var _c: Climbable
var _h: float = 0.0
var _angle: float = 0.0   ## POLE: Winkel um den Stamm
var _side: float = 0.0    ## WALL: seitliche Position


func enter(msg: Dictionary) -> void:
	var p: Player = player
	_c = msg.climbable
	p.velocity = Vector3.ZERO
	p.flutter_used = false
	p.peck_used = false
	var local: Vector3 = _c.to_local(p.global_position)
	_h = clampf(local.y, 0.0, _c.height - 0.8)
	_angle = atan2(local.z, local.x)
	_side = clampf(local.x, -_c.width * 0.5 + 0.4, _c.width * 0.5 - 0.4)
	_place()


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var up: float = 0.0 if p.input_locked else Input.get_axis(&"move_back", &"move_forward")
	var side: float = 0.0 if p.input_locked else Input.get_axis(&"move_left", &"move_right")
	_h += up * c.climb_speed * delta
	if _c.mode == Climbable.Mode.POLE:
		_angle -= side * c.climb_turn_speed * delta
	else:
		_side = clampf(_side + side * c.climb_speed * delta, -_c.width * 0.5 + 0.4, _c.width * 0.5 - 0.4)
	p.velocity = Vector3.ZERO
	p.anim.set_climb_speed(Vector2(up, side).length())
	if p.consume_jump():
		_leave(_outward() * c.climb_jump_off_speed + Vector3.UP * c.jump_velocity() * 0.85)
	elif p.pressed(&"crouch"):
		_leave(_outward() * 1.5)
	elif _h >= _c.height - 0.6 and up > 0.1 and _c.top_exit:
		_leave(-_outward() * 3.0 + Vector3.UP * 8.0, 0.25)  # über die Kante nach oben
	elif _h <= 0.0 and up < -0.1:
		machine.transition_to(p.ground_state())
	else:
		_h = clampf(_h, 0.0, _c.height - 0.6)
		_place()


func _place() -> void:
	var p: Player = player
	if _c.mode == Climbable.Mode.POLE:
		var r: float = _c.radius + 0.45
		p.global_position = _c.to_global(Vector3(cos(_angle) * r, _h, sin(_angle) * r))
	else:
		p.global_position = _c.to_global(Vector3(_side, _h, -(_c.radius + 0.45)))
	var to: Vector3 = -_outward()
	p.facing = atan2(-to.x, -to.z)


## Richtung weg vom Stamm bzw. weg von der Wand (waagerecht, in Weltkoordinaten).
func _outward() -> Vector3:
	if _c.mode == Climbable.Mode.WALL:
		return (-_c.global_basis.z * Vector3(1, 0, 1)).normalized()
	return ((player.global_position - _c.global_position) * Vector3(1, 0, 1)).normalized()


func _leave(v: Vector3, lock: float = 0.0) -> void:
	_c.block_regrab(cfg().climb_regrab_time)
	machine.transition_to(&"Air", {"launch_velocity": v, "control_lock": lock})
