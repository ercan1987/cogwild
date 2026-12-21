class_name TreasureChest
extends Triggerable
## Schatztruhe (z. B. im Wrack): nur der Unterwasser-Torpedo sprengt sie auf. Dann klappt der Deckel auf
## und die Belohnung ("reward", meist ein verstecktes Zahnrad) erscheint.

@export var reward: NodePath
@export var hit_radius: float = 1.0
@export var accepts: PackedStringArray = ["torpedo", "ram"]

@onready var _lid: Node3D = $Model/lid


func _ready() -> void:
	add_to_group(&"hittable")


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 0.6


func on_hit(by: Node) -> void:
	if String(PlayerCombat.attack_kind(by)) in accepts:
		complete()


func _on_completed() -> void:
	remove_from_group(&"hittable")
	var t: Tween = create_tween()
	t.tween_property(_lid, "position", _lid.position + Vector3(0, 0.25, 0.45), 0.25)
	t.parallel().tween_property(_lid, "rotation:x", deg_to_rad(70), 0.35).set_trans(Tween.TRANS_BACK)
	var r: Node = get_node_or_null(reward)
	if r and r.has_method(&"trigger"):
		r.call(&"trigger")
