class_name MudLid
extends Triggerable
## Schlammdeckel: verdeckt etwas (z. B. eine Uhr). Ein Bohrer-Stampfer darauf spritzt ihn weg.


func _ready() -> void:
	add_to_group(&"poundable")


func on_pound(_by: Node) -> void:
	complete()


func _on_completed() -> void:
	EventBus.camera_shake.emit(0.12)
	EventBus.sfx_requested.emit("dig")
	var t: Tween = create_tween().set_parallel().set_trans(Tween.TRANS_QUAD)
	t.tween_property(self, "scale", Vector3(1.6, 0.05, 1.6), 0.35)
	t.chain().tween_callback(queue_free)
