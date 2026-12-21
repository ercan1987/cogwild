class_name PlayerMotor
extends Node
## Physik-Helfer des Spielers: horizontale Bewegung, Schwerkraft, Luftsteuerung, Blickrichtung.

var player: Player


func cfg() -> MovementConfig:
	return player.movement


func horizontal_velocity() -> Vector3:
	return Vector3(player.velocity.x, 0.0, player.velocity.z)


func set_horizontal(v: Vector3) -> void:
	player.velocity.x = v.x
	player.velocity.z = v.z


func accelerate_to(target: Vector3, rate: float, delta: float) -> void:
	set_horizontal(horizontal_velocity().move_toward(target, rate * delta))


## Schwerkraft mit schnellerem Fallen und weichem Apex-Hang.
func apply_gravity(delta: float) -> void:
	var c: MovementConfig = cfg()
	var vy: float = player.velocity.y
	var g: float = c.gravity_up() if vy > 0.0 else c.gravity_down()
	if absf(vy) < c.apex_threshold:
		g = c.gravity_up() * c.apex_gravity_factor
	player.velocity.y = maxf(vy - g * delta, -c.max_fall_speed)


## Luftsteuerung: über Laufgeschwindigkeit wird Schwung erhalten (z. B. aus der Rolle).
func air_move(delta: float, control: float = -1.0) -> void:
	var c: MovementConfig = cfg()
	var amount: float = c.air_control if control < 0.0 else control
	var hv: Vector3 = horizontal_velocity()
	var target: Vector3 = player.move_input * c.run_speed
	if hv.length() > c.run_speed + 0.1:
		var steered: Vector3 = hv
		if target.length() > 0.1:
			steered = hv.slerp(target.normalized() * hv.length(), clampf(amount * delta * 2.0, 0.0, 1.0))
		set_horizontal(steered.move_toward(steered.normalized() * c.run_speed, 3.0 * delta))
	elif target.length() > 0.1:
		accelerate_to(target, c.ground_accel() * amount, delta)
	else:
		accelerate_to(Vector3.ZERO, c.air_drag, delta)
	face_towards(player.move_input, delta, c.turn_rate * 0.5)


func face_towards(dir: Vector3, delta: float, rate: float = -1.0) -> void:
	if dir.length() < 0.1:
		return
	var r: float = cfg().turn_rate if rate < 0.0 else rate
	player.facing = lerp_angle(player.facing, atan2(-dir.x, -dir.z), 1.0 - exp(-delta * r))


func forward() -> Vector3:
	return Vector3(-sin(player.facing), 0.0, -cos(player.facing))
