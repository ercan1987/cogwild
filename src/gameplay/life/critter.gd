class_name Critter
extends Node3D
## Harmloses Kleintier (Strandkrabbe, Käferchen …): wuselt in seinem Revier herum und flitzt weg,
## wenn Rusty zu nah kommt. Ein Hieb schickt es mit einem Hüpfer davon (zählt nichts, macht nur Spaß).

@export var wander_radius: float = 3.0
@export var speed: float = 2.2
@export var flee_speed: float = 5.5
@export var shy_distance: float = 3.5
@export var hit_radius: float = 0.5

var _home: Vector3
var _goal: Vector3
var _wait: float = 0.0
var _t: float = 0.0


func _ready() -> void:
	add_to_group(&"hittable")
	_home = global_position
	_goal = _home
	_t = randf() * 10.0


func on_hit(by: Node) -> void:
	var away: Vector3 = (global_position - (by as Node3D).global_position) * Vector3(1, 0, 1)
	_goal = _home + away.normalized() * wander_radius
	var tw: Tween = create_tween()
	tw.tween_property(self, "position:y", position.y + 1.2, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(self, "position:y", position.y, 0.25).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(self, "rotation:y", rotation.y + TAU, 0.45)


func _physics_process(delta: float) -> void:
	_t += delta
	var p: Node3D = get_tree().get_first_node_in_group(&"player") as Node3D
	var v: float = speed
	if p and p.global_position.distance_to(global_position) < shy_distance:
		var away: Vector3 = (global_position - p.global_position) * Vector3(1, 0, 1)
		_goal = _home + away.normalized() * wander_radius
		v = flee_speed
	elif global_position.distance_to(_goal) < 0.3:
		_wait -= delta
		v = 0.0
		if _wait <= 0.0:
			var a: float = randf() * TAU
			_goal = _home + Vector3(cos(a), 0, sin(a)) * randf() * wander_radius
			_wait = randf_range(0.6, 2.0)
	var step: Vector3 = (_goal - global_position) * Vector3(1, 0, 1)
	if step.length() > 0.05 and v > 0.0:
		global_position += step.normalized() * minf(v * delta, step.length())
		var side: Vector3 = step.normalized()
		rotation.y = lerp_angle(rotation.y, atan2(-side.z, side.x), 1.0 - exp(-8.0 * delta))  # Krabben gehen seitwärts
		position.y = _home.y + absf(sin(_t * 18.0)) * 0.04
