extends PlayerState
## Rolle beim Rennen: 0,6 s mit 11 m/s, trifft unterwegs, jederzeit per Sprung abbrechbar
## (der Schwung wird in den Sprung mitgenommen).

var _dir: Vector3 = Vector3.FORWARD
var _hit: Array[Node] = []


func enter(_msg: Dictionary) -> void:
	var p: Player = player
	_hit.clear()
	_dir = p.move_input.normalized() if p.move_input.length() > 0.2 else p.motor.forward()
	p.facing = atan2(-_dir.x, -_dir.z)


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	if p.move_input.length() > 0.2:
		_dir = _dir.slerp(p.move_input.normalized(), clampf(delta * 2.5, 0.0, 1.0))
		p.facing = atan2(-_dir.x, -_dir.z)
	p.motor.set_horizontal(_dir * c.roll_speed)
	if p.is_on_floor():
		p.velocity.y = 0.0
	else:
		p.motor.apply_gravity(delta)
	p.anim.set_body_spin(-time * 18.0)
	p.combat.hit_targets(p.global_position + Vector3.UP * 0.5, _dir, 1.2, _hit)
	if p.consume_jump() and (p.is_on_floor() or p.coyote_t > 0.0):
		machine.transition_to(&"Air", {"jump": true})
	elif not p.is_on_floor() and p.coyote_t <= 0.0:
		machine.transition_to(&"Air", {})
	elif time >= c.roll_duration:
		machine.transition_to(p.ground_state())


func exit() -> void:
	player.anim.set_body_spin(0.0)
