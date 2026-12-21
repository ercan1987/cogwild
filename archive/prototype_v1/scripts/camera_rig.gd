extends Node3D
## Third-Person-Kamera: weich nachziehend, Q/E bzw. rechter Stick oder Maus zum Drehen.

var target: Node3D
var yaw := 0.0
var pitch := deg_to_rad(-16.0)
var dist := 8.5
var arm: SpringArm3D
var cam: Camera3D
var manual_t := 0.0
var focus_mode := false
var focus_yaw := 0.0
var shake := 0.0
var _pos := Vector3.ZERO
var mouse_captured := false
var cam_under := false


func _ready() -> void:
	top_level = true
	arm = SpringArm3D.new()
	arm.spring_length = dist
	arm.collision_mask = 1
	arm.margin = 0.4
	var sh := SphereShape3D.new()
	sh.radius = 0.35
	arm.shape = sh
	add_child(arm)
	cam = Camera3D.new()
	cam.fov = 62.0
	cam.near = 0.1
	cam.far = 700.0
	arm.add_child(cam)
	cam.current = true


func snap(to_yaw := NAN) -> void:
	if target:
		_pos = target.global_position + Vector3(0, 1.5, 0)
		global_position = _pos
	if not is_nan(to_yaw):
		yaw = to_yaw


func exclude(body: CollisionObject3D) -> void:
	arm.add_excluded_object(body.get_rid())


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= event.relative.x * 0.004
		pitch = clampf(pitch - event.relative.y * 0.003, deg_to_rad(-65), deg_to_rad(12))
		manual_t = 2.0


func _physics_process(delta: float) -> void:
	if not target or not is_instance_valid(target):
		return
	var want := target.global_position + Vector3(0, 1.5, 0)
	var k := 1.0 - exp(-delta * 7.0)
	_pos.x = lerpf(_pos.x, want.x, k)
	_pos.z = lerpf(_pos.z, want.z, k)
	_pos.y = lerpf(_pos.y, want.y, 1.0 - exp(-delta * 4.5))
	var turn := Input.get_axis("cam_left", "cam_right")
	if absf(turn) > 0.1:
		yaw -= turn * 2.4 * delta
		manual_t = 1.5
	var tilt := Input.get_axis("cam_up", "cam_down")
	if absf(tilt) > 0.1:
		pitch = clampf(pitch - tilt * 1.4 * delta, deg_to_rad(-65), deg_to_rad(12))
		manual_t = 1.5
	manual_t -= delta
	if focus_mode:
		yaw = lerp_angle(yaw, focus_yaw, 1.0 - exp(-delta * 4.0))
		arm.spring_length = lerpf(arm.spring_length, 4.8, 1.0 - exp(-delta * 4.0))
		rotation.x = lerp_angle(rotation.x, deg_to_rad(-6), 1.0 - exp(-delta * 4.0))
	else:
		# sanftes Nachführen hinter die Laufrichtung
		if manual_t <= 0.0 and target.has_method("get_move_dir"):
			var mv: Vector3 = target.get_move_dir()
			if mv.length() > 0.5:
				var behind := atan2(-mv.x, -mv.z)
				var diff := absf(angle_difference(yaw, behind))
				if diff < deg_to_rad(150):
					yaw = lerp_angle(yaw, behind, delta * 0.7 * clampf(mv.length() / 8.0, 0.0, 1.0))
		arm.spring_length = lerpf(arm.spring_length, dist, 1.0 - exp(-delta * 3.0))
		rotation.x = lerp_angle(rotation.x, pitch, 1.0 - exp(-delta * 8.0))
	rotation.y = yaw
	var off := Vector3.ZERO
	if shake > 0.0:
		shake = maxf(0.0, shake - delta)
		off = Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * shake * 0.5
	global_position = _pos + off
	var w = target.get("world")
	if w:
		var under: bool = cam.global_position.y < w.water_y(cam.global_position) - 0.05
		if under != cam_under:
			cam_under = under
			w.set_underwater(under)


func basis_flat() -> Basis:
	return Basis(Vector3.UP, yaw)
