class_name PipSolo
extends CharacterBody3D
## Pip allein: kleiner Spatz, passt durch Röhren, in die Rusty nicht hineinkommt. Laufen, Hüpfen,
## Gleiten (Sprung halten). Mit "Neustart" (R) oder am Röhren-Ausgang fliegt Pip zurück zu Rusty.

@export var config: PipConfig

@onready var visual: Node3D = $Visual

var _rusty: Player


func _ready() -> void:
	add_to_group(&"pip_solo")
	_set_active(false)


## Von einer PipTube aus losschicken.
func start(at: Transform3D, rusty: Player) -> void:
	_rusty = rusty
	global_transform = at
	velocity = Vector3.ZERO
	reset_physics_interpolation()
	_set_active(true)
	rusty.set_locked(&"pip_solo", true)
	EventBus.camera_focus_changed.emit(self)
	EventBus.pip_solo_changed.emit(true)
	EventBus.hud_message.emit("pip_solo_start")


func finish() -> void:
	if not is_in_group(&"pip_active"):
		return
	_set_active(false)
	if _rusty:
		_rusty.set_locked(&"pip_solo", false)
	EventBus.camera_focus_changed.emit(null)
	EventBus.pip_solo_changed.emit(false)


func _set_active(on: bool) -> void:
	visible = on
	set_physics_process(on)
	if on:
		add_to_group(&"pip_active")
	else:
		remove_from_group(&"pip_active")
	($CollisionShape3D as CollisionShape3D).set_deferred(&"disabled", not on)


func _physics_process(delta: float) -> void:
	if Input.is_action_just_pressed(&"respawn") or global_position.y < -30.0:
		finish()
		return
	var raw: Vector2 = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var rig: CameraRig = get_tree().get_first_node_in_group(&"camera_rig") as CameraRig
	var dir: Vector3 = Vector3(raw.x, 0.0, raw.y).rotated(Vector3.UP, rig.get_yaw() if rig else 0.0)
	var goal: Vector3 = dir * config.walk_speed
	var k: float = 1.0 - exp(-delta / maxf(0.01, config.accel_time) * 3.0)
	velocity.x = lerpf(velocity.x, goal.x, k)
	velocity.z = lerpf(velocity.z, goal.z, k)
	if is_on_floor():
		if Input.is_action_just_pressed(&"jump"):
			velocity.y = config.jump_velocity()
	else:
		velocity.y -= config.gravity() * delta
		var cap: float = config.glide_fall_speed if Input.is_action_pressed(&"jump") and velocity.y < 0.0 else config.max_fall_speed
		velocity.y = maxf(velocity.y, -cap)
	move_and_slide()
	if dir.length() > 0.1:
		visual.rotation.y = lerp_angle(visual.rotation.y, atan2(-dir.x, -dir.z), 1.0 - exp(-config.turn_speed * delta))
