extends PlayerState
## Laufen von Schleichen bis Rennen, inklusive Wende-Rutscher bei scharfen Richtungswechseln.

var _skid_t: float = 0.0


func enter(_msg: Dictionary) -> void:
	_skid_t = 0.0
	player.flutter_used = false
	player.peck_used = false


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	p.velocity.y = 0.0
	var hv: Vector3 = p.motor.horizontal_velocity()
	var amount: float = p.move_input.length()
	if _skid_t > 0.0:
		_skid_t -= delta
		p.motor.accelerate_to(Vector3.ZERO, c.ground_decel() * 1.5, delta)
		if _skid_t <= 0.0:
			p.motor.face_towards(p.move_input, 1.0, 1000.0)
			if amount > c.stick_deadzone:      # sofortiger Antritt in die neue Richtung
				p.motor.set_horizontal(p.move_input.normalized() * c.speed_for_input(amount) * c.skid_push)
	else:
		if _should_skid(hv, amount):
			_skid_t = c.skid_time
			p.dust.restart()
			p.anim.squash(Vector3(1.2, 0.85, 1.2))
			p.anim.play_override(&"Skid", c.skid_time, 0.05)
		else:
			var speed: float = c.speed_for_input(amount)
			if p.held(&"crouch"):
				speed = minf(speed, c.sneak_speed)
			var target: Vector3 = p.move_input.normalized() * speed
			var rate: float = c.ground_accel() if target.length() >= hv.length() else c.ground_decel()
			p.motor.steer_to(target, rate, delta)
			p.motor.face_towards(p.move_input, delta)
	if ground_actions():
		return
	if amount <= c.stick_deadzone and p.motor.horizontal_velocity().length() < 0.5:
		machine.transition_to(&"Idle")


func _should_skid(hv: Vector3, amount: float) -> bool:
	var c: MovementConfig = cfg()
	if hv.length() < c.skid_min_speed or amount < 0.5:
		return false
	return rad_to_deg(hv.angle_to(player.move_input)) > c.skid_angle_deg
