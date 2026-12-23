class_name CodeDial
extends Interactable
## Drehrad eines Zahlenschlosses (Stellungen 1–12 wie ein Zifferblatt). F dreht eine Stunde weiter
## (gedrückt halten = weiterdrehen), Hieb eine Stunde zurück.

signal turned(value: int)

@export var value: int = 12
@export var wheel_path: NodePath = ^"Model/Wheel"
@export var locked: bool = false
@export var repeat_delay: float = 0.45
@export var repeat_every: float = 0.2

var _held: float = 0.0


func _setup() -> void:
	prompt_id = "prompt_drehrad"
	radius = 1.3
	_show(false)


func can_use() -> bool:
	return not locked


func _interact(_by: Node3D) -> void:
	_step(1)


func _interact_alt(_by: Node3D) -> void:
	_step(-1)


func _step(dir: int) -> void:
	value = posmod(value - 1 + dir, 12) + 1
	_show(true)
	EventBus.sfx_requested.emit("menu_move")
	turned.emit(value)
	EventBus.progress_changed.emit()


func _process(delta: float) -> void:
	super(delta)
	if prompt_text() != "" and Input.is_action_pressed(&"interact") and not locked:
		_held += delta
		if _held > repeat_delay:
			_held -= repeat_every
			_step(1)
	else:
		_held = 0.0


func _show(smooth: bool) -> void:
	var w: Node3D = get_node_or_null(wheel_path) as Node3D
	if w == null:
		return
	var goal: float = value * TAU / 12.0  # von vorn gesehen im Uhrzeigersinn
	if smooth:
		create_tween().set_trans(Tween.TRANS_BACK).tween_property(w, "rotation:z", goal, 0.25)
	else:
		w.rotation.z = goal


func save_state() -> Variant:
	return value


func load_state(v: Variant) -> void:
	value = int(v)
	_show(false)
