class_name GullDrone
extends EnemyBase
## Möwen-Drohne: kreist über ihrem Revier und stößt im Sturzflug auf Rusty herab, dann steigt sie wieder.

@export var circle_radius: float = 5.0
@export var circle_height: float = 6.0
@export var circle_speed: float = 0.6
@export var swoop_range: float = 9.0
@export var swoop_time: float = 1.1
## Rusty muss ungefähr auf Revierhöhe sein (0 = egal) – sonst stürzt sie z. B. vom Felsbogen bis ins Becken
@export var swoop_depth: float = 0.0

@onready var _wing_l: Node3D = $Visual/Model/wing_l
@onready var _wing_r: Node3D = $Visual/Model/wing_r
@onready var _prop: Node3D = $Visual/Model/propeller

var _angle: float = 0.0
var _swoop_t: float = -1.0
var _swoop_from: Vector3
var _swoop_to: Vector3
var _cool: float = 2.0


func _ready() -> void:
	super._ready()
	gravity = 0.0
	_angle = randf() * TAU


func _behave(delta: float) -> void:
	var flap: float = sin(Time.get_ticks_msec() / 70.0) * 0.6
	_wing_l.rotation.z = -flap
	_wing_r.rotation.z = flap
	_prop.rotation.y += delta * 30.0
	_cool -= delta
	var p: Player = player()
	if _swoop_t >= 0.0:
		_swoop_t += delta / swoop_time
		var k: float = sin(clampf(_swoop_t, 0.0, 1.0) * PI)  # runter und wieder hoch
		var flat: Vector3 = _swoop_from.lerp(_swoop_to + (_swoop_to - _swoop_from) * 0.6, _swoop_t)
		global_position = Vector3(flat.x, lerpf(_swoop_from.y, _swoop_to.y + 0.8, k), flat.z)
		face(_swoop_to - _swoop_from, delta, 10.0)
		if _swoop_t >= 1.0:
			_swoop_t = -1.0
			_cool = 2.5
		return
	_angle += circle_speed * delta
	var goal: Vector3 = home + Vector3(cos(_angle) * circle_radius, circle_height, sin(_angle) * circle_radius)
	var step: Vector3 = (goal - global_position) * minf(1.0, 2.0 * delta)
	face(step, delta)
	global_position += step
	if p and _cool <= 0.0 and (swoop_depth <= 0.0 or absf(p.global_position.y - home.y) < swoop_depth) and Vector2(p.global_position.x - global_position.x, p.global_position.z - global_position.z).length() < swoop_range:
		_swoop_t = 0.0
		_swoop_from = global_position
		_swoop_to = p.global_position
