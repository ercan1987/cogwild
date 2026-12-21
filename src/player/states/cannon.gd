extends PlayerState
## In der Fass-Kanone: Rusty ist versteckt im Fass, Springen (oder der Selbstauslöser) feuert ihn ab.

var _cannon: BarrelCannon


func enter(msg: Dictionary) -> void:
	_cannon = msg.cannon
	player.velocity = Vector3.ZERO
	player.body.visible = false
	player.flutter_used = false
	player.jump_buffer_t = 0.0


func physics_update(_delta: float) -> void:
	var p: Player = player
	p.global_position = _cannon.muzzle() - Vector3.UP * 0.8
	p.velocity = Vector3.ZERO
	var fire: bool = p.consume_jump() or (_cannon.auto_fire and time >= _cannon.delay)
	if fire and time > 0.15:
		var v: Vector3 = _cannon.launch_velocity(cfg().gravity_up())
		_cannon.fired()
		EventBus.camera_shake.emit(0.15)
		p.facing = atan2(-v.x, -v.z)
		machine.transition_to(&"Air", {"launch_velocity": v, "control_lock": _cannon.flight_time * 0.85})


func exit() -> void:
	player.body.visible = true
