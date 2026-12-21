extends PlayerState
## Stehen. Bremst ab, duckt sich bei gedrückter Ducken-Taste.


func enter(_msg: Dictionary) -> void:
	player.flutter_used = false
	player.peck_used = false


func physics_update(delta: float) -> void:
	var p: Player = player
	p.velocity.y = 0.0
	p.motor.accelerate_to(Vector3.ZERO, cfg().ground_decel(), delta)
	if p.held(&"crouch"):
		p.anim.squash(Vector3(1.15, 0.75, 1.15))
	if ground_actions():
		return
	if p.move_input.length() > cfg().stick_deadzone:
		machine.transition_to(&"Move")
