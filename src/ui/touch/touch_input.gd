class_name TouchInput
extends RefCounted
## Schickt Aktionen wie echte Eingaben (InputEventAction): Polling (is_action_pressed) und
## Ereignis-Handler (_unhandled_input) sehen beides – genau wie bei Tastatur oder Gamepad.


static func send(action: StringName, pressed: bool, strength: float = 1.0) -> void:
	var ev: InputEventAction = InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = strength if pressed else 0.0
	Input.parse_input_event(ev)
