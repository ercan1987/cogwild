@tool
class_name WindZone
extends Area3D
## Windböen: schiebt Rusty in Böen (an/aus im Wechsel) in eine Richtung – Vorsicht an Klippen!
## Sichtbar an den weißen Windstreifen, die nur während einer Böe wehen.

@export var size: Vector3 = Vector3(8, 6, 8):
	set(v):
		size = v
		var cs: CollisionShape3D = get_node_or_null(^"CollisionShape3D") as CollisionShape3D
		if cs and cs.shape is BoxShape3D:
			(cs.shape as BoxShape3D).size = v
@export var push_speed: float = 5.0          ## Schub in m/s während einer Böe (Richtung: lokal -Z)
@export var gust_time: float = 2.0
@export var calm_time: float = 2.5

@onready var _streaks: CPUParticles3D = $Streaks

var _t: float = 0.0


func _ready() -> void:
	size = size
	if Engine.is_editor_hint():
		return
	collision_layer = 0
	collision_mask = 2
	monitorable = false


func gusting() -> bool:
	return fmod(_t, gust_time + calm_time) < gust_time


func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	_t += delta
	var on: bool = gusting()
	_streaks.emitting = on
	if not on:
		return
	var dir: Vector3 = -global_basis.z.normalized()
	for b: Node3D in get_overlapping_bodies():
		if b is Player:
			(b as Player).move_and_collide(dir * push_speed * delta)
