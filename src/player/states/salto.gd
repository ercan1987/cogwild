extends PlayerState
## Salto-Sprung (Ducken + Springen): 5 m hoch, 1,5 m nach vorn, mit Rückwärtssalto des Körpers.
## Ab dem Gipfel geht es im Air-Zustand weiter (Flattern danach möglich).


func enter(_msg: Dictionary) -> void:
	var p: Player = player
	p.start_jump(cfg().salto_velocity())
	p.motor.set_horizontal(p.motor.forward() * cfg().salto_forward_speed())
	p.anim.squash(Vector3(0.7, 1.4, 0.7))


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	p.motor.apply_gravity(delta)
	if p.move_input.length() > 0.1:
		p.motor.air_move(delta, 0.3)
	var t_up: float = c.salto_velocity() / c.gravity_up()
	p.anim.set_body_spin(TAU * clampf(time / t_up, 0.0, 1.0))
	if p.is_on_floor() and p.velocity.y <= 0.0:
		land()
	elif p.velocity.y <= 0.0:
		machine.transition_to(&"Air", {"keep_takeoff": true})
	elif p.pressed(&"crouch"):
		machine.transition_to(&"GroundPound")


func exit() -> void:
	player.anim.set_body_spin(0.0)
