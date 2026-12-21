class_name CrabCannon
extends EnemyBase
## Krabben-Kanone: sitzt fest, dreht sich zu Rusty und schießt Kanonenkugeln im Bogen auf ihn.

@export var range_max: float = 18.0
@export var fire_interval: float = 2.6
@export var flight_time: float = 1.3
@export var ball_scene: PackedScene = preload("res://scenes/gameplay/projectiles/cannonball.tscn")

@onready var _cannon: Node3D = $Visual/Model/cannon

var _cool: float = 1.5


func _behave(delta: float) -> void:
	velocity = Vector3(0, velocity.y - gravity * delta if not is_on_floor() else 0.0, 0)
	move_and_slide()
	var p: Player = player()
	if p == null or p.global_position.distance_to(global_position) > range_max:
		return
	face(p.global_position - global_position, delta, 4.0)
	_cool -= delta
	if _cool <= 0.0:
		_cool = fire_interval
		_fire(p.global_position + p.velocity * 0.4 * Vector3(1, 0, 1))


## Ballistischer Schuss, der nach flight_time am Ziel ankommt.
func _fire(target: Vector3) -> void:
	var from: Vector3 = _cannon.global_position + Vector3.UP * 1.0 - visual.global_basis.z * 0.6
	var g: float = 20.0
	var v: Vector3 = (target - from) / flight_time
	v.y = (target.y - from.y + 0.5 * g * flight_time * flight_time) / flight_time
	var ball: Cannonball = ball_scene.instantiate() as Cannonball
	get_parent().add_child(ball)
	ball.launch(from, v, g)
	visual.scale = Vector3(1.15, 0.85, 1.15)
	create_tween().tween_property(visual, "scale", Vector3.ONE, 0.25)
