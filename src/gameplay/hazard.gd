class_name Hazard
extends Area3D
## Gefahr (Seeigel, Stacheln, Dampf …): zieht bei Berührung Segmente ab und wirft Rusty zurück.
## Solange Rusty drinsteht, trifft sie erneut, sobald seine Unverwundbarkeit abgelaufen ist.

@export var damage: int = 1
@export var active: bool = true


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	monitorable = false


func _physics_process(_delta: float) -> void:
	if not active:
		return
	for body: Node3D in get_overlapping_bodies():
		if body is Player:
			(body as Player).damage.take_hit(damage, global_position)
