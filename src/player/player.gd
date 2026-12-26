class_name Player
extends CharacterBody3D
## Rusty & Pip. Liest Eingaben, bietet Physik-Helfer und leitet jeden Frame an die
## StateMachine weiter. Die eigentliche Bewegungslogik steckt in den States.

@export var movement: MovementConfig
@export var kill_height: float = -20.0

@onready var state_machine: StateMachine = $StateMachine
@onready var visual: Node3D = $Visual
@onready var body: Node3D = $Visual/Body
@onready var dust: CPUParticles3D = $Dust
@onready var ledge_assist: LedgeAssist = $LedgeAssist
@onready var motor: PlayerMotor = $Motor
@onready var combat: PlayerCombat = $Combat
@onready var anim: PlayerAnimator = $Animator
@onready var damage: PlayerDamage = $Damage
@onready var swim: PlayerSwim = $Swim
@onready var pump: PlayerPump = $Pump

var facing: float = 0.0
var move_input: Vector3 = Vector3.ZERO
var coyote_t: float = 0.0
var jump_buffer_t: float = 0.0
var hitstop_t: float = 0.0
var flutter_used: bool = false
var peck_used: bool = false
var takeoff_y: float = 0.0
var peak_y: float = 0.0
var input_locked: bool = false
var camera_follows_air: bool = false  ## true im Flug: Die Kamera hält die Höhe nicht fest, sondern steigt und sinkt mit
var carrying: Node3D = null  ## getragener Gegenstand (Carryable) – solange keine Angriffe
var _spawn: Transform3D
var _locks: Dictionary = {}


func _ready() -> void:
	add_to_group("player")
	floor_max_angle = deg_to_rad(movement.max_floor_angle_deg)
	floor_snap_length = 0.35
	_spawn = global_transform
	facing = rotation.y
	rotation = Vector3.ZERO
	motor.player = self
	combat.player = self
	anim.setup(self)
	damage.player = self
	state_machine.setup(self)


func _physics_process(delta: float) -> void:
	if hitstop_t > 0.0:
		hitstop_t -= delta
		return
	_read_input(delta)
	state_machine.physics_update(delta)
	move_and_slide()
	ledge_assist.try_step_up(self)      # im Sprung und am Boden: Absätze bis 0,4 m hinauf statt hängen bleiben
	if not is_on_floor():
		peak_y = maxf(peak_y, global_position.y)
		coyote_t -= delta
	else:
		coyote_t = movement.coyote_time
	if global_position.y < kill_height:
		damage.fell_out()
	elif Input.is_action_just_pressed("respawn") and not input_locked:
		respawn()


# ------------------------------------------------------------------ Eingabe

func _read_input(delta: float) -> void:
	jump_buffer_t = maxf(0.0, jump_buffer_t - delta)
	if input_locked:
		move_input = Vector3.ZERO
		return
	if Input.is_action_just_pressed("jump"):
		jump_buffer_t = movement.jump_buffer
	var raw: Vector2 = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var rig: CameraRig = get_tree().get_first_node_in_group("camera_rig") as CameraRig
	var yaw: float = rig.get_yaw() if rig else 0.0
	move_input = Vector3(raw.x, 0.0, raw.y).rotated(Vector3.UP, yaw)


func consume_jump() -> bool:
	var had: bool = jump_buffer_t > 0.0
	jump_buffer_t = 0.0
	return had


func held(action: StringName) -> bool:
	return not input_locked and Input.is_action_pressed(action)


func pressed(action: StringName) -> bool:
	if input_locked or not Input.is_action_just_pressed(action) or (carrying and action == &"attack"):
		return false
	# Der Klick, der die Maus einfängt, ist kein Angriff.
	if action == &"attack" and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED \
			and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not Input.is_physical_key_pressed(KEY_J):
		return false
	return true


# ------------------------------------------------------------------ Sprünge & Landung

## Halber Schwerkraft-Schritt im Absprung-Frame (Leapfrog), damit die Sprunghöhe
## exakt den Kennwerten entspricht und nicht vom Frame-Takt abhängt.
func start_jump(vy: float) -> void:
	velocity.y = vy - 0.5 * movement.gravity_up() / Engine.physics_ticks_per_second
	coyote_t = 0.0
	takeoff_y = global_position.y
	peak_y = takeoff_y
	anim.squash(Vector3(0.8, 1.25, 0.8))


func begin_airtime() -> void:
	takeoff_y = global_position.y
	peak_y = takeoff_y


func on_landed() -> void:
	flutter_used = false
	peck_used = false
	anim.squash(Vector3(1.25, 0.75, 1.25))
	if peak_y - global_position.y > 1.5:
		dust.restart()
	EventBus.player_landed.emit(peak_y - takeoff_y)


func ground_state() -> StringName:
	return &"Move" if move_input.length() > movement.stick_deadzone else &"Idle"


func respawn(at: Variant = null) -> void:
	global_transform = _spawn if at == null else at as Transform3D
	velocity = Vector3.ZERO
	reset_physics_interpolation()
	state_machine.transition_to(&"Idle")


## Neuer Rücksetzpunkt (Level-Start, Checkpoint).
func set_checkpoint(xform: Transform3D) -> void:
	_spawn = xform


## Eingabe sperren/freigeben; mehrere Gründe (Ego-Blick, Dialog, Jubel) können gleichzeitig gelten.
func set_locked(reason: StringName, on: bool) -> void:
	if on:
		_locks[reason] = true
	else:
		_locks.erase(reason)
	input_locked = not _locks.is_empty()


func is_locked_by(reason: StringName) -> bool:
	return _locks.has(reason)
