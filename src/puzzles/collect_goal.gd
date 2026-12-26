class_name CollectGoal
extends Triggerable
## Sammelziel für den Rätsel-Baukasten: meldet completed, sobald von einer Sammelsache genug beisammen sind
## (z. B. alle fünf Schraubwichtel eines Gürtels). Ein LogicCounter macht daraus die Belohnung.

@export var kind: StringName = &"wichtel"
## So viele müssen es sein; 0 = alle, die es in der Welt gibt.
@export var needed: int = 0


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	EventBus.collectible_count_changed.connect(_on_count)


func _on_count(changed: StringName, count: int, total: int) -> void:
	var goal: int = needed if needed > 0 else total
	if changed == kind and goal > 0 and count >= goal:
		complete()
