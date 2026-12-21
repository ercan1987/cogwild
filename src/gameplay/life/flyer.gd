class_name Flyer
extends Node3D
## Möwe/Schmetterling am Himmel: kreist um seinen Platz, schlägt mit den Flügeln, steigt und sinkt sanft.

@export var radius: float = 8.0
@export var speed: float = 0.5
@export var flap_speed: float = 9.0
@export var bob: float = 1.5
@export var wing_l: NodePath = ^"Model/wing_l"
@export var wing_r: NodePath = ^"Model/wing_r"

var _home: Vector3
var _a: float = 0.0
var _l: Node3D
var _r: Node3D


func _ready() -> void:
	_home = global_position
	_a = randf() * TAU
	_l = get_node_or_null(wing_l) as Node3D
	_r = get_node_or_null(wing_r) as Node3D


func _process(delta: float) -> void:
	_a += speed * delta
	var t: float = Time.get_ticks_msec() / 1000.0
	global_position = _home + Vector3(cos(_a) * radius, sin(t * 0.7 + _a) * bob, sin(_a) * radius)
	rotation.y = -_a - PI * 0.5 * signf(speed)
	rotation.z = 0.25 * signf(speed)
	var flap: float = sin(t * flap_speed) * 0.7
	if _l:
		_l.rotation.z = -flap
	if _r:
		_r.rotation.z = flap
