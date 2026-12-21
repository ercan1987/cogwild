class_name RustBeetle
extends EnemyBase
## Rostkäfer: krabbelt um seinen Platz herum und rennt auf Rusty zu, wenn er nah kommt.

@export var wander_radius: float = 4.0
@export var wander_speed: float = 1.8
@export var chase_speed: float = 3.6
@export var sight_range: float = 7.0
@export var leash: float = 12.0

var _goal: Vector3
var _wait: float = 0.0
var _t: float = 0.0


func _ready() -> void:
	super._ready()
	_goal = home


func _behave(delta: float) -> void:
	_t += delta
	var p: Player = player()
	var target: Vector3 = _goal
	var speed: float = wander_speed
	if p and p.global_position.distance_to(global_position) < sight_range and p.global_position.distance_to(home) < leash:
		target = p.global_position
		speed = chase_speed
	elif global_position.distance_to(_goal) < 0.6:
		_wait -= delta
		speed = 0.0
		if _wait <= 0.0:
			_goal = home + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf() * wander_radius
			_wait = randf_range(0.5, 1.5)
	var dir: Vector3 = target - global_position
	dir.y = 0.0
	var want: Vector3 = dir.normalized() * speed if dir.length() > 0.3 else Vector3.ZERO
	velocity.x = move_toward(velocity.x, want.x, 12.0 * delta)
	velocity.z = move_toward(velocity.z, want.z, 12.0 * delta)
	velocity.y = 0.0 if is_on_floor() else velocity.y - gravity * delta
	face(want, delta)
	visual.position.y = absf(sin(_t * 14.0)) * 0.05 * clampf(want.length(), 0.0, 1.0)
	move_and_slide()
