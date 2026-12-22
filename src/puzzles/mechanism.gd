class_name Mechanism
extends Node
## Uhrwerk-Antrieb: steht still, bis trigger() kommt (z. B. Hemmung eingesetzt). Dann drehen alle
## Rotatoren mit ihren Geschwindigkeiten, und abhängige Teile (Kuckuckstür) arbeiten.

@export var rotators: Array[NodePath] = []
@export var speeds: PackedFloat32Array = []

var running: bool = false


func _ready() -> void:
	for p: NodePath in rotators:
		(get_node(p) as Rotator).degrees_per_second = 0.0


func trigger() -> void:
	if running:
		return
	running = true
	EventBus.hud_message.emit("uhrwerk_laeuft")
	for i: int in rotators.size():
		var r: Rotator = get_node(rotators[i]) as Rotator
		create_tween().tween_property(r, "degrees_per_second", speeds[mini(i, speeds.size() - 1)], 1.5)
