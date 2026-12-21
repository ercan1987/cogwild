class_name HitTarget
extends Triggerable
## Zielscheibe: klappt bei einem passenden Treffer nach hinten weg und meldet completed.
## "accepts" schränkt die Angriffsarten ein (leer = alle), z. B. ["nut"] nur für den Muttern-Spucker.

@export var hit_radius: float = 0.6
@export var accepts: PackedStringArray = []

@onready var _board: Node3D = $Board


func _ready() -> void:
	add_to_group("hittable")


func hit_position() -> Vector3:
	return _board.to_global(Vector3(0, 0.6, 0))


func on_hit(by: Node) -> void:
	if not accepts.is_empty() and not String(PlayerCombat.attack_kind(by)) in accepts:
		var t: Tween = create_tween()  # falsche Angriffsart: nur kurz wackeln
		t.tween_property(_board, "rotation:z", 0.25, 0.06)
		t.tween_property(_board, "rotation:z", 0.0, 0.2).set_trans(Tween.TRANS_ELASTIC)
		return
	complete()


func _on_completed() -> void:
	remove_from_group("hittable")
	var t: Tween = create_tween().set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
	t.tween_property(_board, "rotation:x", deg_to_rad(-80.0), 0.5)
