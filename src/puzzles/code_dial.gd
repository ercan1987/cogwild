class_name CodeDial
extends Interactable
## Drehrad eines Zahlenschlosses (Stellungen 1–12 wie ein Zifferblatt). Jedes Benutzen dreht eine Stunde weiter.

signal turned(value: int)

@export var value: int = 12
@export var wheel_path: NodePath = ^"Model/Wheel"
@export var locked: bool = false


func _setup() -> void:
	prompt_id = "prompt_drehrad"
	radius = 1.3
	_show(false)


func can_use() -> bool:
	return not locked


func _interact(_by: Node3D) -> void:
	value = value % 12 + 1
	_show(true)
	turned.emit(value)


func _show(smooth: bool) -> void:
	var w: Node3D = get_node_or_null(wheel_path) as Node3D
	if w == null:
		return
	var goal: float = value * TAU / 12.0  # von vorn gesehen im Uhrzeigersinn
	if smooth:
		create_tween().set_trans(Tween.TRANS_BACK).tween_property(w, "rotation:z", goal, 0.25)
	else:
		w.rotation.z = goal
