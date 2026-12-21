class_name StateMachine
extends Node
## Knotenbasierte Zustandsmaschine. Jeder Kind-Knoten ist ein PlayerState;
## der Knotenname ist der Zustandsname (z. B. "Idle", "Air").

@export var initial_state: NodePath

var current: PlayerState
var _states: Dictionary = {}


func setup(player: Player) -> void:
	for child: Node in get_children():
		if child is PlayerState:
			var s: PlayerState = child as PlayerState
			s.player = player
			s.machine = self
			_states[s.name] = s
	current = get_node(initial_state) as PlayerState
	current.time = 0.0
	current.enter({})
	EventBus.player_state_changed.emit(current.name)


func physics_update(delta: float) -> void:
	current.time += delta
	current.physics_update(delta)


func transition_to(state_name: StringName, msg: Dictionary = {}) -> void:
	var next: PlayerState = _states.get(state_name) as PlayerState
	if next == null:
		push_error("Unbekannter Zustand: %s" % state_name)
		return
	current.exit()
	current = next
	current.time = 0.0
	current.enter(msg)
	EventBus.player_state_changed.emit(state_name)


func state_name() -> StringName:
	return current.name if current else &""
