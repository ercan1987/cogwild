extends PlayerState
## Picken in der Luft: Pip pickt nach vorn und unten, kurzer Luftstopp (verlängert Sprünge leicht).
## Einmal pro Sprung.

var _hit: Array[Node] = []


func enter(_msg: Dictionary) -> void:
	player.pump.pump([&"od_body"], cfg().odette_peck_scale, cfg().peck_duration + 0.25)      # Odette kommt groß zum Vorschein
	_hit.clear()
	player.peck_used = true
	player.velocity.y = 0.0


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	p.velocity.y = 0.0
	p.motor.set_horizontal(p.motor.horizontal_velocity().move_toward(Vector3.ZERO, 8.0 * delta))
	p.anim.set_body_spin(0.5 + sin(time * 45.0) * 0.15)
	var dir: Vector3 = (p.motor.forward() + Vector3.DOWN * 0.7).normalized()
	p.combat.hit_targets(p.global_position + Vector3.UP * 0.6, dir, c.peck_range, _hit)
	if p.is_on_floor():
		land()
	elif time >= c.peck_duration:
		machine.transition_to(&"Air", {"keep_takeoff": true})


func exit() -> void:
	player.anim.set_body_spin(0.0)
