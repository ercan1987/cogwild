extends PlayerState
## In der Luft: Sprung (mit variablem Jump-Cut), Fallen, Coyote-Sprung.
## Von hier aus: Flattern oder Fliegen, Picken, Bohrer-Stampfer, Landung.
## msg: {"jump": true} startet einen Sprung, {"launch": v} einen Spring-Pad-Start mit v m/s,
## {"launch_velocity": Vector3, "control_lock": s} einen freien Flug (Fass-Kanone, Seil-Absprung),
## {"keep_takeoff": true} setzt die Messung fort.

var _jumping: bool = false
var _cut_done: bool = true
var _flutter_requested: bool = false


func enter(msg: Dictionary) -> void:
	_flutter_requested = false
	_jumping = msg.get("jump", false) or msg.has("launch") or msg.has("launch_velocity")
	_cut_done = not msg.get("jump", false)  # Spring-Pad-Starts lassen sich nicht abkürzen
	if msg.has("launch_velocity"):
		player.begin_airtime()
		player.velocity = msg.launch_velocity
		player.motor.control_lock_t = msg.get("control_lock", 0.0)
	elif msg.has("launch"):
		player.start_jump(msg.launch)
	elif _jumping:
		player.start_jump(cfg().jump_velocity())
	elif not msg.get("keep_takeoff", false):
		player.begin_airtime()


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	# Coyote-Sprung kurz nach Verlassen einer Kante
	if not _jumping and p.coyote_t > 0.0 and p.consume_jump():
		enter({"jump": true})
		return
	# Variabler Sprung: Loslassen vor dem Gipfel kürzt ab (nach Mindest-Haltezeit)
	if _jumping and not _cut_done and p.velocity.y > 0.0 and time >= c.min_jump_hold and not p.held(&"jump"):
		p.velocity.y *= c.jump_cut_factor
		_cut_done = true
	if _jumping and p.velocity.y <= 0.0:
		_cut_done = true
	if p.motor.control_lock_t > 0.0:  # freier Flug: gleichmäßige Schwerkraft, damit Bögen genau treffen
		p.motor.control_lock_t -= delta
		p.velocity.y -= c.gravity_up() * delta
	else:
		p.motor.apply_gravity(delta)
		p.motor.air_move(delta)
		p.motor.apply_updraft(delta)
	if p.is_on_floor() and p.velocity.y <= 0.0:
		land()
		return
	if p.pressed(&"crouch"):
		machine.transition_to(&"GroundPound")
		return
	if p.pressed(&"attack") and not p.peck_used:
		machine.transition_to(&"AirPeck")
		return
	_check_flutter()


## Flattern: erneut Springen drücken und halten. Es beginnt, sobald der Aufstieg
## langsamer ist als das Flatter-Steigen, damit es den Sprung nie abbremst.
## Ist die Fähigkeit "flight" freigeschaltet, beginnt stattdessen sofort der Flug (Zustand Flight).
func _check_flutter() -> void:
	var p: Player = player
	if GameState.has_ability(&"flight"):                # mit Flug-Fähigkeit trägt Odette ihn, statt nur zu flattern – beliebig oft
		if p.consume_jump():
			machine.transition_to(&"Flight")
		return
	if p.flutter_used:
		return
	if p.consume_jump():
		_flutter_requested = true
	if _flutter_requested and not p.held(&"jump"):
		_flutter_requested = false
	if _flutter_requested and p.velocity.y <= cfg().flutter_rise_speed():
		machine.transition_to(&"Flutter")
