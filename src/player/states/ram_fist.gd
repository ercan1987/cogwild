extends PlayerState
## Ramm-Faust (Brunos Upgrade, Ducken + Angriff): kurzer Ausfallschritt, dann ein wuchtiger Stoß.
## Sprengt Felsen, gräbt an Buddel-Stellen und dreht schwere Kurbeln (Ziele prüfen den Typ "ram").

var _hit: Array[Node] = []
var _done: bool = false


func enter(_msg: Dictionary) -> void:
	_hit.clear()
	_done = false
	player.anim.squash(Vector3(1.15, 0.85, 1.15))


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	if time < c.ram_hit_time:
		p.motor.set_horizontal(p.motor.forward() * c.ram_lunge_speed)
	else:
		p.motor.accelerate_to(Vector3.ZERO, c.ground_decel() * 1.5, delta)
	if p.is_on_floor():
		p.velocity.y = 0.0
	else:
		p.motor.apply_gravity(delta)
	if not _done and time >= c.ram_hit_time:
		_done = true
		p.anim.squash(Vector3(0.85, 1.1, 1.3))
		var n: int = p.combat.hit_targets(p.global_position + Vector3.UP * 0.7, p.motor.forward(), c.ram_range, _hit)
		EventBus.camera_shake.emit(0.2 if n > 0 else 0.08)
	if time >= c.ram_duration:
		machine.transition_to(&"Air" if not p.is_on_floor() else p.ground_state())
