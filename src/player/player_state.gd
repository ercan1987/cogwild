class_name PlayerState
extends Node
## Basisklasse aller Spieler-Zustände. Enthält die gemeinsamen Boden-Übergänge.

var player: Player
var machine: StateMachine
var time: float = 0.0


func enter(_msg: Dictionary) -> void:
	pass


func exit() -> void:
	pass


func physics_update(_delta: float) -> void:
	pass


func cfg() -> MovementConfig:
	return player.movement


## Übergänge, die von jedem Boden-Zustand aus gelten. Gibt true zurück, wenn gewechselt wurde.
func ground_actions() -> bool:
	var p: Player = player
	if not p.is_on_floor():
		machine.transition_to(&"Air", {})
		return true
	if p.consume_jump():
		if p.held(&"crouch"):
			machine.transition_to(&"Salto")
		else:
			machine.transition_to(&"Air", {"jump": true})
		return true
	if p.pressed(&"attack"):
		var fast: bool = p.motor.horizontal_velocity().length() >= cfg().roll_min_entry_speed
		if p.held(&"crouch") and GameState.has_ability(&"ram_fist"):
			machine.transition_to(&"RamFist")
		else:
			machine.transition_to(&"Roll" if fast and not p.held(&"crouch") else &"ClawAttack")
		return true
	return false


## Gemeinsame Landung aus allen Luft-Zuständen.
func land() -> void:
	player.on_landed()
	machine.transition_to(player.ground_state())
