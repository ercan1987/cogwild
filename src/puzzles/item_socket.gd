class_name ItemSocket
extends Interactable
## Halterung für einen tragbaren Gegenstand mit passender item_id. Eingesetzt → completed und
## trigger() an allen reward_targets (z. B. Uhrwerk läuft an).

@export var accepts: StringName = &"hemmung"
@export var reward_targets: Array[NodePath] = []
@export var wrong_id: String = "halterung_falsch"


func _setup() -> void:
	prompt_id = "prompt_einsetzen"
	add_to_group(&"item_socket")


func can_use() -> bool:
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	return not is_completed and p != null and p.carrying != null


func _interact(by: Node3D) -> void:
	var p: Player = by as Player
	var item: Carryable = p.carrying as Carryable if p else null
	if item == null:
		return
	if item.item_id != accepts:
		say(wrong_id)
		return
	item.place_at(global_transform)
	complete()


func _on_completed() -> void:
	EventBus.camera_shake.emit(0.15)
	EventBus.sfx_requested.emit("switch")
	for path: NodePath in reward_targets:
		var t: Node = get_node_or_null(path)
		if t and t.has_method(&"trigger"):
			t.call(&"trigger")
