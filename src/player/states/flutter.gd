extends PlayerState
## Flattern: Pip schlägt mit den Blechflügeln. Erst kurzes Steigen, dann langsames Sinken.
## Einmal pro Sprung, endet beim Loslassen oder nach der vollen Dauer.


func enter(_msg: Dictionary) -> void:
	player.pump.pump([&"od_body"], cfg().odette_flutter_scale, cfg().flutter_duration)      # Odette kommt groß zum Vorschein
	player.flutter_used = true
	player.anim.squash(Vector3(1.15, 0.9, 1.15))


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	if time < c.flutter_rise_time:
		p.velocity.y = c.flutter_rise_speed()
	else:
		if p.velocity.y > 0.0:
			p.velocity.y = 0.0
		p.velocity.y = move_toward(p.velocity.y, -c.flutter_sink_speed, c.gravity_up() * delta)
	p.motor.air_move(delta)
	p.motor.apply_updraft(delta)
	p.anim.set_body_spin(0.0, sin(time * 40.0) * 0.08)
	if p.is_on_floor() and p.velocity.y <= 0.0:
		land()
	elif p.pressed(&"crouch"):
		machine.transition_to(&"GroundPound")
	elif (time >= c.flutter_duration and p.velocity.y <= 0.0) or not p.held(&"jump"):
		machine.transition_to(&"Air", {"keep_takeoff": true})


func exit() -> void:
	player.anim.set_body_spin(0.0)
