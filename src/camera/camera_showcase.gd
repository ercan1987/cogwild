class_name CameraShowcase
extends Node3D
## Ursache-Wirkung-Kamera: Auf EventBus.showcase_requested zeigt eine eigene Kamera kurz das Ziel
## (z. B. das Tor, das sich gerade öffnet). Rusty ist so lange gesperrt; Sprung überspringt.
## Mehrere Anfragen laufen nacheinander. Beim Einspielen eines Speicherstands passiert nichts.

@export var distance: float = 9.0
@export var height: float = 4.5
@export var skip_after: float = 0.4

var _queue: Array = []
var _cam: Camera3D
var _busy: bool = false


func _ready() -> void:
	top_level = true
	_cam = Camera3D.new()
	_cam.fov = 60.0
	add_child(_cam)
	EventBus.showcase_requested.connect(func(t: Node3D, s: float) -> void:
		if not GameState.restoring and is_instance_valid(t):
			_queue.append([t, s])
			if not _busy:
				_next())


func is_busy() -> bool:
	return _busy


func _next() -> void:
	if _queue.is_empty():
		return
	var job: Array = _queue.pop_front()
	var target: Node3D = job[0] as Node3D
	if not is_instance_valid(target):
		_next()
		return
	_busy = true
	var player: Player = get_tree().get_first_node_in_group(&"player") as Player
	var waited: float = 0.0   # erst Jubel und Dialoge zu Ende laufen lassen
	while player and player.input_locked and waited < 20.0:
		await get_tree().process_frame
		waited += get_process_delta_time()
	var prev: Camera3D = get_viewport().get_camera_3d()
	_place(target, player, prev)
	_cam.current = true
	if player:
		player.set_locked(&"showcase", true)
	EventBus.showcase_started.emit(target)
	var t: float = 0.0
	while t < float(job[1]) and not (t > skip_after and Input.is_action_just_pressed(&"jump")):
		await get_tree().process_frame
		t += get_process_delta_time()
		if is_instance_valid(target):
			_cam.look_at(target.global_position + Vector3.UP * 0.8, Vector3.UP)
	if prev:
		prev.current = true
	if player:
		player.set_locked(&"showcase", false)
	_busy = false
	EventBus.showcase_finished.emit()
	_next()


## Kamera auf der Seite des Ziels, von der Rusty kommt – Blick frei per Strahl, notfalls näher dran.
func _place(target: Node3D, player: Player, prev: Camera3D) -> void:
	var at: Vector3 = target.global_position + Vector3.UP * 0.8
	var from: Vector3 = player.global_position if player else (prev.global_position if prev else at + Vector3.BACK)
	var dir: Vector3 = Vector3(from.x - at.x, 0.0, from.z - at.z)
	dir = dir.normalized() if dir.length() > 0.1 else Vector3.BACK
	var goal: Vector3 = at + dir * distance + Vector3.UP * height
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at, goal, 1))
	if not hit.is_empty():
		goal = at.lerp(hit["position"] as Vector3, 0.85)
	_cam.global_position = goal
	_cam.look_at(at, Vector3.UP)
