class_name HitTarget
extends Triggerable
## Zielscheibe: wird durch Krallenhieb, Rolle oder Picken (später: Muttern-Spucker) getroffen
## und klappt nach hinten weg.

@export var hit_radius: float = 0.6

@onready var _board: Node3D = $Board


func _ready() -> void:
	add_to_group("hittable")


func on_hit(_by: Node) -> void:
	complete()


func _on_completed() -> void:
	remove_from_group("hittable")
	var t: Tween = create_tween().set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	t.tween_property(_board, "rotation:x", deg_to_rad(-80.0), 0.5)
