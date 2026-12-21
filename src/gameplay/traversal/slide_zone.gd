@tool
class_name SlideZone
extends Area3D
## Rutsche: Wer hier auf dem Boden landet oder läuft, rutscht auf dem Hosenboden bergab
## (Richtung: Gefälle des Bodens, sonst lokal -Z). Springen ist jederzeit möglich.

@export var size: Vector3 = Vector3(4, 3, 12):
	set(v):
		size = v
		var cs: CollisionShape3D = get_node_or_null(^"CollisionShape3D") as CollisionShape3D
		if cs and cs.shape is BoxShape3D:
			(cs.shape as BoxShape3D).size = v


func _ready() -> void:
	size = size
	if Engine.is_editor_hint():
		return
	add_to_group(&"slide_zone")
	collision_layer = 0
	collision_mask = 2
	monitorable = false


func downhill() -> Vector3:
	return (-global_basis.z * Vector3(1, 0, 1)).normalized()


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	for b: Node3D in get_overlapping_bodies():
		var p: Player = b as Player
		if p and p.is_on_floor() and p.state_machine.state_name() in [&"Idle", &"Move", &"Air", &"ClawAttack", &"Roll"]:
			p.state_machine.transition_to(&"Slide", {"zone": self})
