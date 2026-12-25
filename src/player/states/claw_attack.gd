extends PlayerState
## Schlagfolge am Boden (wie bei Donkey Kong): bis zu vier Hiebe, wenn rechtzeitig wieder gedrückt wird – Pranke rechts, Pranke
## links, Tritt, Riesenfaust. Bei jedem Hieb schwillt die schlagende Hand oder der Fuß kurz an. Der erste Hieb ist der Krallenhieb.

const ANIMS: Array[StringName] = [&"Claw", &"ClawL", &"Kick", &"Punch"]
const LIMBS: Array[Array] = [[&"arm_r", &"fore_r", &"hand_r"], [&"arm_l", &"fore_l", &"hand_l"], [&"thigh_r", &"shin_r", &"foot_r"],
		[&"arm_r", &"fore_r", &"hand_r"]]

var _hit: Array[Node] = []
var _step: int = 0
var _queued: bool = false


func enter(_msg: Dictionary) -> void:
	_step = 0
	_begin()


func _begin() -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	time = 0.0
	_queued = false
	_hit.clear()
	if p.move_input.length() > c.stick_deadzone:      # zwischen den Hieben neu ausrichten
		p.motor.face_towards(p.move_input, 1.0, 1000.0)
	p.motor.set_horizontal(p.motor.forward() * c.combo_lunge[_step])
	p.anim.squash(Vector3(1.1, 0.9, 1.1))
	if _step > 0:
		p.anim.play_override(ANIMS[_step], c.combo_durations[_step] + 0.06, 0.04)
	var d: float = c.combo_durations[_step]      # anschwellen erst zum Schlag hin, über das Nachhalten stehen lassen
	p.pump.pump(LIMBS[_step], c.combo_swell[_step], d * (1.0 - c.combo_hit_from) + 0.08, d * (c.combo_hit_from - 0.12))
	if _step == ANIMS.size() - 1:
		EventBus.camera_shake.emit(0.18)


func physics_update(delta: float) -> void:
	var p: Player = player
	var c: MovementConfig = cfg()
	var duration: float = c.combo_durations[_step]
	p.motor.accelerate_to(Vector3.ZERO, c.ground_decel() * 0.6, delta)
	if not p.is_on_floor():
		p.motor.apply_gravity(delta)
	else:
		p.velocity.y = 0.0
	var k: float = clampf(time / duration, 0.0, 1.0)
	if _step == 0:
		p.anim.set_body_spin(0.0, sin(k * PI) * -0.9)
	if k > c.combo_hit_from and k < c.combo_hit_to:
		p.combat.hit_targets(p.global_position + Vector3.UP * 0.8, p.motor.forward(), c.combo_ranges[_step], _hit)
	if k > 0.15 and p.pressed(&"attack"):
		_queued = true
	if _queued and _step < ANIMS.size() - 1 and k >= c.combo_chain_at:
		p.anim.set_body_spin(0.0)
		_step += 1
		_begin()
	elif time >= duration:
		machine.transition_to(&"Air" if not p.is_on_floor() else p.ground_state())


func exit() -> void:
	player.anim.set_body_spin(0.0)
