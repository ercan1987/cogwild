extends PlayerState
## Fliegen (Fähigkeit "flight"): Odette steigt aus dem Rucksack, packt Marlos Hände mit den Krallen und trägt ihn.
## Springen halten = steigen im Takt ihrer Flügelschläge, loslassen = gleitend sinken, Stick = lenken. Eine Höhengrenze gibt es nicht.
## Ducken = loslassen und stampfen, Angriff = loslassen und picken; am Boden setzt sie ihn ab, im Wasser endet der Flug von selbst.
## Marlo pendelt unter ihr: in Kurven nach außen, beim Vorwärtsfliegen nach hinten (Drehpunkt ist Odette, nicht seine Füße).

const PACK_WOBBLE: String = "SchwingRucksack"

var _lift_before: float = 0.0
var _tilt: Vector2 = Vector2.ZERO          # x = Vorlage, y = Schräglage (Bogenmaß)
var _facing_before: float = 0.0
var _rest: Transform3D = Transform3D.IDENTITY
var _info: LevelInfo
var _warned: float = -99.0


func enter(_msg: Dictionary) -> void:
	var p: Player = player
	p.flutter_used = true
	_info = get_tree().get_first_node_in_group(&"level_info") as LevelInfo
	p.jump_buffer_t = 0.0
	p.camera_follows_air = true
	p.anim.squash(Vector3(0.9, 1.15, 0.9))
	p.anim.set_wobble(PACK_WOBBLE, false)
	_rest = p.body.transform
	_tilt = Vector2.ZERO
	_facing_before = p.facing
	_lift_before = 0.0
	EventBus.flight_flap.emit(p.global_position, true)


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var lift: float = _lift(c)
	if lift > 0.0 and _lift_before <= 0.0:                      # ein Abschlag beginnt
		EventBus.sfx_requested.emit("flap")
		EventBus.flight_flap.emit(p.global_position, false)
	_lift_before = lift
	var want: float = -c.flight_sink_speed
	if p.held(&"jump"):
		want = c.flight_climb_speed * (1.0 + c.flight_flap_kick * lift)
	var go: Vector3 = p.move_input * c.flight_speed
	if _info:
		go = _fence(go, c)
		if _info.flight_ceiling > 0.0 and p.global_position.y > _info.flight_ceiling:
			want = -c.flight_sink_speed
			_warn()
	if p.velocity.y > want and p.velocity.y > 0.0:              # Schwung aus dem Sprung klingt von selbst aus
		p.velocity.y -= c.gravity_up() * delta
	else:
		p.velocity.y = move_toward(p.velocity.y, want, c.flight_vertical_accel * delta)
	p.motor.accelerate_to(go, c.flight_accel, delta)
	p.motor.face_towards(p.move_input, delta, c.flight_turn_rate)
	p.motor.apply_updraft(delta)
	_swing(delta, c)
	if p.is_on_floor() and p.velocity.y <= 0.0:
		p.begin_airtime()                                       # sanft abgesetzt: keine harte Landung
		land()
		p.anim.play_soft(&"FlyLand", 0.08)
	elif p.pressed(&"crouch"):
		machine.transition_to(&"GroundPound")
	elif p.pressed(&"attack") and not p.peck_used:
		machine.transition_to(&"AirPeck")
	elif c.flight_time_limit > 0.0 and time >= c.flight_time_limit:
		machine.transition_to(&"Air", {"keep_takeoff": true})


## Hub aus der laufenden Animation (-1..1): In "Fly" schlägt Odette zwischen Bild 3 und 9 ab; beim Zupacken und Gleiten hebt nichts.
func _lift(c: MovementConfig) -> float:
	if player.anim.current() != &"Fly":
		return 0.0
	return sin(TAU * (player.anim.clip_time() * c.flight_flap_rate - 0.25))


func _swing(delta: float, c: MovementConfig) -> void:
	var p: Player = player
	var flat: Vector3 = p.motor.horizontal_velocity()
	var turn: float = angle_difference(_facing_before, p.facing) / maxf(delta, 0.0001)
	_facing_before = p.facing
	var want: Vector2 = Vector2(-deg_to_rad(c.flight_lean_deg) * clampf(flat.dot(p.motor.forward()) / c.flight_speed, -1.0, 1.0),
		deg_to_rad(c.flight_bank_deg) * clampf(turn * flat.length() * c.flight_bank_per_turn, -1.0, 1.0))
	_tilt = _tilt.lerp(want, 1.0 - exp(-delta * c.flight_tilt_follow))
	var turned: Basis = Basis(Vector3.RIGHT, _tilt.x) * Basis(Vector3.BACK, _tilt.y)
	var pivot: Vector3 = Vector3(0.0, c.flight_pivot_height, 0.0)
	p.body.transform = Transform3D(turned, _rest.origin + pivot - turned * pivot)


## Weltrand: Draußen trägt der Wind nicht. Was vom Lenken nach außen zeigt, fällt weg, und der Wind schiebt zurück zur Mitte.
func _fence(go: Vector3, c: MovementConfig) -> Vector3:
	var at: Vector3 = Vector3(player.global_position.x, 0.0, player.global_position.z)
	var over: float = at.length() - _info.flight_radius
	if _info.flight_radius <= 0.0 or over <= 0.0:
		return go
	var out: Vector3 = at.normalized()
	_warn()
	return go - out * maxf(go.dot(out), 0.0) - out * c.flight_speed * clampf(over / 10.0, 0.0, 1.0)


func _warn() -> void:
	if Time.get_ticks_msec() * 0.001 - _warned > 8.0:
		_warned = Time.get_ticks_msec() * 0.001
		EventBus.hud_message.emit("flight_edge")


func exit() -> void:
	var p: Player = player
	p.camera_follows_air = false
	p.body.transform = _rest
	p.anim.set_wobble(PACK_WOBBLE, true)
