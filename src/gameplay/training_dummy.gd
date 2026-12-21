class_name TrainingDummy
extends Node3D
## Übungsziel für Kurbels Trainingsplatz: wackelt bei Treffern, federt beim Stampfen.
## Gruppe "hittable" (on_hit) und optional "poundable" (on_pound).

@export var hit_radius: float = 0.6
@export var poundable: bool = false
@export var target_node: NodePath = ^"Mesh"

var hits: int = 0
var _mesh: Node3D
var _tween: Tween


func _ready() -> void:
	_mesh = get_node(target_node) as Node3D
	if poundable:
		add_to_group("poundable")
	else:
		add_to_group("hittable")


func on_hit(source: Node3D) -> void:
	hits += 1
	var away: Vector3 = (global_position - source.global_position)
	away.y = 0.0
	var axis: Vector3 = away.normalized().cross(Vector3.UP) if away.length() > 0.01 else Vector3.RIGHT
	_restart()
	_tween.tween_property(_mesh, "quaternion", Quaternion(axis, -0.5), 0.06)
	_tween.tween_property(_mesh, "quaternion", Quaternion(axis, 0.25), 0.12)
	_tween.tween_property(_mesh, "quaternion", Quaternion.IDENTITY, 0.2)


func on_pound(_source: Node3D) -> void:
	hits += 1
	_restart()
	_tween.tween_property(_mesh, "scale", Vector3(1.3, 0.4, 1.3), 0.06)
	_tween.tween_property(_mesh, "scale", Vector3(0.9, 1.15, 0.9), 0.12)
	_tween.tween_property(_mesh, "scale", Vector3.ONE, 0.2)


func _restart() -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween()
