extends PlayerState
## Schwimmen an der Oberfläche: paddeln, Sprung aus dem Wasser, Ducken/Angriff = abtauchen.


func enter(_msg: Dictionary) -> void:
	player.flutter_used = false
	player.peck_used = false
	player.velocity.y *= 0.3
	player.anim.set_body_spin(0.0)


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var swim: PlayerSwim = p.swim
	if swim.water == null:
		machine.transition_to(&"Air", {})
		return
	# Auftrieb: weich auf Schwimmhöhe halten
	var goal_y: float = swim.water.surface_y() - c.swim_float_depth
	p.velocity.y = clampf((goal_y - p.global_position.y) * 6.0, -6.0, 4.0)
	p.motor.accelerate_to(p.move_input * c.swim_speed, c.swim_speed * 3.0, delta)
	p.motor.face_towards(p.move_input, delta)
	if p.consume_jump():
		p.velocity.y = c.swim_jump_out
		p.begin_airtime()
		machine.transition_to(&"Air", {"keep_takeoff": true})
	elif p.pressed(&"crouch") or p.pressed(&"attack"):
		machine.transition_to(&"Dive")
	elif p.is_on_floor() and swim.depth() < c.swim_depth - 0.15:
		machine.transition_to(p.ground_state())
