class_name Turntable
extends Node3D
## Figurenbühne: dreht "subject" langsam; Ziehen (Maus/Finger) dreht selbst, Mausrad oder zwei Finger zoomen.

@export var subject: NodePath
@export var camera: NodePath
@export var look_height: float = 1.28
@export var distance: float = 5.6
@export var face_height: float = 1.9   ## Blickhöhe beim Heranzoomen
@export var auto_speed: float = 0.35
@export var sun: NodePath
@export var sun_simple: float = 0.75   ## Sonnenstärke in Browser/Handy (dort addiert sich Licht heller)

var angle: float = 0.0
var pitch: float = 0.10
var _idle: float = 0.0
var _touches: Dictionary = {}


func _ready() -> void:
	if RenderingServer.get_current_rendering_method() != "forward_plus" and has_node(sun):
		(get_node(sun) as Light3D).light_energy = sun_simple


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and (event as InputEventMouseMotion).button_mask & MOUSE_BUTTON_MASK_LEFT:
		_turn((event as InputEventMouseMotion).relative)
	elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
		match (event as InputEventMouseButton).button_index:
			MOUSE_BUTTON_WHEEL_UP: _zoom(0.92)
			MOUSE_BUTTON_WHEEL_DOWN: _zoom(1.08)
	elif event is InputEventScreenTouch:
		var t: InputEventScreenTouch = event as InputEventScreenTouch
		if t.pressed: _touches[t.index] = t.position
		else: _touches.erase(t.index)
	elif event is InputEventScreenDrag:
		var d: InputEventScreenDrag = event as InputEventScreenDrag
		var before: float = _spread()
		_touches[d.index] = d.position
		if _touches.size() < 2: _turn(d.relative)
		elif before > 1.0 and _spread() > 1.0: _zoom(before / _spread())


func _spread() -> float:
	var p: Array = _touches.values()
	return (p[0] as Vector2).distance_to(p[1] as Vector2) if p.size() >= 2 else 0.0


func _turn(rel: Vector2) -> void:
	angle += rel.x * 0.008
	pitch = clampf(pitch + rel.y * 0.004, -0.12, 0.9)
	_idle = 2.5


func _zoom(factor: float) -> void:
	distance = clampf(distance * factor, 1.8, 9.0)


func _process(delta: float) -> void:
	_idle -= delta
	if _idle <= 0.0:
		angle += auto_speed * delta
	(get_node(subject) as Node3D).rotation.y = angle
	var cam: Camera3D = get_node(camera) as Camera3D
	var near: float = clampf((distance - 1.8) / 3.0, 0.0, 1.0)
	var look: Vector3 = Vector3(0, lerpf(face_height, look_height, near), 0)
	cam.position = look + Vector3(0, sin(pitch), cos(pitch)) * distance
	cam.look_at(look)
