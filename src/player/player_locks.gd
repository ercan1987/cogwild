class_name PlayerLocks
extends Node
## Sperrt die Spieler-Eingabe bei globalen Ereignissen (Ego-Blick, Dialog, Zahnrad-Jubel).
## Hört auf den EventBus und ruft nach unten in den Player (Signal-Up, Call-Down).

@onready var player: Player = owner as Player


func _ready() -> void:
	EventBus.first_person_toggled.connect(_on_first_person)
	EventBus.dialogue_started.connect(func(_s: Node) -> void: player.set_locked(&"dialogue", true))
	EventBus.dialogue_finished.connect(func(_s: Node) -> void: player.set_locked(&"dialogue", false))
	EventBus.gear_celebration_started.connect(func(_g: Node3D) -> void: player.set_locked(&"celebration", true))
	EventBus.gear_celebration_finished.connect(func() -> void: player.set_locked(&"celebration", false))


func _on_first_person(active: bool) -> void:
	player.set_locked(&"first_person", active)
	player.visual.visible = not active
