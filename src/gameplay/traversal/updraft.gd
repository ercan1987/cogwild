@tool
class_name Updraft
extends Area3D
## Aufwind: hebt Rusty in der Luft sanft nach oben (mit Flattern schwebt er bis zur Oberkante).
## Sichtbar an aufsteigenden Blättern/Funken.

@export var size: Vector3 = Vector3(4, 14, 4):
	set(v):
		size = v
		var cs: CollisionShape3D = get_node_or_null(^"CollisionShape3D") as CollisionShape3D
		if cs and cs.shape is BoxShape3D:
			(cs.shape as BoxShape3D).size = v
			cs.position = Vector3(0, v.y * 0.5, 0)
@export var lift: float = 7.5


func _ready() -> void:
	size = size
	if Engine.is_editor_hint():
		return
	collision_layer = 0
	collision_mask = 2
	monitorable = false


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	for b: Node3D in get_overlapping_bodies():
		var p: Player = b as Player
		if p and not p.is_on_floor():
			p.motor.set_updraft(lift)
