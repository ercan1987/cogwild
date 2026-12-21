class_name MovingPlatform
extends AnimatableBody3D
## Fahrende Plattform: fährt die lokalen Wegpunkte "points" ab (Startpunkt = 0,0,0 ist automatisch dabei),
## wartet an jedem Punkt kurz. "ping_pong" = hin und zurück, sonst im Kreis.

@export var points: PackedVector3Array = [Vector3(0, 0, -8)]
@export var speed: float = 3.0
@export var wait: float = 0.8
@export var ping_pong: bool = true

var _path: Array[Vector3] = []
var _i: int = 0
var _dir: int = 1
var _wait_t: float = 0.0


func _ready() -> void:
	_path.append(position)
	for pt: Vector3 in points:
		_path.append(position + pt)


func _physics_process(delta: float) -> void:
	if _path.size() < 2:
		return
	if _wait_t > 0.0:
		_wait_t -= delta
		return
	var nxt: int = _next()
	position = position.move_toward(_path[nxt], speed * delta)
	if position.is_equal_approx(_path[nxt]):
		_i = nxt
		_wait_t = wait


func _next() -> int:
	if ping_pong:
		if _i + _dir >= _path.size() or _i + _dir < 0:
			_dir = -_dir
		return _i + _dir
	return (_i + 1) % _path.size()
