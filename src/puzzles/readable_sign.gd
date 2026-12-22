class_name ReadableSign
extends Interactable
## Schild, Notiz oder Wandbild: zeigt beim Benutzen Dialogzeilen (Hinweise für Rätsel).

@export var dialogue_ids: PackedStringArray = []

var _reading: bool = false


func _setup() -> void:
	prompt_id = "prompt_lesen"
	EventBus.dialogue_finished.connect(func(s: Node) -> void:
		if s == self:
			_reading = false
			complete())


func can_use() -> bool:
	return not _reading


func _interact(_by: Node3D) -> void:
	_reading = true
	EventBus.dialogue_requested.emit(dialogue_ids, self)
