extends PlayerState
## Getroffen: Rusty wird zurückgeworfen und hat kurz keine Kontrolle.

@export var min_time: float = 0.45


func enter(msg: Dictionary) -> void:
	var push: Vector3 = msg.get("push", Vector3.UP * 5.0)
	player.velocity = push
	player.flutter_used = true
	player.anim.squash(Vector3(1.3, 0.7, 1.3))
	EventBus.camera_shake.emit(0.15)


func physics_update(delta: float) -> void:
	var p: Player = player
	p.motor.apply_gravity(delta)
	var h: Vector3 = p.motor.horizontal_velocity()
	p.motor.set_horizontal(h.move_toward(Vector3.ZERO, 6.0 * delta))
	if time >= min_time and p.is_on_floor():
		p.on_landed()
		machine.transition_to(p.ground_state())
