extends PlayerState
## Fliegen (Fähigkeit "flight"): Odette steigt aus dem Rucksack, packt Marlos Hände mit den Krallen und trägt ihn.
## Springen halten = steigen im Takt ihrer Flügelschläge, loslassen = langsam sinken, Stick = lenken. Eine Höhengrenze gibt es nicht.
## Ducken = loslassen und stampfen, Angriff = loslassen und picken; am Boden und im Wasser endet der Flug von selbst.

var _beat_before: float = 0.0


func enter(_msg: Dictionary) -> void:
	var p: Player = player
	p.flutter_used = true
	p.jump_buffer_t = 0.0
	p.camera_follows_air = true
	p.anim.squash(Vector3(0.9, 1.15, 0.9))
	_beat_before = 0.0


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var beat: float = sin(time * TAU * c.flight_flap_rate)      # > 0: Abschlag
	if beat > 0.0 and _beat_before <= 0.0:
		EventBus.sfx_requested.emit("flap")
	_beat_before = beat
	var want: float = -c.flight_sink_speed * (1.0 - 0.5 * c.flight_flap_kick * beat)
	if p.held(&"jump"):
		want = c.flight_climb_speed * (1.0 + c.flight_flap_kick * beat)
	if p.velocity.y > want and p.velocity.y > 0.0:              # Schwung aus dem Sprung klingt von selbst aus
		p.velocity.y -= c.gravity_up() * delta
	else:
		p.velocity.y = move_toward(p.velocity.y, want, c.flight_vertical_accel * delta)
	p.motor.accelerate_to(p.move_input * c.flight_speed, c.flight_accel, delta)
	p.motor.face_towards(p.move_input, delta, c.flight_turn_rate)
	p.motor.apply_updraft(delta)
	var ahead: float = clampf(p.motor.horizontal_velocity().dot(p.motor.forward()) / c.flight_speed, -1.0, 1.0)
	p.anim.set_body_spin(-deg_to_rad(c.flight_lean_deg) * ahead)
	if p.is_on_floor() and p.velocity.y <= 0.0:
		p.begin_airtime()                                       # sanft abgesetzt: keine harte Landung
		land()
	elif p.pressed(&"crouch"):
		machine.transition_to(&"GroundPound")
	elif p.pressed(&"attack") and not p.peck_used:
		machine.transition_to(&"AirPeck")
	elif c.flight_time_limit > 0.0 and time >= c.flight_time_limit:
		machine.transition_to(&"Air", {"keep_takeoff": true})


func exit() -> void:
	player.camera_follows_air = false
	player.anim.set_body_spin(0.0)
