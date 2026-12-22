class_name HintButton
extends Node
## Taste H: Pip gibt einen Tipp zur nächstgelegenen ungelösten Aufgabenkette (als Dialog).

var _busy: bool = false


func _ready() -> void:
	EventBus.dialogue_finished.connect(func(s: Node) -> void:
		if s == self:
			_busy = false)


func _unhandled_input(event: InputEvent) -> void:
	if _busy or not event.is_action_pressed(&"hint"):
		return
	var a: Node3D = Interactable.actor(get_tree())
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if a == null or (p and p.input_locked and not a.is_in_group(&"pip_active")):
		return
	var chain: PuzzleChain = PuzzleChain.nearest(get_tree(), a.global_position)
	var id: String = chain.give_hint() if chain else "hint_keine"
	_busy = true
	EventBus.dialogue_requested.emit(PackedStringArray([id]), self)
