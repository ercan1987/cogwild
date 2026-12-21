extends PlayerState
## Krallenhieb am Boden: kurzer Schlag nach vorn, Treffer mit Hitstop.

var _hit: Array[Node] = []


func enter(_msg: Dictionary) -> void:
	_hit.clear()
	player.anim.squash(Vector3(1.1, 0.9, 1.1))


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	p.motor.accelerate_to(Vector3.ZERO, c.ground_decel(), delta)
	if not p.is_on_floor():
		p.motor.apply_gravity(delta)
	else:
		p.velocity.y = 0.0
	var k: float = clampf(time / c.claw_duration, 0.0, 1.0)
	p.anim.set_body_spin(0.0, sin(k * PI) * -0.9)
	if k > 0.15 and k < 0.75:
		p.combat.hit_targets(p.global_position + Vector3.UP * 0.8, p.motor.forward(), c.claw_range, _hit)
	if time >= c.claw_duration:
		machine.transition_to(&"Air" if not p.is_on_floor() else p.ground_state())


func exit() -> void:
	player.anim.set_body_spin(0.0)
