extends PlayerState
## Unterwasser-Torpedo: kurzer, schneller Stoß nach vorn (mit Springen/Ducken schräg nach oben/unten).
## Öffnet Unterwasser-Truhen und besiegt Wassergegner (Ziele prüfen den Angriffstyp "torpedo").

var _dir: Vector3 = Vector3.FORWARD
var _hit: Array[Node] = []


func enter(_msg: Dictionary) -> void:
	var p: Player = player
	_hit.clear()
	_dir = p.move_input.normalized() if p.move_input.length() > 0.2 else p.motor.forward()
	if p.held(&"jump"):
		_dir = (_dir + Vector3.UP * 0.7).normalized()
	elif p.held(&"crouch"):
		_dir = (_dir + Vector3.DOWN * 0.7).normalized()
	p.facing = atan2(-_dir.x, -_dir.z)
	p.anim.squash(Vector3(0.8, 0.8, 1.4))


func physics_update(_delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	p.velocity = _dir * c.torpedo_speed
	p.anim.set_body_spin(asin(clampf(_dir.y, -1.0, 1.0)) - deg_to_rad(c.torpedo_pitch_deg), 0.0, time * c.torpedo_spin)   # Kopf voran, wie ein Bohrer
	p.combat.hit_targets(p.global_position + Vector3.UP * 0.6, _dir, 1.3, _hit)
	if time >= c.torpedo_duration or p.swim.water == null:
		p.velocity *= 0.3
		machine.transition_to(&"Dive")


func exit() -> void:
	player.anim.set_body_spin(0.0)
