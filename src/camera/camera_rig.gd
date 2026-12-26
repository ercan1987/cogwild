class_name CameraRig
extends Node3D
## Third-Person-Kamera im Stil der N64-Klassiker:
## Höhe bleibt während Sprüngen eingefroren, Look-Ahead, Q/E in 45°-Schritten,
## freie Maus/Stick-Drehung, sanftes Mitdrehen, Kamerazonen, Ego-Blick.

@export var config: CameraConfig
@export var target_path: NodePath

@onready var arm: SpringArm3D = $SpringArm3D
@onready var cam: Camera3D = $SpringArm3D/Camera3D
@onready var fader: OccluderFader = $OccluderFader

var target: Player
var yaw: float = 0.0
var yaw_goal: float = 0.0
var pitch: float = 0.0
var anchor_y: float = 0.0
var first_person: bool = false
var _xz: Vector3 = Vector3.ZERO
var _look: Vector3 = Vector3.ZERO
var _manual_t: float = 99.0
var _zones: Array[CameraZone] = []
var _zone_last: CameraZone
var _zone_w: float = 0.0
var _shake: float = 0.0
var _flight_w: float = 0.0
var focus: Node3D = null  ## vorübergehendes Ziel (Pip allein); null = Rusty


func _ready() -> void:
	add_to_group("camera_rig")
	target = get_node(target_path) as Player
	fader.rig = self
	var sphere: SphereShape3D = SphereShape3D.new()
	sphere.radius = config.collision_radius
	arm.shape = sphere
	arm.margin = config.spring_margin
	arm.collision_mask = 1
	arm.add_excluded_object(target.get_rid())
	cam.fov = config.fov
	pitch = config.pitch_deg
	yaw = target.facing
	yaw_goal = yaw
	anchor_y = target.global_position.y
	_xz = target.global_position
	EventBus.camera_zone_entered.connect(func(z: Node) -> void: _zones.append(z as CameraZone))
	EventBus.camera_zone_exited.connect(func(z: Node) -> void: _zones.erase(z as CameraZone))
	EventBus.camera_shake.connect(func(s: float) -> void: _shake = maxf(_shake, s))
	EventBus.camera_focus_changed.connect(func(n: Node3D) -> void: focus = n)
	EventBus.camera_drag.connect(func(d: Vector2) -> void: _turn(d.x, d.y))
	add_child(CameraShowcase.new())


func get_yaw() -> float:
	return yaw

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event.is_action_pressed(&"ui_cancel"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var m: InputEventMouseMotion = event as InputEventMouseMotion
		_turn(-m.relative.x * config.mouse_sensitivity, m.relative.y * config.mouse_sensitivity)
	elif event.is_action_pressed(&"camera_snap_left") or event.is_action_pressed(&"camera_snap_right"):
		yaw_goal += deg_to_rad(config.snap_step_deg) * (1.0 if event.is_action_pressed(&"camera_snap_left") else -1.0)
		_manual_t = 0.0
	elif event.is_action_pressed(&"first_person"):
		first_person = not first_person
		EventBus.first_person_toggled.emit(first_person)


func _turn(yaw_deg: float, pitch_deg: float) -> void:
	yaw_goal += deg_to_rad(yaw_deg)
	yaw = yaw_goal
	pitch = clampf(pitch + pitch_deg, config.pitch_min_deg, config.pitch_max_deg)
	_manual_t = 0.0


func _physics_process(delta: float) -> void:
	var stick: Vector2 = Input.get_vector(&"camera_look_left", &"camera_look_right", &"camera_look_up", &"camera_look_down")
	if stick.length() > 0.1:
		_turn(-stick.x * config.stick_speed_deg * delta, stick.y * config.stick_speed_deg * 0.6 * delta)
	_manual_t += delta
	_update_anchor(delta)
	_auto_follow(delta)
	yaw = lerp_angle(yaw, yaw_goal, 1.0 - exp(-delta * config.snap_speed))
	_apply(delta)


## Höhe halten: in der Luft eingefroren, mit Sicherheits-Clamp nach oben/unten.
func _update_anchor(delta: float) -> void:
	if focus:
		anchor_y = lerpf(anchor_y, focus.global_position.y, 1.0 - exp(-delta * config.land_follow_speed))
		_xz = _xz.lerp(focus.global_position, 1.0 - exp(-delta * config.follow_xz_speed))
		return
	var ty: float = target.global_position.y
	if target.is_on_floor() or target.swim.in_water_state() or target.camera_follows_air:  # im Wasser und im Flug folgt die Höhe immer
		anchor_y = lerpf(anchor_y, ty, 1.0 - exp(-delta * config.land_follow_speed))
	elif ty > anchor_y + config.freeze_up_limit:
		anchor_y = lerpf(anchor_y, ty - config.freeze_up_limit, 1.0 - exp(-delta * config.clamp_follow_speed))
	elif ty < anchor_y - config.freeze_down_limit:
		anchor_y = lerpf(anchor_y, ty + config.freeze_down_limit, 1.0 - exp(-delta * config.clamp_follow_speed))
	var hv: Vector3 = target.motor.horizontal_velocity()
	var want: Vector3 = hv.normalized() * config.look_ahead * clampf(hv.length() / target.movement.run_speed, 0.0, 1.0)
	_look = _look.lerp(want, 1.0 - exp(-delta * config.look_ahead_smoothing))
	var goal: Vector3 = target.global_position + _look
	_xz = _xz.lerp(goal, 1.0 - exp(-delta * config.follow_xz_speed))


## Sanftes Mitdrehen hinter die Laufrichtung, höchstens 60°/s, nicht beim Laufen auf die Kamera zu.
func _auto_follow(delta: float) -> void:
	var hv: Vector3 = target.motor.horizontal_velocity()
	if focus or _manual_t < config.auto_follow_delay or hv.length() < config.auto_follow_min_speed or first_person:
		return
	var behind: float = atan2(-hv.x, -hv.z)
	var diff: float = angle_difference(yaw_goal, behind)
	if absf(diff) > deg_to_rad(135.0):
		return
	var gain: float = smoothstep(config.auto_follow_delay, config.auto_follow_delay + config.auto_follow_ease, _manual_t) * clampf(absf(diff) / deg_to_rad(40.0), 0.15, 1.0)
	var step: float = deg_to_rad(config.auto_follow_max_deg) * delta * gain      # setzt weich ein und läuft weich aus
	yaw_goal += clampf(diff, -step, step)


func _apply(delta: float) -> void:
	var zone: CameraZone = _zones.back() if not _zones.is_empty() else null
	if zone:
		_zone_last = zone
	_zone_w = move_toward(_zone_w, 1.0 if zone else 0.0, delta * config.zone_blend_speed)
	var y: float = yaw
	var p: float = pitch
	var d: float = config.focus_distance if focus else config.distance
	_flight_w = move_toward(_flight_w, 1.0 if target.camera_follows_air else 0.0, delta * 2.0)
	if not focus:
		d += config.flight_extra_distance * smoothstep(0.0, 1.0, _flight_w)
		p += config.flight_extra_pitch_deg * smoothstep(0.0, 1.0, _flight_w)
	if _zone_last and _zone_w > 0.0:
		var k: float = smoothstep(0.0, 1.0, _zone_w)
		if _zone_last.use_yaw:
			y = lerp_angle(yaw, deg_to_rad(_zone_last.yaw_deg), k)
		p = lerpf(pitch, _zone_last.pitch_deg, k)
		d = lerpf(d, _zone_last.distance, k)
	_shake = maxf(0.0, _shake - delta * config.shake_decay)
	var jitter: Vector3 = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * _shake * 0.4
	if first_person:
		global_position = target.global_position + Vector3.UP * config.first_person_eye_height
		rotation = Vector3(-deg_to_rad(pitch - config.pitch_deg), yaw, 0.0)
		arm.spring_length = 0.0
		cam.fov = config.first_person_fov
		return
	global_position = Vector3(_xz.x, anchor_y + config.pivot_height, _xz.z) + jitter
	rotation = Vector3(-deg_to_rad(p), y, 0.0)
	arm.spring_length = d
	var rush: float = clampf((target.motor.horizontal_velocity().length() - config.speed_fov_from) / maxf(config.speed_fov_to - config.speed_fov_from, 0.1), 0.0, 1.0)
	cam.fov = lerpf(cam.fov, config.fov + config.speed_fov_deg * rush, 1.0 - exp(-delta * 4.0))
	fader.update_occluders(cam.global_position, target, config.occluder_transparency)
