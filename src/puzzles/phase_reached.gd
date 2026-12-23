class_name PhaseReached
extends Triggerable
## Meldet completed, sobald die Inseluhr zum ersten Mal auf "phase" steht (z. B. die erste Ebbe).

@export var phase: int = 0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	EventBus.world_time_changed.connect(func(p: int) -> void:
		if p == phase:
			complete())
